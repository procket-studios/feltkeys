# single moves as sound, for loop.js: each student has one piano and one room; two takes of every move, and octaves with one key left out
import numpy as np,json,data,sys
from multiprocessing import Pool
O=json.load(open('oct.json'));L=int(1.9*16000)//512*512
def clip(G,env,ns,seed,soft):
  R=np.random.default_rng(seed);y=np.zeros(L+16000*8,np.float32);base=R.uniform(.12,.25) if soft else R.uniform(.25,.6)
  for m,o in ns:
    z=data.note(R,G,m,R.uniform(.4,1.3),base*R.uniform(.7,1.1),.12+R.normal(0,.03));i=800+int((o/200 if o else R.uniform(0,.035))*16000)
    if i<L:y[i:i+len(z)]+=z
  data.LEN=L;y=data.phone(np.random.default_rng(env),y[:L]);return (y*10**(-(10+env*7%28)/20)/np.abs(y).max()).astype('<f4')
def one(a):
  id,w,st,seed=a;P=data.pianos();N=sorted(P);G=P[N[(seed+st)%len(N)]];s0,S=O[id][w];X=[];I=[]
  for j,(t,ns) in enumerate(S):
    V=[ns,ns];ms=[m for m,_ in ns];lo=[m for m in ms if m+12 in ms]
    if lo:V+=[[n for n in ns if n[0]!=lo[-1]+12],[n for n in ns if n[0]!=lo[-1]]]
    I.append(len(V))
    for k,v in enumerate(V):X.append(clip(G,seed*3+st+int(OFF),v,seed*1000+j*10+k+st*77+OFF,st%2==1))
  f=f'lp_{id}_{w}_{st}.f32';np.concatenate(X).tofile(f);return dict(f=f,id=id,w=w,s0=s0,st=st,I=I,L=L)
OFF=int(sys.argv[1]) if len(sys.argv)>1 else 0
if __name__=='__main__':
  J=[(id,w,st,i*2+w) for i,id in enumerate(O) for w in(0,1) for st in(0,1)]
  data.pianos()
  with Pool(4) as p:o=p.map(one,J,chunksize=1)
  json.dump(o,open('loop.json','w'));print(len(o),len(data.pianos()))
