from hashlib import sha256
import json,re
def sha(b):return sha256(b).hexdigest()
def dump(d):return (json.dumps(d,indent=2,ensure_ascii=False)+'\n').encode()
def single(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b)
def engine(files,old,new):
 b=files['dist/index.js']
 assert new not in b
 b=single(b,old,new)
 assert b'7.8.5' not in b
 b=single(b,b'scannerVersion: false ? null : "0.1.0"',b'scannerVersion: false ? null : "0.1.1"')
 fingerprint=re.search(rb'buildFingerprint: false \? null : "([0-9a-f]{64})"',b)[1]
 files['dist/index.js']=single(b,fingerprint,sha(b).encode())
 files['package.json']=single(files['package.json'],b'"version": "0.1.0"',b'"version": "0.1.1"')
 files['THIRD_PARTY_NOTICES.txt']=single(files['THIRD_PARTY_NOTICES.txt'],b'semver 7.8.5:',b'semver 7.8.6:')

def extension(files,old,new):
 prefix='scanner/'
 a=json.loads(files[prefix+'integrity.json'])
 part={k:files[prefix+k] for k in a['files']}
 for k,b in part.items():assert sha(b)==a['files'][k]
 assert new not in part['dist/index.js']
 engine(part,old,new)
 for k,b in part.items():files[prefix+k]=b
 a['files']={k:sha(b) for k,b in part.items()}
 before=a['archive']
 a['archive']=sha(json.dumps(a['files'],sort_keys=True,separators=(',',':')).encode())
 a['identityKind']='sha256-canonical-sorted-file-map'
 a['securityOverlay']={'advisory':'GHSA-rfgr-cjwv-66j6','parent':before,'semver':'7.8.6','moduleSha256':sha(new)}
 files[prefix+'integrity.json']=dump(a)
 files['src/runner.cjs']=single(files['src/runner.cjs'],before.encode(),a['archive'].encode())
 files['src/sidebar.cjs']=files['src/sidebar.cjs'].replace(b'Scanner v0.1.0',b'Scanner v0.1.1')
