import verovio,base64,mido,io,re,glob,os,json,sys,signal
from multiprocessing import Pool
def mk():
  t=verovio.toolkit(False);t.setResourcePath(os.path.abspath(os.path.dirname(verovio.__file__)+'/data'));return t
def meta(d,k):
  m=re.search(rf'^!!!{k}[^:]*:\s*(.+)$',d,re.M);return re.sub(r'<[^>]+>','',m[1]).replace('\\n',' ').strip() if m else ''
def notes(m):
  T=m.ticks_per_beat;tr=[];bpm=0;sig=[]
  for t in m.tracks:
    a=0;o={};n=[]
    for e in t:
      a+=e.time
      if e.type=='set_tempo' and not bpm:bpm=round(6e7/e.tempo)
      if e.type=='time_signature':sig.append((a*120/T,480*e.numerator/e.denominator))
      if e.type in('note_on','note_off'):
        if getattr(e,'channel',0)==9:continue
        k=(e.channel,e.note)
        if k in o:
          s=o.pop(k)
          if a>s:n.append((round(s*120/T),round((a-s)*120/T),e.note))
        if e.type=='note_on' and e.velocity:o[k]=a
    if n:tr.append(n)
  return tr,bpm or 100,sig
def pack(id,t,c,tr,bpm,bars):
  if len(tr)>1:
    av=[sum(n[2] for n in x)/len(x) for x in tr];top=av.index(max(av))
    a=[(s,p,d,int(i!=top)) for i,x in enumerate(tr) for s,d,p in x]
  else:a=[(s,p,d,int(p<60)) for s,d,p in tr[0]]
  z={}
  for s,p,d,h in a:
    if 21<=p<=108 and ((s,p) not in z or z[s,p][0]<d):z[s,p]=(max(8,d),h)
  a=sorted((s,p,*v) for (s,p),v in z.items());end=max(s+d for s,p,d,h in a)
  b=[0]+sorted({round(x) for x in bars if 0<x<end-10});b.append(max(end,b[-1]+60))
  f=[];l=0
  for s,p,d,h in a:f+=[s-l,d,p+128*h];l=s
  nps=len(a)/(end/120/bpm*60)
  return dict(id=id,t=t,c=c,bpm=bpm,bars=b,n=f,nps=round(nps,2),k=len(a))
def one(j):
  kind,f=j;signal.alarm(50)
  try:
    if kind=='asap':
      p=f.split('/')[1:-1];m=mido.MidiFile(f);tr,bpm,sig=notes(m);end=max(s+d for x in tr for s,d,_ in x)
      bars=[];sig=sorted(dict(sig).items()) or [(0,480)]
      for i,(s,L) in enumerate(sig):
        e=sig[i+1][0] if i+1<len(sig) else end;x=s
        while x<e-5:bars.append(x);x+=L
      return pack('a_'+re.sub(r'\W+','_','_'.join(p)).lower(),'/'.join(p[1:]),p[0],tr,bpm,bars)
    d=open(f,errors='replace').read();
    global TK
    TK=globals().get('TK') or mk();tk=TK
    if not tk.loadData(d):return('ERR',f,'load')
    m=mido.MidiFile(file=io.BytesIO(base64.b64decode(tk.renderToMIDI())),clip=True);tr,bpm,_=notes(m)
    mm=re.search(r'\*MM(\d+)',d);bpm=int(mm[1]) if mm else bpm
    bars=[x['qstamp']*120 for x in tk.renderToTimemap({'includeMeasures':True}) if 'measureOn' in x]
    o=pack(kind+'_'+os.path.basename(f)[:-4].replace('-','_'),'','',tr,bpm,bars)
    o['meta']={k:meta(d,k) for k in('OTL','OPS','ONM','OMV','OMD','SCT','COM')};o['mm']=bool(mm);o['ntr']=len(tr);return o
  except BaseException as e:return('ERR',f,repr(e)[:90])
if __name__=='__main__':
  J=[('maz',f) for f in glob.glob('k/chopin-mazurkas/kern/*.krn')]+[('pre',f) for f in glob.glob('cp/kern/*.krn') if '28-04' not in f]
  for a,r in(('joplin','joplin'),('mozart','mozart-piano-sonatas'),('scar','scarlatti-keyboard-sonatas'),('beet','beethoven-piano-sonatas'),('haydn','haydn-keyboard-sonatas'),('hummel','hummel-preludes')):J+=[(a,f) for f in glob.glob(f'k/{r}/**/*.krn',recursive=True)]
  A=glob.glob('asap/**/midi_score.mid',recursive=True)
  J+=[('asap',f) for f in A if not re.search(r'asap/(Beethoven|Haydn|Prokofiev)|Mozart/Piano_S|repeat|La_camp|Ballades/1/|bwv_846/.*|Prelude/bwv_846',f) or f=='asap/Bach/Fugue/bwv_846/midi_score.mid' or f.endswith('1st_no_repeat/midi_score.mid')]
  with Pool(4,maxtasksperchild=40) as p:R=p.map(one,sorted(J),chunksize=2)
  bad=[r for r in R if isinstance(r,tuple)];ok=[r for r in R if isinstance(r,dict)]
  json.dump(ok,open('big.json','w'));print(len(J),len(ok),'bad',bad[:12],file=sys.stderr)
