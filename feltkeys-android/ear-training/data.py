import numpy as np,glob,mido,os,subprocess,io,re
from scipy.signal import fftconvolve,butter,lfilter
from concurrent.futures import ThreadPoolExecutor
SR=16000;HOP=512;T=100;PRE=4096;LEN=PRE+T*HOP
N={'C':0,'Db':1,'D':2,'Eb':3,'E':4,'F':5,'Gb':6,'G':7,'Ab':8,'A':9,'Bb':10,'B':11,'Ds':3,'Fs':6}
def dec(f):
  a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
  if len(a)<4000:return None
  e=np.sqrt(np.convolve(a[:16000]**2,np.ones(80)/80,'same'));s=int(np.argmax(e>.12*e.max()));return a[max(0,s-32):][:16000*5]/(np.abs(a).max()+1e-9)
def pianos():
  if os.path.exists('sf.npz.npy'):return np.load('sf.npz.npy',allow_pickle=True).item()
  P={}
  J=[(d.split('/')[-1],f) for d in glob.glob('sf/*') for f in glob.glob(d+'/*.mp3')]+[('Salamander',f) for f in glob.glob('/home/user/feltkeys/piano/*.mp3')]
  with ThreadPoolExecutor(4) as p:
    for (d,f),a in zip(J,p.map(lambda x:dec(x[1]),J)):
      m=re.match(r'([A-G][bs]?)(\d)',os.path.basename(f));k=12*(int(m[2])+1)+N[m[1]]
      if a is not None and 21<=k<=108:P.setdefault(d,{})[k]=a
  np.save('sf.npz.npy',P,allow_pickle=True);return P
def midi(f):
  t=0;o=[]
  for x in mido.MidiFile(f):
    t+=x.time
    if x.type=='note_on' and x.velocity>0:o.append((t,x.note))
  return np.array(o)
def corpus(split):
  return [(np.load(f,mmap_mode='r'),midi(f[:-4]+'.mid')) for f in sorted(glob.glob(f'mae/{split}_*.npy'))]
def resamp(a,r,n):
  x=np.arange(n)*r;x=x[x<len(a)-1];i=x.astype(int);f=x-i;return a[i]*(1-f)+a[i+1]*f
def real(R,C):
  a,ev=C[R.integers(len(C))];r=2**(R.uniform(-.5,.5)/12);n=int(LEN*r)+4;s=R.integers(0,max(1,len(a)-n));y=resamp(np.asarray(a[s:s+n],np.float32),r,LEN);y=np.pad(y,(0,LEN-len(y)))
  t0=s/SR;e=ev[(ev[:,0]>t0-.3)&(ev[:,0]<t0+n/SR)];return y,[((t-t0)/r,int(m)) for t,m in e]
def note(R,P,m,dur,v,det):
  ks=[k for k in P if abs(k-m)<=2];
  if not ks:return None
  k=min(ks,key=lambda q:abs(q-m));y=resamp(P[k],2**((m-k+det)/12),int((dur+.6)*SR));g=np.ones(len(y));d=int(dur*SR)
  if d<len(y):g[d:]=np.exp(-np.arange(len(y)-d)/SR/R.uniform(.04,.2))
  y=y*g*v
  if v<.5:b,aa=butter(1,min(.95,(440*2**((m-69)/12)*2+800+6000*v)/8000));y=lfilter(b,aa,y)
  return y
