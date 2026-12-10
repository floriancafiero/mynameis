#!/usr/bin/env python3
"""Match a locally obtained, authorized lyrics CSV to the seed manifest.
No network calls. Does not promote candidate labels to validated labels.
"""
import argparse,csv,re,unicodedata,json,hashlib
from collections import defaultdict,Counter
from pathlib import Path

def norm(x):
    x=unicodedata.normalize('NFKD',str(x or '')).casefold()
    return ''.join(c for c in x if c.isalnum())
def load(p):
    with open(p,encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def write(p,rows,fields):
    with open(p,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore'); w.writeheader(); w.writerows(rows)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input',type=Path); ap.add_argument('--out',type=Path,default=Path('private_work'))
    ap.add_argument('--artist-col',default='artist'); ap.add_argument('--title-col',default='title'); ap.add_argument('--text-col',default='lyrics'); ap.add_argument('--album-col',default='album'); ap.add_argument('--year-col',default='year'); ap.add_argument('--id-col',default='id')
    ap.add_argument('--write-private-text',action='store_true',help='Only for text you are authorized to process locally; do not redistribute.')
    a=ap.parse_args(); root=Path(__file__).parent; tracks=load(root/'tracks.csv'); releases=load(root/'releases.csv'); a.out.mkdir(parents=True,exist_ok=True)
    aliases=defaultdict(set)
    for r in releases:
        aliases[r['artist']].update(norm(x) for x in r['artist_aliases'].split('|'))
    for r in tracks: aliases[r['artist']].add(norm(r['artist']))
    wanted=defaultdict(list)
    for r in tracks:
        for alias in aliases[r['artist']]: wanted[(alias,norm(r['title']))].append(r['track_id'])
    matches=defaultdict(dict); album_matches=defaultdict(set)
    with a.input.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        required={a.artist_col,a.title_col,a.text_col}
        if not required.issubset(reader.fieldnames or []): raise SystemExit('Missing columns: '+str(required-set(reader.fieldnames or [])))
        for i,row in enumerate(reader,1):
            artist=norm(row.get(a.artist_col)); title=norm(row.get(a.title_col)); text=row.get(a.text_col) or ''
            if not text.strip(): continue
            ids=wanted.get((artist,title),[])
            if not ids: continue
            h=hashlib.sha256(text.encode()).hexdigest()
            rec=dict(source_row=i,source_id=row.get(a.id_col,''),source_artist=row.get(a.artist_col,''),source_title=row.get(a.title_col,''),source_album=row.get(a.album_col,''),source_year=row.get(a.year_col,''),sha256=h,n_lines=sum(bool(x.strip()) for x in text.splitlines()),n_tokens=len(re.findall(r"\b[\w’']+\b",text)))
            if a.write_private_text: rec['lyrics']=text
            for tid in ids: matches[tid][h]=rec
    results=[]; private=[]
    for t in tracks:
        options=list(matches[t['track_id']].values())
        if len(options)>1:
            exact=[r for r in options if r['source_album'] and norm(r['source_album'])==norm(t['release']) and (not r['source_year'] or str(r['source_year'])==str(t['year']))]
            if len(exact)==1: options=exact
        status='missing' if not options else 'matched_unique' if len(options)==1 else 'ambiguous'
        row=dict(t,match_status=status,n_matches=len(options))
        if len(options)==1:
            row.update({k:v for k,v in options[0].items() if k!='lyrics'})
            if a.write_private_text: private.append(dict(track_id=t['track_id'],**options[0]))
        results.append(row)
    fields=list(tracks[0])+['match_status','n_matches','source_row','source_id','source_artist','source_title','source_album','source_year','sha256','n_lines','n_tokens']
    write(a.out/'coverage.csv',results,fields)
    if a.write_private_text:
        with (a.out/'lyrics_private.jsonl').open('w',encoding='utf8') as f:
            for row in private: f.write(json.dumps(row,ensure_ascii=False)+'\n')
    print(dict(Counter(r['match_status'] for r in results)))
    print('No automatic validation of persona, lyricist, speaker or edition. Line and token counts refer to raw source text.')
if __name__=='__main__': main()
