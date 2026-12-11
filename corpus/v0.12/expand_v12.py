import argparse, gzip, hashlib, json, re, zipfile
from pathlib import Path
from collections import defaultdict
import pandas as pd
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path('/mnt/data'));p.add_argument('--out',type=Path);a=p.parse_args();root=a.root;out=a.out or root/'mynameis_v12';out.mkdir(exist_ok=True,parents=True)
def read(v,f):return pd.read_csv(root/f'mynameis_v{v:02d}'/f,keep_default_na=False)
def save(d,f):pd.DataFrame(d).to_csv(out/f,index=False)
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def tok(s):return len(re.findall(r"\b\w+(?:['’]\w+)*\b",s))
raw={}; by=defaultdict(list)
for z,f in [('mynameis_private_lyrics.zip','lyrics_candidates.jsonl.gz'),('mynameis_v10_recovery_private.zip','lyrics_candidates.jsonl.gz'),('mynameis_v10_recovery_private.zip','lrclib/lrclib_candidates.jsonl.gz')]:
 with zipfile.ZipFile(root/z) as zz:
  for l in gzip.decompress(zz.read(f)).splitlines():
   x=json.loads(l);assert sha(x['lyrics'])==x['sha256'];raw[x['track_id'],x['sha256']]=x;by[x['track_id']].append(x)
meta=read(11,'cumulative_manifest.csv').set_index('track_id');audit=read(11,'recovery_audit.csv');audit['source_id']=audit.source_id.astype(str);versions=read(11,'recovery_versions.csv');orig=read(6,'recording_audit.csv')
selected={r.track_id:r.sha256 for r in orig.itertuples() if (r.track_id,r.sha256) in raw};selected.update(dict(zip(audit.track_id,audit.sha256)))
# Exact duplicates across different recording identifiers. Correct Temporary, which was actually Fuel.
dup=pd.concat([orig[['track_id','sha256']],audit[['track_id','sha256']]]).drop_duplicates();dup=dup[dup.groupby('sha256').track_id.transform('nunique')>1].copy();dup=dup.merge(meta.reset_index()[['track_id','artist','title','release']],on='track_id');dup['disposition']='quarantine_same_hash_until_edition_review';dup.loc[dup.track_id=='T0282','disposition']='correct_Fuel_keep';dup.loc[dup.track_id=='T0287','disposition']='wrong_text_replace';save(dup,'cross_recording_hash_audit.csv')
correct=next(x for x in by['T0287'] if str(x['source_id'])=='12225982');assert correct['sha256']!=selected['T0282'];old_hash=selected['T0287'];selected['T0287']=correct['sha256'];idx=audit.track_id.eq('T0287');
for k in ['source_id','source_artist','source_title','source_album','sha256','album_agrees','duration']:audit.loc[idx,k]=correct[k]
audit.loc[idx,'n_words']=tok(correct['lyrics']);audit.loc[idx,'duration_delta']=0;audit.loc[idx,'recording_status']='content_corrected_candidate_review_required';save(audit,'recovery_audit_corrected.csv')
versions['selected_v12']=versions['selected'];versions.loc[versions.track_id.eq('T0287'),'selected_v12']=versions.loc[versions.track_id.eq('T0287'),'source_id'].astype(str).eq('12225982');versions['content_audit']='';versions.loc[versions.track_id.eq('T0287') & versions.sha256.eq(old_hash),'content_audit']='wrong_recording_contains_Fuel';save(versions,'recovery_versions_corrected.csv')
em=read(11,'eminem_2024_review.csv');em['source_id']=em.source_id.astype(str);forcols=[k for k in audit.columns if k in em.columns];em=em.set_index('track_id');em.loc['T0287',[k for k in forcols if k!='track_id']]=audit.set_index('track_id').loc['T0287',[k for k in forcols if k!='track_id']];em=em.reset_index();save(em,'eminem_2024_review_corrected.csv');anchors=read(11,'eminem_2024_timed_anchors.csv');anchors.loc[anchors.track_id.eq('T0287'),'status']='superseded_wrong_transcript_realign_required';save(anchors,'eminem_timed_anchors_audit.csv')
# Re-align only the superseded Temporary time locators against the corrected synchronized text.
sync=correct['synced_lyrics'];times=[]
for i,l in enumerate(sync.splitlines(),1):
 m=re.match(r'^\[(\d+):(\d+(?:\.\d+)?)\]',l)
 if m:times.append((i,int(m.group(1))*60+float(m.group(2))))