def synth(R,Ps):
  P=Ps[R.integers(len(Ps))];y=np.zeros(LEN+SR*8,np.float32);ev=[];t=R.uniform(0,.8);wide=R.random()<.45;c=int(R.integers(24,107) if wide else np.clip(R.normal(62,11),28,100));gap=R.choice([.12,.2,.3,.45,.7,1.1]);mode=R.random();base=R.uniform(-.5,.5);hold=R.choice([.6,1,1.5,4]);k=1 if mode<.55 else R.integers(2,6)
  roll=R.random()<.3;rep=R.random()<.2 # hands that roll their chords, tunes that repeat a key
  if R.random()<.15:gap=R.uniform(.05,.1)
  while t<LEN/SR:
    c=c if rep and R.random()<.5 else int(R.integers(21,109)) if wide and R.random()<.3 else int(np.clip(c+R.choice([-12,-7,-5,-4,-3,-2,-1,0,1,2,3,4,5,7,12]),21,108));c+=0 if wide else (-7 if c>90 else 7 if c<36 else 0);ms={c}
    kk=k if mode<.55 or R.random()<.7 else 1
    while len(ms)<kk:ms.add(int(np.clip(c+R.choice([-24,-19,-12,-9,-8,-7,-5,-4,-3,3,4,5,7,8,9,12,16]),21,108)))
    v=10**R.uniform(-1.3,0)
    sp=R.uniform(.03,.09)
    for i_,m in enumerate(sorted(ms)):
      tt=t+(i_*sp if roll else R.uniform(0,.03) if len(ms)>1 else 0);z=note(R,P,m,gap*hold*R.uniform(.7,1.2),v*R.uniform(.6,1.2),base+R.normal(0,.05))
      if z is None:continue
      i=int(tt*SR);z=z[:len(y)-i];y[i:i+len(z)]+=z;ev.append((tt,m))
    t+=gap*R.uniform(.85,1.2)*(R.choice([1,1,1,2]))+(len(ms)-1)*sp*roll
  if R.random()<.55: # key thumps, loud next to quiet notes (digital piano or soft playing)
    A=10**R.uniform(-2.2,-.3)*np.abs(y).max();fc=np.exp(R.uniform(np.log(60),np.log(500)));wb=R.uniform(.05,1)
    for t,_ in ev:
      for tt,g in((t-R.uniform(0,.02),1),(t+gap*R.uniform(.5,1.2),.4)):
        n=int(R.uniform(.015,.08)*SR);i=int(max(0,tt)*SR)
        if i+n>=LEN:continue
        e=np.exp(-5*np.arange(n)/n);y[i:i+n]+=A*g*R.uniform(.3,1)*e*(np.sin(2*np.pi*fc*R.uniform(.8,1.2)*np.arange(n)/SR)+wb*.4*R.normal(size=n))
  if R.random()<.35:b,aa=butter(int(R.integers(1,3)),np.exp(R.uniform(np.log(600),np.log(3000)))/8000);y=lfilter(b,aa,y).astype(np.float32)
  return y[:LEN],ev
NEG=None
def negs(f='neg_train.npy'):
  global NEG;NEG=np.load(f,allow_pickle=True);return NEG
def back(R):
  y=np.zeros(LEN,np.float32);i=0 if R.random()<.7 else int(R.uniform(0,2)*SR)
  while i<LEN:
    a=resamp(NEG[R.integers(len(NEG))].astype(np.float32),R.uniform(.8,1.25),LEN*2);a=a[:LEN-i];y[i:i+len(a)]+=a*10**(R.uniform(-15,0)/20);i+=len(a)+int(R.choice([0,0,.5])*SR)
  return y
def silent(R): # nobody plays: household sound, speech, bumps, or only the room
  y=back(R) if R.random()<.7 else np.zeros(LEN,np.float32)
  for _ in range(R.poisson(3) if R.random()<.4 else 0):
    n=int(R.uniform(.01,.08)*SR);i=R.integers(0,LEN-n);y[i:i+n]+=R.uniform(.1,1)*np.exp(-5*np.arange(n)/n)*(np.sin(2*np.pi*np.exp(R.uniform(4,6.5))*np.arange(n)/SR)+R.uniform(0,1)*R.normal(size=n))
  if R.random()<.3: # steady hum or whine with its overtones
    f0=np.exp(R.uniform(np.log(45),np.log(1500)));q=np.arange(LEN)/SR;y+=10**R.uniform(-2.5,-.3)*sum(R.uniform(0,1)/h*np.sin(2*np.pi*f0*h*q+R.uniform(0,6)) for h in range(1,7)).astype(np.float32)
  if not np.abs(y).max():y=R.normal(size=LEN)*1e-3
  return y,[]
