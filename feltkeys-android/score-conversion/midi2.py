# Hungarian Rhapsody No. 2 from Bernd Krueger's MIDI file (piano-midi.de, CC BY-SA), which is laid out like the printed score: beats on the grid, one track a hand
# usage: midi2.py in.mid out.json
import mido,sys,json
Q=480;T=mido.MidiFile(sys.argv[1],clip=True).tracks
# shortcut: a piece has one speed in the app, so the slow Lassan is stretched instead; upgrade if pieces ever get a tempo map
SEC=[(0,2),(292.5,1)]
def W(t):
  o=0
  for (a,f),(b,_) in zip(SEC,SEC[1:]+[(9e9,0)]):o+=max(0,min(t,b*Q)-a*Q)*f
  return round(o*120/Q)
H={0:[],1:[]};VEL={};PED=[]
for h in(0,1):
  a=0;on={}
  for e in T[h+1]:
    a+=e.time
    if e.type=='control_change' and e.control==64:PED.append((a,e.value))
    if e.type=='note_on' and e.velocity:VEL[a,e.note]=e.velocity
    if e.type not in('note_on','note_off'):continue
    if e.type=='note_on' and e.velocity:on.setdefault(e.note,[]).append(a)
    elif on.get(e.note):s=on[e.note].pop(0);H[h].append((s,e.note,a-s))
  assert not any(on.values());H[h].sort()
N=[]
for h,L in H.items():
  opt=set();i=0
  while i<len(L)-6: # trills: the first note counts, the rest are optional
    j=i
    while j+2<len(L) and L[j+2][1]==L[j][1] and 0<abs(L[j+1][1]-L[j][1])<3 and all(0<L[k+1][0]-L[k][0]<=100 for k in(j,j+1)):j+=1
    if j-i>=4:opt|=set(range(i+1,j+2));i=j+1
    else:i+=1
  on=sorted({x[0] for k,x in enumerate(L) if k not in opt});mv={};c=[]
  for k,t in enumerate(on): # graces and rolls belong to the move they lead into; longer runs are real passages
    c.append(t)
    if k+1==len(on) or on[k+1]-t>30:
      if 1<len(c)<=7:mv.update((x,c[-1]) for x in c[:-1])
      c=[]
  N+=[(W(s),p+128*h,max(1,W(s+d)-W(s)),W(mv.get(s,s))-W(s),k in opt,VEL[s,p]) for k,(s,p,d) in enumerate(L)]
N.sort();end=max(x[0]+x[2] for x in N)
b=[0];num=2.
for at,le in((52,3),(55,2),(133,1.5),(134.5,2),(1e9,0)):
  while b[-1]<at and W(b[-1]*Q)<end:b.append(b[-1]+num)
  num=le
# where the MIDI file goes by staff, but the printed score (Liszt, 18-page edition, "r.h."/"l.h.") says the other hand plays: (bar, from, to, pitches, hand)
B=[W(x*Q) for x in b]
FIX=[(6,180,241,(49,53),0),(7,180,241,(49,52),0),(8,180,241,(49,51),0),(72,180,241,(49,53),0),(73,180,241,(49,52),0),(74,180,241,(49,51),0),(9,0,1,(48,51,54),0),
 (91,150,241,range(128),0),(92,120,309,range(128),1),*((k,0,480,(80,),1) for k in range(93,98)),(98,0,1,(80,),1)]
for bar,x,y,ps,h in FIX:
  K=[i for i,q in enumerate(N) if B[bar-1]+x<=q[0]<B[bar-1]+y and q[1]%128 in ps];assert K,bar
  for i in K:N[i]=(N[i][0],N[i][1]%128+128*h,*N[i][2:])
# the two-hand tremolo: once per bar and hand counts, the rest is free
for k in range(93,98):
  for m in(80+128,81):
    i=next(i for i,q in enumerate(N) if q[0]>=B[k-1] and q[1]==m);assert N[i][0]<B[k];N[i]=(*N[i][:4],False,N[i][5])
# wrong notes in the file, by the same score: (bar, tick, midi there, midi in print; None: not in print)
for bar,x,p,to in((156,60,180,177),(194,210,82,None),(265,0,182,179),(347,0,83,89),(355,0,95,101),(356,180,90,87)):
  K=[i for i,q in enumerate(N) if abs(q[0]-B[bar-1]-x)<3 and q[1]==p];assert len(K)==1,(bar,K)
  if to is None:del N[K[0]]
  else:q=N[K[0]];N[K[0]]=(q[0],to,*q[2:])
N.sort()
n=[];l=0
for s,p,d,*_ in N:n+=[s-l,d,p];l=s
r=dict(id='hr2',bars=[W(x*Q) for x in b],n=n,g=[y for i,x in enumerate(N) if x[3] for y in(i,x[3])],o=[i for i,x in enumerate(N) if x[4]],k=len(b)-1,graces=0,orn=0,lost=0)
assert {52,55,133,134.5,262.5,292.5}<=set(b) and len(n)//3==sum(map(len,H.values()))-1 and min(n[::3])>=0 and max(r['g'][1::2])<=90
json.dump(r,open(sys.argv[2],'w'));print(r['k'],'bars',len(N),'notes',len(r['g'])//2,'lead-ins',len(r['o']),'optional trill notes, longest gap',max(n[::3]))
import expr
tm=[(0,500000)]
for t in T:
  a=0
  for e in t:
    a+=e.time
    if e.type=='set_tempo':tm.append((a,e.tempo))
    if e.type=='control_change' and e.control==64 and not any(x is t for x in T[1:3]):PED.append((a,e.value))
tm.sort(key=lambda x:x[0]);expr.save('hr2',W,round(b[-1]*Q),Q,tm,[x[5] for x in N],PED)
