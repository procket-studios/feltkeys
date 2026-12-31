# find a recorded performance (MAESTRO) of each scored piece and line it up note by note. ex/<id>.json as expr.py
import numpy as np,mido,json,csv,glob,os,sys,re
from multiprocessing import Pool
R=list(csv.DictReader(open(glob.glob('ml/mid/*/*.csv')[0])));D=os.path.dirname(glob.glob('ml/mid/*/*.csv')[0])
def perf(f):
  c='ex/perf/'+os.path.basename(f)+'.npz'
  if os.path.exists(c):z=np.load(c);return z['n'],z['p']
  m=mido.MidiFile(f);t=0;on={};N=[];P=[]
  for e in m:
    t+=e.time
    if e.type=='note_on' and e.velocity:on.setdefault(e.note,[]).append((t,e.velocity))
    elif e.type in('note_on','note_off') and on.get(e.note):s,v=on[e.note].pop(0);N.append((s,e.note,t-s,v))
    elif e.type=='control_change' and e.control==64:P.append((t,e.value))
  N=np.array(sorted(N));P=np.array(P or [(0,0)]);np.savez(c,n=N,p=P);return N,P
def score(id):
  r=json.load(open(f'c2out/{id}.json'));n=np.array(r['n']).reshape(-1,3);t=np.cumsum(n[:,0]).astype(float);g=np.array(r['g']).reshape(-1,2)
  a=t.copy();
  if len(g):a[g[:,0].astype(int)]+=g[:,1]
  o=set(r['o']);return r,t,a,n[:,2]%128,o
def chroma(on,p,w=None):
  M=np.zeros((len(on),88),np.float32)
  for i,q in enumerate(on):M[i,[x-21 for x in q]]=1
  return M
def group(t,p,gap):
  G=[];T=[]
  for x,q in zip(t,p):
    if G and x-T[-1]<=gap:G[-1].append(int(q))
    else:G.append([int(q)]);T.append(x)
  return T,G
def shingles(p,k=4):return {tuple(p[i:i+k]) for i in range(len(p)-k+1)}
CM=dict(Bach='Bach',Beethoven='Beethoven',Chopin='Chopin',Liszt='Liszt',Mozart='Mozart',Haydn='Haydn',Scarlatti='Scarlatti',Schubert='Schubert',Schumann='Schumann',Brahms='Brahms',Debussy='Debussy',Rachmaninoff='Rachmaninoff',Ravel='Ravel',Scriabin='Scriabin',Tchaikovsky='Tchaikovsky',Balakirev='Balakirev',Glinka='Glinka|Balakirev')
def sig(p):
  # order-insensitive small windows: robust to chord order; every 6 notes in a row as a sorted set
  return {hash(tuple(sorted(p[i:i+5]))) for i in range(len(p)-4)}
def psig(r):N,_=perf(f"{D}/{r['midi_filename']}");return r['midi_filename'],sig(N[:,1].astype(int).tolist())
def find(a):
  id,c=a;_,t,at,p,o=score(id);k=[i for i in np.lexsort((p,at)) if i not in o];s=sig(p[k].tolist());pat=CM.get(c)
  if not pat:return id,[]
  z=sorted(((len(s&S[f])/len(s),f) for f in S if re.search(pat,C[f])),reverse=True)[:3];return id,z
if __name__=='__main__':
  os.makedirs('ex/perf',exist_ok=True);C={r['midi_filename']:r['canonical_composer'] for r in R}
  s=open('/home/user/feltkeys/songs.js').read();L=[(x['id'],x['c'].split(',')[0].split(' ')[0]) for x in json.loads(s[s.index('SONGS=')+6:s.rindex(';')]) if x.get('g') and 'st' in json.load(open(f"c2out/{x['id']}.json"))]
  U=[r for r in R if any(re.search(v,r['canonical_composer']) for v in CM.values())]
  with Pool(4) as q:S=dict(q.map(psig,U,chunksize=8))
  with Pool(4) as q:M=dict(q.map(find,L,chunksize=4))
  json.dump(M,open('ex/find.json','w'));h=[z[0][0] for z in M.values() if z];print(len(L),len(h),np.histogram(h,np.arange(0,1.05,.1)))
