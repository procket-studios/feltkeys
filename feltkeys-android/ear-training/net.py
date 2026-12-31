import jax,jax.numpy as jnp,numpy as np
NF=4096;HOP=512;SR=16000;NB=300;C=80
def win(n,fall):
  r=n-fall;return np.concatenate([np.sin(np.pi/2*(np.arange(r)+.5)/r)**2,np.cos(np.pi/2*(np.arange(fall)+.5)/fall)**2]).astype(np.float32)
W1=win(4096,512);W2=np.zeros(4096,np.float32);W2[-1024:]=win(1024,256)
W1/=W1.sum();W2/=W2.sum()
# log-frequency bins, 3 per semitone from just under A0
def fb():
  M=np.zeros((NB,NF//2+1),np.float32);b=np.arange(NF//2+1)*SR/NF
  for i in range(NB):
    m=21+(i-1)/3;f=440*2**((m-69)/12);w=max(SR/NF,f*(2**(1/36)-1));t=np.maximum(0,1-np.abs(b-f)/w);M[i]=t/max(t.sum(),1e-9) if t.sum()>0 else 0
  return M
FB=fb();HS=[.5,1,1.5,2,3,4,5,6,8]
IDX=np.stack([1+3*np.arange(88)+int(round(36*np.log2(h)))+o for h in HS for o in range(-2,3)],-1) # 88,45
IDX=np.where((IDX<0)|(IDX>=NB),NB,IDX)
EMA=.03
def feats(x): # B,LEN
  T=(x.shape[1]-NF)//HOP;ix=np.arange(NF)[None]+HOP*(np.arange(T)[:,None]+1);f=x[:,ix]
  o=[jnp.log(jnp.abs(jnp.fft.rfft(f*w))@FB.T+1e-7) for w in(W1,W2)];X=jnp.stack(o,-1) # B,T,NB,2
  mu=X.mean((2,3))
  def st(c,m):c=c+EMA*(m-c);return c,c
  _,e=jax.lax.scan(st,mu[:,0],mu.T);X=(X-e.T[:,:,None,None])/2
  X=jnp.concatenate([X,jnp.zeros_like(X[:,:,:1])],2);return X[:,:,IDX].reshape(X.shape[0],T,88,-1)
def init(k):
  P={}
  def d(n,a,b,s=1.):
    nonlocal k;k,q=jax.random.split(k);P[n]=jax.random.normal(q,(a,b))*s/np.sqrt(a);P[n+'b']=jnp.zeros(b)
  d('a',90,C,1.4);P['ap']=jnp.zeros((88,C))
  for i in(1,2):
    d(f't{i}',4*C,C,1.4);k,q=jax.random.split(k);P[f'd{i}']=jax.random.normal(q,(25,C))*.05;d(f'p{i}',C,C,.5);P[f'q{i}']=jnp.zeros((88,C))
  d('o',C,1,.3);P['ob']=P['ob']-4.;return P
TOE=np.arange(88)[None]-np.arange(88)[:,None]+12;TOE=np.where((TOE<0)|(TOE>24),25,TOE)
DIL={1:1,2:2}
def net(P,X):
  h=jax.nn.relu(X@P['a']+P['ab']+P['ap'])
  for i in(1,2):
    D=DIL[i];z=jnp.pad(h,((0,0),(3*D,0),(0,0),(0,0)));T=h.shape[1]
    s=jnp.concatenate([z[:,3*D-j*D:3*D-j*D+T] for j in range(4)],-1);t=jax.nn.relu(s@P[f't{i}']+P[f't{i}b'])
    B=t.shape[0];K=jnp.pad(P[f'd{i}'],((0,1),(0,0)))[TOE];u=jnp.matmul(t.reshape(B*T,88,C).transpose(2,0,1),K.transpose(2,1,0)).transpose(1,2,0).reshape(B,T,88,C)
    h=h+t+jax.nn.relu(u@P[f'p{i}']+P[f'p{i}b']+P[f'q{i}'])
  return (h@P['o']+P['ob'])[...,0]