realigned=anchors[anchors.track_id.eq('T0287')].copy();realigned['source_id']=str(correct['source_id']);realigned['sha256']=correct['sha256'];realigned['synced_sha256']=sha(sync)
for i,r in realigned.iterrows():
 start=float(r.anchor_start_seconds);end=float(r.anchor_end_seconds);j,t=min(times,key=lambda x:abs(x[1]-start));realigned.loc[i,'nearest_synced_line']=j;realigned.loc[i,'nearest_timestamp']=t;realigned.loc[i,'anchor_offset_seconds']=round(abs(t-start),3);realigned.loc[i,'alignment_status']='nearby_timestamp' if abs(t-start)<=2 else 'not_aligned';realigned.loc[i,'lines_starting_in_window']=';'.join(str(j) for j,t in times if start<=t<end);realigned.loc[i,'status']='corrected_source_audio_review_required'
save(realigned,'temporary_realigned_anchors.csv')
segments=[]
def add(tid,persona,design,lo,hi,source,note,basis='manual_context',first=0,last=None):
 h=selected[tid];x=raw[tid,h];lines=x['lyrics'].splitlines();assert 1<=lo<=hi<=len(lines);ls=lines[lo-1:hi];ls[0]=ls[0][first:];
 if last is not None:ls[-1]=ls[-1][:last]
 text='\n'.join(ls);n=tok(text);assert n>0 and not re.search(r'^\s*\[.*\]\s*$',text,re.M);m=meta.loc[tid];segments.append(dict(track_id=tid,source_id=x['source_id'],sha256=h,artist=m.artist,title=m.title,release=m.release,year=m.year,start_line=lo,end_line=hi,first_line_start_char=first,last_line_end_char_exclusive='' if last is None else last,n_tokens=n,persona=persona,design=design,basis=basis,source_url=source,note=note,final_eligibility='pending',lyricist_status='unverified'))
def headers(tid,persona,design,pattern,source,note,basis='header_plus_context'):
 lines=raw[tid,selected[tid]]['lyrics'].splitlines();heads=[]
 for i,l in enumerate(lines):
  m=re.match(r'^\s*\[([^\]]+)\]\s*$',l)
  if m:heads.append((i,m.group(1)))
 for j,(i,h) in enumerate(heads):
  if not re.fullmatch(pattern,h,re.I):continue
  lo=i+1;hi=heads[j+1][0] if j+1<len(heads) else len(lines)
  while lo<hi and not lines[lo].strip():lo+=1
  while hi>lo and not lines[hi-1].strip():hi-=1
  if lo<hi:add(tid,persona,design,lo+1,hi,source,note,basis)
