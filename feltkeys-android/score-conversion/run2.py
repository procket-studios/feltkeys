# each worker process takes a slice and saves every piece as it is done; a crash loses one piece, which is noted and skipped
import json,os,sys,subprocess
from conv2 import jobs,one
if len(sys.argv)>1:
  import signal
  for id in sys.argv[1:]:
    open(f'c2out/{id}.try','w').write('');r=one((id,jobs.F[id]) if hasattr(jobs,'F') else (id,json.load(open('files.json'))[id]));signal.alarm(0)
    json.dump(r,open(f'c2out/{id}.json','w'));os.remove(f'c2out/{id}.try')
else:
  from concurrent.futures import ThreadPoolExecutor
  S,F=jobs();ids=[s['id'] for s in S if s.get('g')];json.dump(F,open('files.json','w'));todo=[i for i in ids if not os.path.exists(f'c2out/{i}.json') and not os.path.exists(f'c2out/{i}.try')]
  ch=[todo[i:i+6] for i in range(0,len(todo),6)]
  with ThreadPoolExecutor(4) as p:list(p.map(lambda c:subprocess.run([sys.executable,'run2.py',*c],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL),ch))
  print('left',[i for i in ids if not os.path.exists(f'c2out/{i}.json')])
