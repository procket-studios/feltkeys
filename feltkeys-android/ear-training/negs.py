# household sounds (ESC-50) and speech as one 16 kHz pool; fold 5 and the word "stop" are kept back for testing
import zipfile,io,numpy as np,soundfile as sf
from scipy.signal import resample_poly
def n(a):return (a/(np.abs(a).max()+1e-6)).astype(np.float16)
T=[];H=[];z=zipfile.ZipFile('neg/esc.zip')
for f in z.namelist():
  if f.endswith('.wav'):
    b=f.split('/')[-1];a,s=sf.read(io.BytesIO(z.read(f)))
    if np.abs(a).max()<.002:continue
    a=n(resample_poly(a,160,441));(H if b[0]=='5' else T).append(a)
z=zipfile.ZipFile('neg/sc.zip');R=np.random.default_rng(0);F=[f for f in z.namelist() if f.endswith('.wav') and '__MACOSX' not in f and '/._' not in f];W=[]
for f in F:
  a,_=sf.read(io.BytesIO(z.read(f)));W.append((('/stop/' in f),n(a)))
for held,o in((0,T),(1,H)):
  w=[a for h,a in W if h==held];R.shuffle(w) if False else None;ix=R.permutation(len(w))
  for i in range(0,len(ix)-6,6):o.append(np.concatenate([w[j] for j in ix[i:i+6]]))
print(len(T),len(H));np.save('neg_train.npy',np.array(T,dtype=object),allow_pickle=True);np.save('neg_test.npy',np.array(H,dtype=object),allow_pickle=True)