# Tech N9ne: independent second transcription attributes verses to Tech, chorus shared.
tech='https://www.lyricskid.com/lyrics/tech-n9ne-lyrics/i-get-it-now-lyrics.html;https://www.ohhla.com/anonymous/tech9ne/thestorm/iget_now.9ne.txt;https://www.xxlmag.com/tech-n9ne-album-tracklist-logic-problem/'
headers('T0528','Clown','tech_three_act_alternative',r'Verse\s*\d+',tech,'Act assignment and corroborating transcript headings; shared chorus, intro and outro excluded.')
# Ghostface: death/resurrection arc; after transformation not a wholly independent persona.
ghost='https://www.xxlmag.com/the-making-of-ghostface-killah-and-adrian-younge-twelve-reasons-to-die/;https://www.allmusic.com/album/mw0002499921'
for t in ['T0427','T0428']:headers(t,'Tony Starks (pre-transformation candidate)','ghostface_story_phase',r'Verse\s*\d+',ghost,'Solo verse headings, story before transformation; verify narrative point of view.')
add('T0435','Ghostface (post-transformation candidate)','ghostface_story_phase',14,31,ghost,'First verse identifies resurrected narrator; exclude other performers and chorus. No audio validation.')
add('T0437','Ghostface (post-transformation candidate)','ghostface_story_phase',1,31,ghost,'First part, post-resurrection self-identification; later part left out for role ambiguity. No audio validation.')
# Nicki: keep disputed rap comparison distinct, not confirmed non-Roman. Document contrary source.
nicki='https://www.nme.com/reviews/reviews-nicki-minaj-13014-316415;https://www.avclub.com/nicki-minaj-pink-friday-roman-reloaded-1798172227;https://www.theguardian.com/music/2012/apr/05/nicki-minaj-pink-friday-review'
for t in ['T0565','T0566','T0569','T0571']:headers(t,'Nicki (rap comparator; role unresolved)','nicki_rap_comparator',r'Verse(?:\s*\d+)?:\s*Nicki Minaj',nicki,'Target rapper only; critics disagree about Roman attribution. Not a verified opposite persona.')
headers('T0567','Nicki (rap comparator; role unresolved)','nicki_rap_comparator',r'Verse\s*\d+',nicki,'Solo verses; contested Roman attribution, not proof of non-Roman.')
headers('T0581','Roman Zolanski (critical attribution)','nicki_roman_candidate',r'Verse\s*\d+','https://music.apple.com/us/album/pink-friday-roman-reloaded/1443138498','Apple Music editorial assigns Roman; contrary critical interpretation exists. Exclude refrain/chorus.')
# Yachty: independent editorial identifies mode; still confounded with singing.
boat='https://music.apple.com/us/album/lil-boat/1440889951'
for t in ['T0614','T0620']:headers(t,'Lil Yachty (credit, persona uncertain)','yachty_small_mode_sensitive',r'Verse(?:\s*\d+)?',boat,'Editorial situates this song in Yachty side; delivery and alias-vs-persona remain uncertain.')
# Redman episode 6: only clearly named Redman blocks, excluding inline role changes and phone voices.
red='https://www.qobuz.com/ca-en/album/red-gone-wild-redman/0060249862932;https://www.thefader.com/2007/03/08/redmans-return'
for lo,hi in [(5,19),(32,37),(44,47),(51,56),(62,69)]:add('T0773','Sooperman Luva (series context)','redman_series_auxiliary',lo,hi,red,'Named Redman turns in episode 6; speaker self-identifies; exclude Hurricane G and other dialogue.')
# Eminem 2024: hand-aligned clean lines of distinct turns; no inference from style.
lev='https://www.textezurkunst.de/de/issues/death-drive-and-sublimation/tamara-levitz-eminems-truth-tzk-137/'
for lo,hi in [(11,16),(41,41),(47,49),(60,64),(74,74),(80,82),(86,86),(88,91),(135,135),(141,142),(144,144),(149,150)]:
 # omit interjections and mixed lines rather than silently deleting words
 lines=raw['T0285',selected['T0285']]['lyrics'].splitlines();
 for i in range(lo,hi+1):
  if tok(lines[i-1]) and '(' not in lines[i-1] and ')' not in lines[i-1]:add('T0285','Marshall Mathers','eminem_2024_paired',i,i,lev,'Dialogue-turn interpretation supported by published analysis; omit overlapping ad-libs; audio review required.')
for lo,hi in [(30,33),(51,56),(69,69),(72,72),(77,78),(83,85),(94,98),(105,114),(116,124),(136,138)]:
 lines=raw['T0285',selected['T0285']]['lyrics'].splitlines()
 for i in range(lo,hi+1):
  if tok(lines[i-1]) and '(' not in lines[i-1] and ')' not in lines[i-1] and '"' not in lines[i-1]:add('T0285','Slim Shady','eminem_2024_paired',i,i,lev,'Dialogue-turn interpretation; omit overlapping ad-libs; audio review required.')
