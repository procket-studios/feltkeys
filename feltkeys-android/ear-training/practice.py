# someone practising, not performing: stops, wrong keys, the same move twice, a bar again, noodling, moves left out. x.json: truth = [time, moves really played up to there]
import numpy as np,json,data,sys
from multiprocessing import Pool
Q=json.load(open('steps.json'))
def one(a):
  sid,kind,seed=a;R=np.random.default_rng(seed);G=data.pianos()['MusyngKite-acoustic_grand_piano'];S=Q[sid];ev=[];T=[];x=1.5;gap=R.uniform(.7,1.2)
  def play(j,v=None,drop=False):
    nonlocal x
    base=R.uniform(.12,.5) if v is None else v
    for i,(m,o) in enumerate(S[j]):
      if drop and i==0:continue
      ev.append((x+(o/200 if o else R.uniform(0,.035)),m,base*R.uniform(.7,1.1),gap*R.uniform(.9,2.2)))
  j=0
  while j<len(S) and x<48:
    ms=[m for m,_ in S[j]]
    if kind=='slips' and R.random()<.3:ev.append((x,max(ms)+int(R.choice([-2,-1,1,2,3,-3])),R.uniform(.2,.5),.5));x+=R.uniform(.5,1.2)
    if kind=='again' and R.random()<.3 and j:play(j-1);x+=gap
    if kind=='stops' and R.random()<.25:x+=R.uniform(1.5,5)
    if kind=='noodle' and j and j%9==0:
      k=int(R.integers(48,60))
      for d in R.permutation([0,2,4,5,7,9,11,12,14,16]):ev.append((x,k+int(d),R.uniform(.15,.5),.4));x+=.35
      x+=1
    if kind=='loop' and j and j%8==0:
      for _ in range(2):
        for q in range(j-6,j):play(q);x+=gap*.8
      x+=.6
    if kind=='drops' and j%7==5:
      if len(ms)>1 and R.random()<.6:play(j,drop=True)
      # else the whole move is left out
    else:play(j)
    j+=1;T.append([round(x,2),j]);x+=gap*R.uniform(.85,1.2)
  L=int((x+1)*16000);y=np.zeros(L+16000*8,np.float32)
  for tt,m,v,du in ev:
    z=data.note(R,G,m,du,v,.12+R.normal(0,.03));i=int(tt*16000);y[i:i+len(z)]+=z
    q=640;y[i-200:i-200+q]+=.03*v*np.sin(2*np.pi*95*np.arange(q)/16000)*np.exp(-np.arange(q)/200)
  y=y[:L//512*512];data.LEN=len(y);y=data.phone(R,y);y*=10**(-R.uniform(10,40)/20)/np.abs(y).max();f=f'pr_{sid}_{kind}.f32';y.astype('<f4').tofile(f);return dict(f=f,id=sid,kind=kind,truth=T,ev=[[round(t,2),int(m)] for t,m,_,_ in ev])
if __name__=='__main__':
  K=['slips','again','stops','noodle','loop','drops'];J=[(s,k,i*7+l+int(sys.argv[1] if len(sys.argv)>1 else 0)) for i,s in enumerate(Q) for l,k in enumerate(K)]
  with Pool(4) as p:o=p.map(one,J,chunksize=1)
  json.dump(o,open('practice.json','w'));print(len(o))
