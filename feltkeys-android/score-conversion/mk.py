# pieces without a recording: loudness, speed and pedal from the marks printed in the score, shaped by ordinary playing habits
import json,re,sys,os,numpy as np,signal
from lxml import etree
from multiprocessing import Pool
import conv2
from conv2 import rd,load,times,M,X,up
LV={'pppp':18,'ppp':24,'pp':34,'p':46,'mp':56,'mf':66,'f':82,'ff':97,'fff':110,'ffff':118}
ROM='Chopin Schumann Schubert Brahms Liszt Debussy Rachmaninoff Ravel Scriabin Satie Tchaikovsky Balakirev Glinka Rimsky'.split()
def marks(f,bars):
  mei=load(rd(f)).getMEI();P0=etree.XMLParser(collect_ids=False,huge_tree=True);c=etree.fromstring(mei.encode(),P0)
  for e in list(c.iter()):
    if e.tag==M+'arpeg' or isinstance(e.tag,str) and e.get('grace'):e.getparent().remove(e)
  t=load(etree.tostring(c).decode());C=times(t,c)
  B=[(x['qstamp']*120,x['measureOn']) for x in t.renderToTimemap({'includeMeasures':True}) if 'measureOn' in x];at=dict((m,a) for a,m in B)
  E=list(c.iter(M+'ending'));cut=set()
  for a,b in zip(E,E[1:]):
    if (a.get('n') or '').startswith('1') and (b.get('n') or '').startswith('2'):cut|={m.get(X) for m in a.iter(M+'measure')}
  edge=[a for a,_ in B]+[max([b for _,b in C.values()]+[0])];gone=[(edge[i],edge[i+1]) for i,(a,m) in enumerate(B) if m in cut];seq=[m for _,m in B]
  def mv(x):
    for a,b in gone:
      if a-.5<=x<b-.5:return None
    return x-sum(b-a for a,b in gone if b-.5<=x)
  sg=c.find('.//'+M+'meterSig');un=int(sg.get('unit')) if sg is not None and sg.get('unit') else 4
  ch={}
  for e in c.iter(M+'chord'):
    k=[C[n.get(X)] for n in e.iter(M+'note') if n.get(X) in C]
    if k:ch[e.get(X)]=k[0]
  unit={};cur=un
  for e in c.iter():
    if e.tag==M+'meterSig' and e.get('unit'):cur=int(e.get('unit'))
    elif e.tag==M+'measure':unit[e.get(X)]=cur
  def when(e,a,b,end=0):
    k=(e.get(a) or '')[1:];q=C.get(k) or ch.get(k)
    if q:return mv(q[end])
    m=up(e,'measure');s=e.get(b)
    if m is None or not s or m.get(X) not in at:return None
    i=seq.index(m.get(X));g=re.match(r'(?:(\d+)m\+)?([\d.]+)',s)
    if not g:return None
    i=min(len(seq)-1,i+int(g[1] or 0));return mv(at[seq[i]]+max(0,float(g[2])-1)*480/unit.get(seq[i],4))
  D=[];H=[];P=[]
  for e in c.iter(M+'dynam',M+'hairpin',M+'pedal',M+'dir'):
    a=when(e,'startid','tstamp')
    if a is None:continue
    if e.tag==M+'hairpin':
      b=when(e,'endid','tstamp2',1)
      if b and b>a+20:H.append((a,b,1 if e.get('form')=='cres' else -1))
    elif e.tag==M+'pedal':
      if e.get('dir') in('down','bounce','up'):P.append((a,e.get('dir')))
    else:
      x=''.join(e.itertext()).strip().lower().replace(' ','')
      if x in LV:D.append((a,LV[x],0))
      elif re.fullmatch(r's?f+z+p?|sf|rfz?|sfp|fp',x):D.append((a,0,1))
      elif x.startswith('cresc'):H.append((a,None,1))
      elif re.match('dim|decresc|calando',x):H.append((a,None,-1))
  return D,H,P
