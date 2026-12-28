from prepare import prepare,packages,sha,BASE
import os,subprocess,tempfile,sys
from pathlib import Path
def publish(store):
 if not __debug__:raise RuntimeError()
 assert store in ('marketplace','openvsx')
 for name in ('VSCE_PAT','OVSX_PAT','OVSX_ID_TOKEN','OVSX_REGISTRATION_CODE','OVSX_REGISTRY_URL'):
  assert not os.getenv(name)
 assert os.environ['ACTIONS_ID_TOKEN_REQUEST_URL'].startswith('https://') and os.environ['ACTIONS_ID_TOKEN_REQUEST_TOKEN']
 tools=BASE/store/'node_modules'/'.bin'
 if store=='marketplace':
  keys=['vscode-linux-x64','vscode-darwin-x64','vscode-darwin-arm64']
  cmd=[tools/'vsce','publish','--oidc','--packagePath']
 else:
  keys=['cursor-darwin-arm64']
  cmd=[tools/'ovsx','publish','--trusted-publishing','--registryUrl','https://open-vsx.org','--oidcAudience','https://open-vsx.org']
 with tempfile.TemporaryDirectory() as work:
  jobs=[]
  for key in keys:
   folder=Path(work)/key
   folder.mkdir()
   jobs.append((prepare(key,folder),packages[key]['after']))
  for path,digest in jobs:
   assert sha(path.read_bytes())==digest
   print(path.name,digest,flush=True)
   subprocess.run([*cmd,path],check=True,cwd=work,stdin=subprocess.DEVNULL,timeout=120)
if __name__=='__main__':publish(sys.argv[1])
