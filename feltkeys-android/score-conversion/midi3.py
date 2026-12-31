# pieces from piano-midi.de (Bernd Krueger, CC BY-SA): laid out like the printed score, a track or more for each hand
# midi3.py list.json: [[id,file],...] -> c2out/id.json
import mido,sys,json,re,statistics as st
from multiprocessing import Pool
Q=480;OUT='c2out'
def conv(id,f,mul=1):
  m=mido.MidiFile(f,clip=True);z=Q*mul/m.ticks_per_beat
  for t in m.tracks: # everything in 480ths of a beat
    a=l=0
    for e in t:a+=e.time;e.time,l=round(a*z)-l,round(a*z)
  tm=[(0,500000)];ts=[]
  for t in m.tracks:
    a=0
    for e in t:
      a+=e.time
      if e.type=='set_tempo':tm.append((a,e.tempo/mul))
      if e.type=='time_signature':ts.append((a,round(e.numerator*4/e.denominator*Q)))
  tm.sort(key=lambda x:x[0]);ts.sort(key=lambda x:x[0]);H={0:[],1:[]};VEL={};PED=[]
  named=any(re.search('left|right|[rl] hand',t.name,re.I) for t in m.tracks)
  for t in m.tracks:
    a=0;on={};o=[]
    for e in t:
      a+=e.time
      if e.type=='control_change' and e.control==64:PED.append((a,e.value))
      if e.type=='note_on' and e.velocity:VEL[a,e.note]=max(e.velocity,VEL.get((a,e.note),0))
      if e.type not in('note_on','note_off'):continue
      if e.type=='note_on' and e.velocity:on.setdefault(e.note,[]).append(a)
      elif on.get(e.note):s=on[e.note].pop(0);o.append((s,e.note,max(1,a-s)))
    if not o or re.search('pedal',t.name,re.I) or len(o)<5:continue
    assert named,id
    h=1 if re.search('left|l hand',t.name,re.I) else 0 if re.search('right|triller|theme|middle|r hand',t.name,re.I) else None
    assert h is not None,(id,t.name);H[h]+=o
  end=max(s+d for L in H.values() for s,_,d in L)
  # bars; a zero start means the first signature may be a pickup, exactly as written
  b=[0];i=0;le=ts[0][1] if ts else 4*Q
  while b[-1]<end:
    while i<len(ts) and ts[i][0]<=b[-1]:le=ts[i][1];i+=1
    x=b[-1]+le
    if i<len(ts) and ts[i][0]<x:x=ts[i][0]
    b.append(x)
  T=[t for t,_ in tm]
  import bisect
  tempo=lambda t:tm[max(0,bisect.bisect_right(T,t)-1)][1]
  def secs(x,y):
    s=0;p=x
    while p<y:
      k=bisect.bisect_right(T,p);q=min(y,T[k]) if k<len(T) else y;s+=(q-p)/Q*tempo(p)/1e6;p=q
    return s
  # one speed a piece: long slower parts are stretched to two or three times as long instead
  bp=[60*(y-x)/Q/secs(x,y) for x,y in zip(b,b[1:])];sm=[st.median(bp[max(0,i-6):i+7]) for i in range(len(bp))]
  base=sorted(sm)[int(len(sm)*.8)];fa=[max(1,min(3,round(base/x*.92))) for x in sm]
  k=0
  while k<len(fa):
    j=k
    while j<len(fa) and fa[j]==fa[k]:j+=1
    if j-k<8 and k:fa[k:j]=[fa[k-1]]*(j-k)
    elif j-k<8 and j<len(fa):fa[k:j]=[fa[j]]*(j-k)
    k=j
  acc=[0]
  for x,y,f_ in zip(b,b[1:],fa):acc.append(acc[-1]+(y-x)*f_*120/Q)
  def W(t):
    k=min(len(fa)-1,bisect.bisect_right(b,t)-1);return round(acc[k]+(t-b[k])*fa[k]*120/Q)
  ms=lambda x,y:(y-x)/Q*tempo(x)/1000
  N=[]
  for h,L in H.items():
    L=sorted(set((s,p) for s,p,_ in L)),{(s,p):d for s,p,d in L};D=L[1];L=L[0];opt=set();i=0
    while i<len(L)-6:
      j=i;ok=lambda k:0<L[k+1][0]-L[k][0]<=(100 if ms(L[k][0],L[k+1][0])<110 else 70)
      while j+2<len(L) and L[j+2][1]==L[j][1] and 0<abs(L[j+1][1]-L[j][1])<3 and ok(j) and ok(j+1):j+=1
      if j-i>=4:opt|=set(range(i+1,j+2));i=j+1
      else:i+=1
    on=sorted({x[0] for k,x in enumerate(L) if k not in opt});mv={};c=[]
    for k,t in enumerate(on):
      c.append(t)
      if k+1==len(on) or not(ms(t,on[k+1])<55 or on[k+1]-t<=30 and ms(t,on[k+1])<100):
        if 1<len(c)<=7:mv.update((x,c[-1]) for x in c[:-1])
        c=[]
    N+=[(W(s),p+128*h,max(1,W(s+D[s,p])-W(s)),W(mv.get(s,s))-W(s),k in opt,VEL[s,p]) for k,(s,p) in enumerate(L)]
  N.sort();n=[];l=0
  for s,p,d,*_ in N:n+=[s-l,d,p];l=s
  bars=[W(x) for x in b[:-1]]+[round(acc[-1])];tot=secs(0,b[-1])
  r=dict(id=id,bars=bars,n=n,g=[y for i,x in enumerate(N) if x[3] for y in(i,x[3])],o=[i for i,x in enumerate(N) if x[4]],k=len(bars)-1,graces=0,orn=0,lost=0,bpm=round(bars[-1]/120/tot*60))
  assert min(n[::3])>=0 and all(21<=x[1]%128<=108 for x in N) and bars==sorted(set(bars)),id
  import expr;expr.save(id,W,b[-1],Q,tm,[x[5] for x in N],PED)
  f_=[];[f_.append(x) for x in fa if not f_ or f_[-1]!=x]
  return r,f"{id:16} bars {r['k']:4} notes {len(N):5} bpm {r['bpm']:4} parts {f_} lead-ins {len(r['g'])//2:4} optional {len(r['o']):4} longest gap {max(n[::3]):5} biggest lead {max(r['g'][1::2],default=0)}"
def go(a):
  try:r,t=conv(*a);json.dump(r,open(f'{OUT}/{a[0]}.json','w'));return t
  except Exception as e:return f'ERR {a[0]} {e!r}'
if __name__=='__main__':
  with Pool(4) as p:print(*p.map(go,json.load(open(sys.argv[1]))),sep='\n')
