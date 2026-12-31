# how a file is played: loudness of every note, seconds at every beat of the app's time, pedal
import numpy as np,json
def save(id,W,end,Q,tm,vel,ped):
  t=np.arange(0,end+Q//8,Q//8);w=np.array([W(int(x)) for x in t],float)
  T=np.array([a for a,_ in tm]+[1<<40]);U=np.array([u for _,u in tm]);c=np.concatenate([[0],np.cumsum((np.minimum(T[1:],1<<40)-T[:-1])/Q*U/1e6)])
  sec=lambda x:np.interp(x,T,c)
  # W is steps of whole ticks; keep it rising for the inverse
  k=np.concatenate([[True],np.diff(w)>0]);inv=lambda x:np.interp(x,w[k],t[k])
  b=np.arange(0,int(w[-1])+121,120);s=sec(inv(b))
  P=[];on=None
  for a,v in sorted(ped,key=lambda x:x[0]):
    if v>=40 and on is None:on=a
    elif v<40 and on is not None:P.append([W(on),W(a)]);on=None
  json.dump(dict(id=id,v=vel,s=[round(float(x),4) for x in s],p=[[a,b] for a,b in P if b>a+8],src='pm'),open(f'ex/{id}.json','w'))
