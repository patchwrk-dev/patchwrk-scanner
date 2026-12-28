import json,os,subprocess
from pathlib import Path
repo='patchwrk-dev/patchwrk-scanner'
source='d80c32069ae44ff1eb914a1ea7fe083b8bf02b3c'
action='a1432dc7f26b924da0f64e7d9af6278aeb7a09c2'
def read(path):
 return json.loads(subprocess.check_output(['gh','api','repos/'+repo+'/'+path]))
def gate(get):
 if not __debug__:raise RuntimeError()
 for run,sha in [(52333743084,source),(52333832385,source),(52334486023,action)]:
  data=get('actions/runs/'+str(run))
  assert data['head_sha']==sha and data['status']=='completed' and data['conclusion']=='success',run
 for sha in (source,action):
  commit=get('commits/'+sha)
  assert commit['sha']==sha and commit['commit']['verification']['verified']
 assert get('branches/main')['commit']['sha']==os.environ['GITHUB_SHA']
 pr=get('pulls/24')
 assert pr['merged'] and pr['head']['sha']==source and pr['base']['ref']=='main'
if __name__=='__main__':gate(read)