def phone(R,y,hard=1.):
  y=y/(np.abs(y).max()+1e-6)
  if NEG is not None and R.random()<.4:b=back(R);y=y+b*np.sqrt((y**2).mean()/((b**2).mean()+1e-9))*10**(-R.uniform(0,35)/20)
  if R.random()<.8:
    rt=R.uniform(.15,1.);n=int(rt*SR);h=R.normal(size=n)*np.exp(-6.9*np.arange(n)/n)*np.minimum(1,np.arange(n)/200);h*=10**(R.uniform(-22,-2)/20)/np.sqrt((h**2).sum()+1e-9);h[0]=1
    for _ in range(R.integers(0,5)):h[R.integers(16,500)]+=R.uniform(-.5,.5)
    y=fftconvolve(y,h)[:LEN]
  f=np.fft.rfftfreq(LEN,1/SR);g=np.zeros(len(f));lf=np.log2(np.maximum(f,20))
  if R.random()<.8:g-=10*np.log10(1+(R.uniform(40,350)/np.maximum(f,1))**(2*R.integers(1,3)))
  if R.random()<.5:g-=10*np.log10(1+(f/R.uniform(2500,8000))**(2*R.integers(1,3)))
  for _ in range(R.integers(0,6)):g+=R.uniform(-9,9)*np.exp(-((lf-R.uniform(6,13))/R.uniform(.15,1))**2)
  if R.random()<.5:g-=R.uniform(8,32)*np.exp(-np.abs((lf-np.log2(R.uniform(180,900)))/R.uniform(.35,1.1))**4) # phones and small speakers can lose a whole band
  Y=np.fft.rfft(y)*10**(g/20);y=np.fft.irfft(Y,LEN)
  p=np.sqrt((y**2).mean())+1e-7;w=np.fft.rfft(R.normal(size=LEN))/np.maximum(f,30)**R.uniform(0,1.1)
  if R.random()<.3:
    for h in range(1,8):w[int(R.choice([50,60])*h*LEN/SR)]+=np.abs(w).max()*R.uniform(0,3)
  w=np.fft.irfft(w,LEN)
  if R.random()<.3:w*=1+3*np.abs(np.interp(np.arange(LEN),np.linspace(0,LEN,20),R.normal(size=20)))
  y=y+w/np.sqrt((w**2).mean())*p*10**(-R.uniform(8,55)/20)
  for _ in range(R.poisson(1.) if R.random()<.4 else 0):
    n=R.integers(80,1600);i=R.integers(0,LEN-n);y[i:i+n]+=lfilter([1],[1,-R.uniform(0,.97)],R.normal(size=n)*np.exp(-5*np.arange(n)/n))*p*R.uniform(.1,1.5)
  y=y/np.abs(y).max()
  if R.random()<.1:y=np.clip(y*R.uniform(1,3),-1,1)
  return (y*10**(R.uniform(-62,0)/20)).astype(np.float32)
def lab(ev):
  te=(PRE+(np.arange(T)+1)*HOP)/SR;y=np.zeros((T,88),np.float32);w=np.ones((T,88),np.float32)
  for t,m in ev:
    if not 21<=m<=108:continue
    d=te-t;w[(d>.0)&(d<.17),m-21]=0
  for t,m in ev:
    if not 21<=m<=108:continue
    d=te-t;q=(d>=.045)&(d<.109);y[q,m-21]=1;w[q,m-21]=1
  return y,w
def worker(q,seed,B):
  R=np.random.default_rng(seed);negs();C=corpus('train');P=pianos();Ps=[v for k,v in P.items() if 'MusyngKite' not in k];Ps+=[P['Salamander']]*2
  while 1:
    X=[];Y=[];W=[]
    for _ in range(B):
      u=R.random();a,e=silent(R) if u<.2 else real(R,C) if u<.55 else synth(R,Ps);X.append(phone(R,a));y,w=lab(e);Y.append(y);W.append(w)
    q.put((np.stack(X),np.stack(Y),np.stack(W)))
if __name__=='__main__':
  import time
  P=pianos();print({k:len(v) for k,v in P.items()});C=corpus('train');print(len(C));R=np.random.default_rng(0);t=time.time()
  for i in range(20):a,e=synth(R,[P['Salamander']]);phone(R,a);a,e=real(R,C);phone(R,a)
  print((time.time()-t)/40,'s/chunk',len(e))
