# start the wider network from the trained narrow one: old channels keep their job, new ones start small and unheard
import pickle,jax,numpy as np;from net import *
O=pickle.load(open('p_v14.pkl','rb'));c=O['o'].shape[0];P={k:np.array(v) for k,v in init(jax.random.PRNGKey(4)).items()};I=np.concatenate([np.arange(c)+j*C for j in range(4)])
for k,v in O.items():
  v=np.asarray(v)
  if k=='a':P[k][:,:c]=v
  elif k[0]=='t' and k[-1]!='b':P[k][:,:c]=0;P[k][np.ix_(I,np.arange(c))]=v
  elif k[0]=='p' and k in('p1','p2'):P[k][:,:c]=0;P[k][:c,:c]=v
  elif k=='o':P[k][:]*=.1;P[k][:c]=v
  elif v.ndim==1:P[k][...,:v.shape[0]]=v
  else:P[k][:,:c]=v
pickle.dump(P,open('p.pkl','wb'));x=np.random.default_rng(0).normal(size=(2,LEN if 0 else 4096+100*512)).astype(np.float32)*.01
print({k:v.shape for k,v in P.items()},float(np.asarray(net(P,feats(x))).mean()))