# Additional biographical voice candidates (not a blanket post-GC2 assignment).
math='https://www.independent.co.uk/arts-entertainment/music/reviews/eminem-review-death-of-slim-shady-coup-de-grace-b2583661.html;'+lev
for lo,hi in [(33,46),(56,74),(88,100),(102,103)]:add('T0287','Marshall Mathers (biographical voice candidate)','eminem_2024_biographical',lo,hi,math,'Corrected source; exclude Skylar Grey chorus, child recordings, and mixed line 101.')
for lo,hi in [(17,30),(38,39),(41,52),(60,64),(66,73)]:add('T0291','Marshall Mathers (biographical voice candidate)','eminem_2024_biographical',lo,hi,math,'Counterfactual biographical narration; exclude Jelly Roll sampled chorus and family recordings.')
s=pd.DataFrame(segments);save(s,'new_segment_candidates.csv');keys=['design','artist','persona','track_id','title','release','year','sha256'];songs=s.groupby(keys).agg(n_segments=('start_line','size'),n_tokens=('n_tokens','sum')).reset_index();save(songs,'new_song_candidates.csv')
# Expand existing matched groups using only previously annotated candidates of same design.
main=read(11,'combined_balanced_inventory.csv');oldmain=main.copy();v7=read(7,'song_persona_candidates.csv').rename(columns={'persona_candidate':'persona','recording_sha256':'sha256'});v7['title']=v7.track_id.map(meta.title);v7['design']='v07_extended';v8=read(8,'expanded_song_candidates.csv').rename(columns={'v08_persona':'persona','v08_design':'design'});pool=pd.concat([v7,v8],ignore_index=True);pool=pool[pool.n_tokens.ge(100)]
for artist,design in [('MF DOOM','v07_extended'),('Gunna','project_proxy')]:
 group=main[main.artist.eq(artist)];g=pool[pool.artist.eq(artist)&pool.design.eq(design)&pool.persona.isin(group.persona)&~pool.track_id.isin(main.track_id)&~pool.sha256.isin(main.sha256)].drop_duplicates('track_id');counts=g.groupby('persona').size();n=min([int(counts.get(x,0)) for x in group.persona.unique()]);
 for person in group.persona.unique():
  a=g[g.persona.eq(person)].sort_values(['n_tokens','track_id'],ascending=[False,True]).head(n).copy();a['origin']='v12_prior_candidate_extension';main=pd.concat([main,a[main.columns]],ignore_index=True)
assert main.track_id.is_unique and main.sha256.is_unique;assert (main.n_tokens>=100).all();assert (main.groupby(['artist','persona']).size().groupby(level=0).nunique()==1).all();save(main,'combined_balanced_inventory.csv');save(main[~main.track_id.isin(oldmain.track_id)],'main_additions.csv')
# Independent alternative samples; no forced promotions into main.
aux=read(11,'auxiliary_balanced_sample.csv');v9=read(9,'new_song_candidates.csv');v10=read(10,'new_song_candidates.csv');v11=read(11,'new_song_candidates.csv');base=pd.concat([v9,v10,v11,songs],ignore_index=True);cols=list(aux.columns)
def choose(d,ids,design=None,persona=None):
 x=d[d.track_id.isin(ids)].copy();assert x.track_id.is_unique and len(x)==len(ids),(ids,x.track_id.tolist());
 if design:x['design']=design
 if persona:x['persona']=persona
 assert x.n_tokens.ge(100).all(),x[['track_id','n_tokens']];return x[cols]
