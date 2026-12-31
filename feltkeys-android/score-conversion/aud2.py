# independent check: read the same score with music21 and compare every printed main note (time, key) with what the app will show
import json,sys,warnings,re;warnings.filterwarnings('ignore')
from multiprocessing import Pool
from conv2 import jobs
def one(j):
  id,f,chk=j
  try:
    from music21 import converter,harmony
    s=converter.parse(f,format='humdrum' if f.endswith('krn') else None);A=set()
    for p in s.parts:
      for m in p.getElementsByClass('Measure'):
        for n in m.recurse().notes:
          if n.duration.isGrace or not hasattr(n,'pitches') or isinstance(n,harmony.ChordSymbol) or n.style.hideObjectOnPrint:continue
          t=float(m.offset)+float(n.getOffsetInHierarchy(m))
          for q in (n.notes if n.isChord else [n]):
            tie=q.tie or (n.tie if not n.isChord else None)
            if tie and tie.type in('stop','continue'):continue
            A.add((round(t*120),q.pitch.midi))
    B={tuple(x) for x in chk};near=lambda x,Y:any((x[0]+d,x[1]) in Y for d in(0,-1,1,-2,2))
    
    if '--' in id or 1:
      import difflib,itertools
      Q=lambda Z:[tuple(p for _,p in g) for _,g in itertools.groupby(sorted(Z),key=lambda x:x[0])]
      if sum(not near(x,B) for x in A)+sum(not near(x,A) for x in B):
        u,v=Q(A),Q(B);m=difflib.SequenceMatcher(None,u,v,False);bad=[(k,u[i:j][:3],v[p:q][:3]) for k,i,j,p,q in m.get_opcodes() if k!='equal'];x=sum(len(set(y)) for k,i,j,p,q in m.get_opcodes() if k!='equal' for y in u[i:j]);y=sum(len(set(y)) for k,i,j,p,q in m.get_opcodes() if k!='equal' for y in v[p:q])
        return id,len(A),len(B),x,y,bad[:5],''
    a=[x for x in A if not near(x,B)];b=[x for x in B if not near(x,A)];return id,len(A),len(B),len(a),len(b),sorted(a)[:4],sorted(b)[:4]
  except Exception as e:return id,0,0,-1,-1,repr(e)[:100],''
if __name__=='__main__':
  import glob,os,subprocess
  if len(sys.argv)>1:
    F=json.load(open('files.json'))
    for id in sys.argv[1:]:
      r=json.load(open(f'c2out/{id}.json'))
      if isinstance(r,dict):json.dump(one((id,F[id],r['chk'])),open(f'aud/{id}.json','w'))
  else:
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs('aud',exist_ok=True);T=[os.path.basename(f)[:-5] for f in sorted(glob.glob('c2out/*.json')) if not os.path.exists('aud/'+os.path.basename(f))]
    with ThreadPoolExecutor(4) as p:list(p.map(lambda c:subprocess.run([sys.executable,'aud2.py',*c],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL),[T[i:i+5] for i in range(0,len(T),5)]))
