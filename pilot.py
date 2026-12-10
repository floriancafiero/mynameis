#!/usr/bin/env python3
"""Song-level persona separation on manually validated, local text. No lyric output."""
import argparse, csv, itertools, math, re, json, hashlib
from pathlib import Path
import numpy as np
from scipy.spatial.distance import pdist, squareform
from sklearn.feature_extraction.text import CountVectorizer

FUNCTIONS='i me my mine myself you your yours yourself he him his himself she her hers herself it its itself we us our ours ourselves they them their theirs themselves a an the this that these those and or but if because while although as than of to in on at for from by with without about into over under between through is am are was were be been being have has had do does did can could will would shall should may might must not no nor so then there here who whom what which when where how why all any some each every both either neither only also just very more most much many few less'.split()
def tokens(s):
 return re.findall(r"[a-z]+(?:'[a-z]+)*",s.lower().replace('’',"'"))
def stat(D,mask):
 i=np.flatnonzero(mask); j=np.flatnonzero(~mask)
 def within(k):
  x=D[np.ix_(k,k)];return x[np.triu_indices(len(k),1)].mean()
 w=(within(i)+within(j))/2; b=D[np.ix_(i,j)].mean();return float(b-w),float(b),float(w)
def permutation(D,mask,rng,draws):
 n=len(mask); k=int(mask.sum()); obs,b,w=stat(D,mask); total=math.comb(n,k)
 exact=total<=10000; count=0
 if exact:
  iterator=itertools.combinations(range(n),k); denom=total
 else:
  iterator=(rng.choice(n,k,replace=False) for _ in range(draws));denom=draws
 for inds in iterator:
  m=np.zeros(n,dtype=bool);m[list(inds)]=True
  count+=stat(D,m)[0]>=obs-1e-12
 return dict(delta=obs,between=b,within=w,p=(count if exact else count+1)/(denom if exact else denom+1),permutations=denom,exact=exact)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('csv',type=Path);p.add_argument('--artist',required=True);p.add_argument('--personas',nargs=2,required=True);p.add_argument('--release',nargs='+');p.add_argument('--year',nargs='+');p.add_argument('--tokens',type=int,default=200);p.add_argument('--draws',type=int,default=9999);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 if a.tokens<1 or a.draws<1 or len(set(a.personas))!=2:raise SystemExit('Invalid arguments')
 with a.csv.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
 required={'track_id','artist','persona','release','year','text','validated','recording_group'}
 if not rows or not required.issubset(rows[0]):raise SystemExit('Required columns: '+', '.join(sorted(required)))
 selected=[r for r in rows if r['artist']==a.artist and r['persona'] in a.personas and r['validated']=='yes' and (not a.release or r['release'] in a.release) and (not a.year or r['year'] in a.year)]
 ids=set();groups=set();hashes=set();docs=[];labels=[];used=[];short=[]
 for r in selected:
  tok=tokens(r['text']);group=r['recording_group'];h=hashlib.sha256(' '.join(tok).encode()).hexdigest()
  if not group or r['track_id'] in ids or group in groups or h in hashes:raise SystemExit('Duplicate/missing recording group or text: '+r['track_id'])
  ids.add(r['track_id']);groups.add(group);hashes.add(h)
  if len(tok)<a.tokens:short.append(r['track_id']);continue
  docs.append(tok[:a.tokens]);labels.append(r['persona']);used.append(r['track_id'])
 mask=np.array([v==a.personas[0] for v in labels]);counts={v:labels.count(v) for v in a.personas}
 if min(counts.values())<3:raise SystemExit('Need at least three eligible distinct tracks per persona: '+str(counts))
 def frequencies(doc):
  from collections import Counter
  c=Counter(doc);return [c[w]/len(doc) for w in FUNCTIONS]
 features={'function_words':np.array([frequencies(d) for d in docs])}
 features['word_length']=np.array([[sum(min(len(w),12)==k for w in d)/len(d) for k in range(1,13)] for d in docs])
 # Label-blind vocabulary only. This is a descriptive distance test, not a held-out classifier.
 for name,kw in [('word_unigrams',dict(analyzer='word',token_pattern=r"(?u)\b\w+\b")),('char_ngrams',dict(analyzer='char',ngram_range=(3,4)))]:
  try:features[name]=CountVectorizer(min_df=2,**kw).fit_transform([' '.join(d) for d in docs]).toarray()
  except ValueError:pass
 result={};rng=np.random.default_rng(42)
 for name,X in features.items():
  if name in ('function_words','word_length'):D=squareform(pdist(X,metric='euclidean'))
  else:
   if np.any(np.linalg.norm(X,axis=1)==0):continue
   D=squareform(pdist(X,metric='cosine'))
  result[name]=permutation(D,mask,rng,a.draws)
 # Holm adjustment across families within this one contrast.
 ordered=sorted(result,key=lambda k:result[k]['p']);prev=0.
 for i,k in enumerate(ordered):
  prev=max(prev,min(1.,(len(ordered)-i)*result[k]['p']));result[k]['p_holm']=prev
 out=dict(artist=a.artist,personas=a.personas,release_filter=a.release,year_filter=a.year,tokens_per_track=a.tokens,counts=counts,track_ids=used,excluded_short=short,results=result,warning='Track-label permutation assumes exchangeability; across albums it cannot isolate persona from album. Within-track switching requires a separate design. Fixed prefix is a sensitivity parameter; no prediction accuracy is estimated.')
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps({'counts':counts,'families':list(result),'output':str(a.out)}))
if __name__=='__main__':main()