# Four independent episodes, not parts of same episode.
aux=aux[~((aux.artist.eq('Redman'))&aux.track_id.eq('T0426'))];aux=pd.concat([aux,choose(songs,['T0773'],'redman_series_auxiliary')],ignore_index=True)
# Rico 5+5, mixed project proxy; keep explicit Trust Issues out of opposite group.
aux=pd.concat([aux,choose(v9,['T0658'],'rico_project_auxiliary','Tacobella (project context)'),choose(v11,['T0819'],'rico_project_auxiliary','Nasty (project context; mixed)')],ignore_index=True)
# Yachty 4+4, sensitivity only.
aux=pd.concat([aux,choose(v10,['T0616'],'yachty_small_mode_sensitive'),choose(v11,['T0828'],'yachty_small_mode_sensitive'),choose(songs,['T0614','T0620'],'yachty_small_mode_sensitive')],ignore_index=True)
# Ghostface 4+4 same album: four pre-transformation named verses and four post-transformation candidate tracks.
pre=choose(v11,['T0429','T0430','T0431','T0432'],'ghostface_story_phase');post=choose(v11,['T0434','T0436'],'ghostface_story_phase');post2=choose(songs,['T0435','T0437'],'ghostface_story_phase');aux=pd.concat([aux,pre,post,post2],ignore_index=True)
assert aux.track_id.is_unique and aux.sha256.is_unique;assert not set(aux.track_id)&set(main.track_id);assert not set(aux.sha256)&set(main.sha256);assert all((r.track_id,r.sha256) in raw for r in pd.concat([main,aux]).itertuples());assert (aux.groupby(['artist','persona']).size().groupby(level=0).nunique()==1).all();save(aux,'auxiliary_balanced_sample.csv')
# Separate Nicki rap-only sensitivity comparison: cannot assume other tracks non-Roman.
roman=choose(pd.concat([v9,v11]),['T0568','T0582','T0583','T0826'],'nicki_rap_comparison','Roman Zolanski');ng=songs[songs.design.eq('nicki_rap_comparator') & songs.n_tokens.ge(100)].sort_values(['n_tokens','track_id'],ascending=[False,True]);n=min(4,len(ng));nn=pd.concat([roman.head(n),ng.head(n)[cols].assign(design='nicki_rap_comparison')]);save(nn,'nicki_rap_sensitivity.csv')
# Three-act Tech sample in 2016, alternative to 6+6; same artist and overlapping songs, never pool.
t=v7[v7.artist.eq('Tech N9ne')].copy();t=pd.concat([t,songs[songs.design.eq('tech_three_act_alternative')]],ignore_index=True);t=t[t.n_tokens.ge(100)].copy();t['explicit_verse_tokens']=t.explicit_verse_tokens.fillna(t.n_tokens);tt=pd.concat([t[t.persona.eq(k)].sort_values(['explicit_verse_tokens','n_tokens','track_id'],ascending=[False,False,True]).head(4) for k in ['King','Clown','G']]);tt['design']='tech_three_act_alternative';assert len(tt)==12;save(tt[cols],'tech_three_act_sample.csv')
# Coverage and transparent counts; no text output.
progress=read(11,'artist_progress_v11.csv');progress['balanced_main_v12']=progress.artist.map(main.groupby('artist').size()).fillna(0).astype(int);progress['balanced_aux_v12']=progress.artist.map(aux.groupby('artist').size()).fillna(0).astype(int);save(progress,'artist_progress_v12.csv');save(songs[songs.design.eq('eminem_2024_paired')],'eminem_2024_paired_summary.csv');save(pd.concat([main.assign(sample='main'),aux.assign(sample='auxiliary')],ignore_index=True).groupby(['sample','artist','persona']).agg(tracks=('track_id','nunique'),tokens=('n_tokens','sum')).reset_index(),'sample_summary.csv')
summary=dict(main_tracks=len(main),main_artists=main.artist.nunique(),main_personas=main.groupby(['artist','persona']).ngroups,aux_tracks=len(aux),aux_artists=aux.artist.nunique(),aux_personas=aux.groupby(['artist','persona']).ngroups,main_added=len(main)-len(oldmain),new_segment_rows=len(s),new_segment_recordings=s.track_id.nunique(),new_song_persona_rows=len(songs),cross_hash_flagged=dup.track_id.nunique(),tech_three_way=len(tt),nicki_sensitivity=len(nn),eminem_pair=songs[songs.design.eq('eminem_2024_paired')][['persona','n_tokens']].to_dict('records'))
(out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2));print(progress.to_string(index=False))
