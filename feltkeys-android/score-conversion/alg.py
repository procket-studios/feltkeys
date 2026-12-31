# line a performance up with the score: ex/<id>.json {v,s,p,src}. The app leaves repeats out, so the performance may jump ahead at a cost
import numpy as np,json,sys,os
from mtch import perf,score,D
from multiprocessing import Pool
def one(a):
  id,cand=a;best=None
  for h,f in cand:
    if h<.12:continue
    r=align(id,f)
    if not best or r[0]>best[0]:best=(*r,f)
  if not best:return id,0,0,''
  if best[0]>.75:json.dump(best[1],open(f'ex/{id}.json','w'))
  return id,round(best[0],3),best[2],best[3]
def align(id,f):
  r,t,at,p,opt=score(id);N,P=perf(f"{D}/{f}");req=[i for i in np.argsort(at,kind='stable') if i not in opt]
  M=[];MT=[]
  for i in req:
    if M and at[i]-MT[-1]<=3:M[-1].add(int(p[i]))
    else:M.append({int(p[i])});MT.append(at[i])
  G=[0]
  for k in range(1,len(N)):
    if N[k,0]-N[G[-1],0]>.03:G.append(k)
  gt=N[G,0];I=len(M);J=len(G);X=np.zeros((J,109),np.float32)
  # a moment's notes may be spread a little: look 0.12 s ahead
  for q in range(21,109):
    on=N[N[:,1]==q,0]
    if len(on):k=np.searchsorted(on,gt-.005);ok=(k<len(on))&(on[np.minimum(k,len(on)-1)]-gt<.12);X[:,q]=ok
  C=np.zeros(J,np.float32);BP=np.zeros((I,J),np.int32);idx=np.arange(J)
  for i in range(I):
    L=1-X[:,list(M[i])].mean(1)*1.0
    if i==0:C=L.copy();BP[0]=-1;continue
    b=C+.7;bp=idx.copy() # same place: the moment was left out
    for d in range(1,9):
      c=np.full(J,1e9,np.float32);c[d:]=C[:-d]+.06*(d-1)
      w=c<b if d>1 else c<=b;b=np.where(w,c,b);bp=np.where(w,idx-d,bp)
    m=np.minimum.accumulate(C);am=np.where(C<=m,idx,0);am=np.maximum.accumulate(am);c=np.full(J,1e9,np.float32);c[1:]=m[:-1]+4;w=c<b;b=np.where(w,c,b);bp[w]=am[idx[w]-1]
    C=b+L;BP[i]=bp
  j=int(C.argmin());path=np.zeros(I,int)
  for i in range(I-1,-1,-1):path[i]=j;j=BP[i,j]
  T=gt[path];used=0;vel=np.zeros(len(p));NT=N[:,0]
  # every note: the nearest strike of the same key
  tm=np.interp(t,MT,T)
  for i in range(len(p)):
    k0,k1=np.searchsorted(NT,(tm[i]-.25,tm[i]+.3));c=[k for k in range(k0,k1) if N[k,1]==p[i]]
    if c:vel[i]=N[min(c,key=lambda k:abs(NT[k]-tm[i])),3];used+=1
  got=vel>0
  if got.sum()<20:return 0,None,0
  h=np.array(r['n'][2::3])>127
  for z in(False,True):
    a=np.where(got&(h==z))[0];b=np.where(~got&(h==z))[0]
    if len(b):vel[b]=np.interp(t[b],t[a],vel[a]) if len(a) else np.interp(t[b],t[got],vel[got])
  # seconds per tick between moments; jumps and odd spots take the speed around them
  MT=np.array(MT,float);dt=np.diff(T);dk=np.diff(MT);rate=dt/dk;jump=np.diff(path)>8;ok=(~jump)&(dt>0);med=np.array([np.median(rate[max(0,i-12):i+13][ok[max(0,i-12):i+13]]) if ok[max(0,i-12):i+13].any() else np.nan for i in range(len(rate))]);med=np.where(np.isnan(med),np.nanmedian(med),med)
  bad=~ok|(rate>med*5)|(rate<med*.2);rate=np.where(bad,med,rate);sec=np.concatenate([[0],np.cumsum(rate*dk)])
  end=r['bars'][-1];b=np.arange(0,end+120,120)
  s=np.where(b<=MT[-1],np.interp(b,MT,sec),sec[-1]+(b-MT[-1])*rate[-4:].mean())
  if MT[0]>0:s=np.where(b<MT[0],-(MT[0]-b)*med[0],s)
  s-=s[0];ped=[];on=None
  for x,v in P:
    if v>=50 and on is None:on=x
    elif v<50 and on is not None:
      i=np.searchsorted(T,on,'right')-1;k=np.searchsorted(T,x,'right')-1
      if i>=0 and k<I-1 and k-i<400 and not bad[i:k+1].any():
        F=lambda y,q:MT[q]+min(1,(y-T[q])/max(.02,T[q+1]-T[q]))*dk[q]
        a,b_=round(F(on,i)),round(F(x,k))
        if b_>a+8 and (not ped or a>=ped[-1][1]):ped.append([int(a),int(b_)])
      on=None
  return used/len(p),dict(id=id,v=[int(x) for x in vel],s=[round(float(x),4) for x in s],p=ped,src='maestro'),int(jump.sum())
if __name__=='__main__':
  M=json.load(open('ex/find.json'));L=[(k,v) for k,v in M.items() if v and v[0][0]>=.12 and (len(sys.argv)<2 or k in sys.argv[1:])]
  with Pool(4) as q,open('ex/al.txt','w') as o:
    for x in q.imap_unordered(one,L):o.write(json.dumps(x)+'\n');o.flush()
