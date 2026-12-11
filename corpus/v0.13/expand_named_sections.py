"""Conservative candidate segment extraction; no stylometric inference."""
import argparse, csv, gzip, hashlib, json, re, zipfile
from pathlib import Path
from collections import defaultdict
import pandas as pd
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
raw={}
for z in [a.root/'source_archives/mynameis_private_lyrics.zip',a.root/'source_archives/mynameis_v10_recovery_private.zip']:
 with zipfile.ZipFile(z) as f:
  for n in f.namelist():
   if n.endswith('.jsonl.gz'):
    for l in gzip.decompress(f.read(n)).splitlines():
     x=json.loads(l);assert hashlib.sha256(x['lyrics'].encode()).hexdigest()==x['sha256'];raw[x['track_id'],x['sha256']]=x
orig=pd.read_csv(a.root/'corpus/v0.06/recording_audit.csv');rec=pd.read_csv(a.root/'corpus/v0.12/recovery_audit_corrected.csv');selected=dict(zip(orig.track_id,orig.sha256));selected.update(zip(rec.track_id,rec.sha256))
m=pd.read_csv(a.root/'corpus/v0.11/cumulative_manifest.csv');targets=['Tyler, the Creator','Doja Cat','DMX','J. Cole','Kendrick Lamar','Masta Ace','Nas'];m=m[m.artist.isin(targets)]
rows=[]; audit=[]; seen=defaultdict(set)
for r in m.itertuples():
 h=selected.get(r.track_id);x=raw.get((r.track_id,h)); audit.append(dict(track_id=r.track_id,artist=r.artist,title=r.title,release=r.release,year=r.year,sha256=h or '',text_available=x is not None,source_id=x['source_id'] if x else ''))
 if not x or r.artist not in ['J. Cole','Tyler, the Creator']:continue
 lines=x['lyrics'].splitlines();heads=[(i,l.strip()) for i,l in enumerate(lines) if re.fullmatch(r'\[.*\]',l.strip())];heads.append((len(lines),'END'))
 for ((i,head),(j,_)) in zip(heads,heads[1:]):
  if ':' not in head:continue
  kind,voice=head[1:-1].split(':',1);v=voice.strip().lower(); role=None
  if r.artist=='J. Cole':
   if v=='kill edward':role='kiLL edward'
   elif v=='j. cole':role='J. Cole'
  elif v in ('dr. tc','tyler, the creator as dr. tc','tyler the creator as dr. tc'):role='Dr. TC'
  if not role:continue
  body='\n'.join(lines[i+1:j]).strip(); norm=' '.join(body.casefold().split());tokens=len(re.findall(r"\b\w+(?:['’]\w+)*\b",body));
  if not tokens:continue
  key=(r.track_id,role);duplicate=norm in seen[key];seen[key].add(norm)
  rows.append(dict(track_id=r.track_id,artist=r.artist,title=r.title,source_id=x['source_id'],sha256=h,persona=role,section=kind,start_line=i+2,end_line=j,n_tokens=tokens,exact_repeat=duplicate,eligibility='paired_exploratory_not_balanced' if r.artist=='J. Cole' else 'named_dialogue_candidate_not_balanced'))
pd.DataFrame(audit).to_csv(a.out/'remaining_artist_inventory.csv',index=False);d=pd.DataFrame(rows);d.to_csv(a.out/'named_section_candidates.csv',index=False);s=d[~d.exact_repeat].groupby(['artist','persona']).agg(tracks=('track_id','nunique'),segments=('track_id','size'),tokens=('n_tokens','sum')).reset_index();s.to_csv(a.out/'named_section_summary.csv',index=False);print(s.to_string(index=False));print(pd.DataFrame(audit).groupby('artist').text_available.agg(['size','sum']).to_string())
