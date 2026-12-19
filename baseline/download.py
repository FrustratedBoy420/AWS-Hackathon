"""Optional downloads. Only the requested GGUF is fetched. Verify before replacing."""
import json,sys,urllib.request,hashlib
from pathlib import Path
def main(key):
 spec=json.loads(Path('weights.json').read_text())[key]
 dest=Path(spec['save_as']);dest.parent.mkdir(exist_ok=True)
 def verify(p):
  with p.open('rb') as f:return p.stat().st_size==spec['bytes'] and hashlib.file_digest(f,'sha256').hexdigest()==spec['sha256']
 if dest.exists():
  if not verify(dest):raise ValueError('Existing file does not match expected hash. No change made.')
  print('Already verified',dest);return
 part=dest.with_suffix('.pending')
 if part.exists():raise ValueError('Partial download present, check it before retrying.')
 print(spec['source'],spec['bytes'],'bytes')
 with urllib.request.urlopen(spec['source'],timeout=180) as r,part.open('xb') as f:
  while block:=r.read(1024*1024):f.write(block)
 if not verify(part):raise ValueError('Hash or size mismatch. Check the model revision.')
 part.rename(dest)
 print('Verified',dest)
if __name__=='__main__':main(sys.argv[1])
