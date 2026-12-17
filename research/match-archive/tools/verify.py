"""Verify archives in place; zero external calls. No write operations."""
from pathlib import Path
import json,gzip,hashlib
ROOT=Path(__file__).resolve().parents[1]
def digest(b):return hashlib.sha256(b).hexdigest()
def read(p):return (ROOT/p).read_bytes()
def check():
 manifest=json.loads(read('sha256-manifest.json'));files=manifest['files'];seen=set()
 for entry in files:
  p=entry['path'];data=read(p);assert p not in seen,p;seen.add(p);assert len(data)==entry['bytes'],p;assert digest(data)==entry['sha256'],p
 actual={str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and p.name!='sha256-manifest.json' and '__pycache__' not in p.parts and 'node_modules' not in p.parts};assert seen==actual,(seen-actual,actual-seen)
 c=json.loads(read('collection.json'));events=states=0
 for match in c['matches']:
  mid=match['match_id'];index=json.loads(read(match['index']));assert index['match_id']==mid
  for a in match['raw_artifacts']:
   raw=read(a['path']);plain=gzip.decompress(raw) if a['path'].endswith('.gz') else raw;assert len(plain)==a['original_bytes'] and digest(plain)==a['original_sha256'],a['path']
   if a['path'].endswith('/metadata.json.gz'):assert json.loads(plain)['match_info']['match_id']==mid
   if a['path'].endswith('/schema.json.gz'):assert json.loads(plain)['match_id']==mid
   if a['path'].endswith('/salts.json'):assert json.loads(plain)['match_id']==mid
   if a['path'].endswith('.zst'):assert plain[:4]==bytes.fromhex('28b52ffd')
  ev=st=0
  for stream in json.loads(read(match['streams'])):
   h=hashlib.sha256();n=0
   for part in stream['parts']:
    b=gzip.decompress(read(part['path']));assert digest(b)==part['sha256_uncompressed'],part['path'];lines=b.splitlines();assert len(lines)==part['rows'];h.update(b);n+=len(lines)
    for row in lines:
     r=json.loads(row);assert isinstance(r['tick'],int)
   assert h.hexdigest()==stream['uncompressed_sha256'] and n==stream['rows'],stream['stream']
   if stream['stream']=='state':st+=n
   else:ev+=n
  assert ev==index['event_rows']==match['event_rows'];assert st==index['state_snapshots']==match['state_snapshots'];events+=ev;states+=st
  print(f'{mid}: {ev:,} event rows; {st:,} state snapshots; verified')
 print(f'PASS: {len(files)} files; {events:,} event rows; {states:,} state snapshots')
if __name__=='__main__':check()