def make(id,f,c,n_marks=None):
  r=json.load(open(f'c2out/{id}.json'));n=np.array(r['n']).reshape(-1,3);t=np.cumsum(n[:,0]);p=n[:,2]%128;h=n[:,2]>127;bars=np.array(r['bars']);end=bars[-1];who=c.split(',')[0].split(' ')[0]
  try:D,H,P=marks(f,bars) if f else ([],[],[])
  except Exception as e:D,H,P=[],[],[];print('marks',id,repr(e)[:90])
  D.sort();H.sort(key=lambda x:x[0]);rom=who in ROM
  # loudness curve
  lv=[(a,v) for a,v,k in D if not k];L=lambda x:([v for a,v in lv if a<=x+2] or [lv[0][1] if lv else 62])[-1]
  T=np.arange(0,end+60,60);y=np.array([L(x) for x in T],float)
  for a,b,s in H:
    nx=[q for q,_ in lv if q>a+30]
    if b is None:b=min([nx[0] if nx else a+960,a+1920])
    w=(T>=a)&(T<=b);tg=[v for q,v in lv if b-60<=q<=b+240];g=tg[0]-L(a) if tg and (tg[0]-L(a))*s>0 else 14*s
    y[w]+=g*(T[w]-a)/(b-a)
    if not tg:k=(T>b)&(T<(nx[0] if nx and nx[0]>b else b+960));y[k]+=g*np.clip(1-(T[k]-b)/960,0,1)
  # four-bar phrases swell a little towards their third bar; more where the score says nothing
  bi=np.clip(np.searchsorted(bars,T,'right')-1,0,len(bars)-2);fr=(T-bars[bi])/np.maximum(1,np.diff(bars)[bi]);ph=((bi%4)+fr)/4;arc=np.sin(np.pi*np.clip(ph/.62,0,1)*.5)*(ph<.62)+np.cos(np.pi*.5*np.clip((ph-.62)/.38,0,1))*(ph>=.62)
  y+=(arc-.5)*(9 if len(lv)<3 else 5)
  base=np.interp(t,T,y);top=np.zeros(len(t),bool);
  for i in range(len(t)):
    j=i
    while j and t[i]-t[j-1]<=3:j-=1
    k=i
    while k+1<len(t) and t[k+1]-t[i]<=3:k+=1
    g=[q for q in range(j,k+1) if h[q]==h[i]];top[i]=p[i]==(max if not h[i] else min)(p[q] for q in g)
  v=base+np.where(h,np.where(top,-4,-11),np.where(top,8,-6));b0=np.clip(np.searchsorted(bars,t,'right')-1,0,len(bars)-1);v+=np.where(t-bars[b0]<3,4,0)
  for a,_,k in D:
    if k:v[abs(t-a)<4]+=16
  v+=np.interp(p,[40,60,90],[-1,0,3]);v=np.clip(v,14,120).round().astype(int)
  # speed: beats breathe with the phrase, the last two bars slow down
  b=np.arange(0,end+120,120);x=np.interp(b,T,arc);k=.09 if rom else .03 if who in('Joplin','Bach','Scarlatti') else .05;q=1+k*(x-.6);last=bars[max(0,len(bars)-3)];e=np.clip((b-last)/max(1,end-last),0,1);q*=1-(.38 if rom else .22)*e**1.5
  bp=json.load(open('ex/bpm.json')).get(id,90);s=np.concatenate([[0],np.cumsum(60/bp/q[:-1])])
  ped=[];src='rules'
  if len(P)>=4:
    P.sort();on=None;src='print'
    for a,d in P:
      if on is not None and d in('up','bounce','down') and a>on+15:ped.append([round(on),round(a-(6 if d!='up' else 0))]);on=None
      if d!='up':on=a
  elif rom:
    # shortcut: suggested pedal, one change a bar, or at half a bar when the harmony moves; upgrade if real pedal marks turn up
    for a,z in zip(bars,bars[1:]):
      m=(a+z)/2;c1={int(q)%12 for q in p[(t>=a-2)&(t<m-2)]};c2={int(q)%12 for q in p[(t>=m-2)&(t<z-2)]}
      if not c1 and not c2:continue
      if len(c1&c2)>=.5*min(len(c1),len(c2)) and len(c1|c2)<=5 or not c2:ped.append([int(a),int(z)-10])
      else:ped+=[[int(a),int(m)-10],[int(m),int(z)-10]]
  json.dump(dict(id=id,v=v.tolist(),s=[round(float(z),4) for z in s],p=ped,src=src),open(f'ex/{id}.json','w'));return id,len(lv),len(H),len(ped),src
def go(a):
  signal.alarm(100)
  try:return make(*a)
  except BaseException as e:signal.alarm(0);return(a[0],'ERR',repr(e)[:200])
  finally:signal.alarm(0)
if __name__=='__main__':
  s=open('/home/user/feltkeys/songs.js').read();S=[x for x in json.loads(s[s.index('SONGS=')+6:s.rindex(';')]) if x.get('g')];F=json.load(open('files.json'));json.dump({x['id']:x['bpm'] for x in S},open('ex/bpm.json','w'))
  L=[(x['id'],F.get(x['id']),x['c']) for x in S if not os.path.exists(f"ex/{x['id']}.json")]
  if len(sys.argv)>1:L=[(x['id'],F.get(x['id']),x['c']) for x in S if x['id'] in sys.argv[1:]]
  with Pool(4,maxtasksperchild=10) as q,open('ex/mk.txt','w') as o:
    for x in q.imap_unordered(go,L):o.write(json.dumps(x)+'\n');o.flush()
