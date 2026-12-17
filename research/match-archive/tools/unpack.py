"""Unpack one archived metadata JSON or stream to a NEW path; no network."""
import argparse,gzip,json,pathlib,shutil
root=pathlib.Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('match_id',type=int);p.add_argument('stream');p.add_argument('output',type=pathlib.Path);a=p.parse_args();directory=root/'matches'/str(a.match_id)
if a.stream in ('metadata','schema'):
 paths=[directory/(a.stream+'.json.gz')]
else:
 s=next((s for s in json.loads((directory/'streams.json').read_text()) if s['stream']==a.stream),None)
 if s is None:p.error('stream not present; check index.json and streams.json')
 paths=[root/part['path'] for part in s['parts']]
with a.output.open('xb') as out:
 for path in paths:
  with gzip.open(path,'rb') as src:shutil.copyfileobj(src,out)
print(a.output)
