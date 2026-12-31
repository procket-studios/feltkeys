import os,sys,time,pickle,multiprocessing as mp,numpy as np,jax,jax.numpy as jnp,optax,data
from net import *
STEPS=int(sys.argv[1]);B=12
def loss(P,x,y,w):
  l=net(P,feats(x));y=y*.98+.001;b=optax.sigmoid_binary_cross_entropy(l,y)*w*(1+.7*(y>.5));return b[:,12:].sum()/y.shape[0]/88*1.
if __name__=='__main__':
  mp.set_start_method('spawn');q=mp.Queue(12);Wk=[mp.Process(target=data.worker,args=(q,s,B),daemon=True) for s in(int(time.time()),int(time.time())+7)];[w.start() for w in Wk]
  P=init(jax.random.PRNGKey(0))
  if len(sys.argv)>2:P=pickle.load(open('p.pkl','rb'))
  o=optax.chain(optax.clip_by_global_norm(1.),optax.adamw(optax.warmup_cosine_decay_schedule(0,2.5e-3 if len(sys.argv)<3 else 1.5e-3,200,STEPS,3e-5),weight_decay=1e-4));s=o.init(P)
  @jax.jit
  def step(P,s,E,x,y,w):
    l,g=jax.value_and_grad(loss)(P,x,y,w);u,s=o.update(g,s,P);P=optax.apply_updates(P,u);return P,s,jax.tree.map(lambda a,b:a*.998+b*.002,E,P),l
  E=P;t=time.time();L=[]
  for i in range(STEPS):
    x,y,w=q.get();P,s,E,l=step(P,s,E,x,y,w);L.append(float(l))
    if i==500:E=P
    if i%100==99:print(i+1,round(np.mean(L[-100:]),4),round(time.time()-t),'s',flush=True)
    if i%500==499 or i==STEPS-1:pickle.dump(jax.tree.map(np.asarray,E),open('p.tmp','wb'));os.replace('p.tmp','p.pkl')
  print('TRAINDONE',flush=True)
