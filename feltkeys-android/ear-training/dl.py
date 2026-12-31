import urllib.request,struct,zlib,io,zipfile,csv,random,subprocess,os,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
U='https://storage.googleapis.com/magentadata/datasets/maestro/v3.0.0/maestro-v3.0.0.zip';L=108445099632
def rng(a,b):
  for i in range(4):
    try:return urllib.request.urlopen(urllib.request.Request(U,headers={'Range':f'bytes={a}-{b}'}),timeout=60).read()
    except Exception as e:err=e
  raise err
class R(io.RawIOBase):
  p=0
  def seekable(s):return True
  def readable(s):return True
  def tell(s):return s.p
  def seek(s,o,w=0):s.p=o if w==0 else (s.p+o if w==1 else L+o);return s.p
  def readinto(s,b):
    n=min(len(b),L-s.p)
    if n<=0:return 0
    d=rng(s.p,s.p+n-1);b[:n]=d;s.p+=n;return n
z=zipfile.ZipFile(io.BufferedReader(R(),1<<22));info={i.filename.split('/',1)[1]:i for i in z.infolist() if i.filename.endswith('.wav')}
mz=zipfile.ZipFile('maestro-v3.0.0-midi.zip')
cn=[n for n in z.namelist() if n.endswith('.csv')][0];rows=list(csv.DictReader(io.TextIOWrapper(z.open(cn),'utf8')))
random.seed(4);sel=[]
for sp,k in(('train',8),('test',2)):
  by={}
  for r in rows:
    if r['split']==sp and float(r['duration'])>100:by.setdefault(r['year'],[]).append(r)
  for y,v in by.items():sel+=random.sample(v,min(k,len(v)))
os.makedirs('mae',exist_ok=True);MIN=170
def one(jr):
  j,r=jr;i=info[r['audio_filename']];o=f"mae/{r['split']}_{r['year']}_{j}"
  if os.path.exists(o+'.npy'):return 1
  h=rng(i.header_offset,i.header_offset+29);n,m=struct.unpack('<HH',h[26:30]);s=i.header_offset+30+n+m
  want=min(i.compress_size,34_000_000);d=rng(s,s+want-1)
  if i.compress_type==8:d=zlib.decompressobj(-15).decompress(d,48000*4*MIN)
  ch,sr=struct.unpack('<HI',d[22:28]);k=d.index(b'data')+8;d=d[k:];d=d[:len(d)//4*4][:sr*4*MIN]
  a=subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar',str(sr),'-ac',str(ch),'-i','-','-ac','1','-ar','16000','-f','f32le','-'],input=d,capture_output=True).stdout
  a=np.frombuffer(a,np.float32);np.save(o+'.npy',a.astype(np.float16));open(o+'.mid','wb').write(mz.read([q for q in mz.namelist() if q.endswith(r['midi_filename'])][0]));return len(a)/16000
with ThreadPoolExecutor(6) as p:
  t=0
  for x in p.map(one,list(enumerate(sel))):t+=x;print(round(t/60,1),'min',flush=True)
print('MAEDONE',len(sel))
