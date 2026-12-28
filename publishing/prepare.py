from pathlib import Path
import io,json,zipfile,subprocess,gzip,shutil
from overlay import sha,single,extension
BASE=Path(__file__).resolve().parent
def readmeta(n):return json.loads((BASE/n).read_text())
packages=readmeta('packages.json')
def download(url,path,limit):
 assert url.startswith('https://') and not path.exists()
 subprocess.run(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-filesize',str(limit),'--max-time','220','-o',str(path),url],check=True)
 assert path.is_file() and path.stat().st_size<=limit

def prepare(key,work,original=None):
 if not __debug__:raise RuntimeError('assertions required')
 m=packages[key]
 if original is None:
  original=work/'baseline.vsix'
  download(m['url'],original,10000000)
 raw=original.read_bytes()
 if raw[:2]==b'\x1f\x8b':
  with gzip.GzipFile(fileobj=io.BytesIO(raw)) as g:raw=g.read(10000000)
 assert sha(raw)==m['before']
 z=zipfile.ZipFile(io.BytesIO(raw))
 assert len(z.namelist())==len(set(z.namelist()))==33 and z.testzip() is None
 files={k[10:]:z.read(k) for k in z.namelist() if k.startswith('extension/')}
 patch=readmeta('module-change.json')
 b=files['scanner/dist/index.js'];start=b.index(patch['first'].encode())
 old=b[start:start+patch['size']]
 assert sha(old)==patch['prior']
 lines=old.decode().splitlines(keepends=True)
 new=''.join(x if isinstance(x,str) else ''.join(lines[x[0]:x[0]+x[1]]) for x in patch['edits']).encode()
 assert sha(new)==patch['after']
 extension(files,old,new)
 v=json.loads(files['package.json'])['version'].encode()
 files['package.json']=single(files['package.json'],b'"version": "'+v+b'"',b'"version": "0.2.13"')
 target=work/m['filename']
 with zipfile.ZipFile(target,'x') as w:
  for k in z.namelist():
   data=files[k[10:]] if k.startswith('extension/') else z.read(k)
   if k=='extension.vsixmanifest':data=single(data,b'Version="'+v+b'"',b'Version="0.2.13"')
   w.writestr(zipfile.ZipInfo(k,(2026,12,26,0,0,0)),data,compress_type=zipfile.ZIP_DEFLATED)
 assert sha(target.read_bytes())==m['after'], 'VSIX digest mismatch'
 return target
