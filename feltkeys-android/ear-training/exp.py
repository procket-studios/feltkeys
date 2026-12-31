import pickle,numpy as np,base64
P=pickle.load(open('p.pkl','rb'));K=['a','ab','ap']+[f'{k}{i}{b}' for i in(1,2) for k,b in(('t',''),('t','b'),('d',''),('p',''),('p','b'),('q',''))]+['o','ob']
a=np.concatenate([np.asarray(P[k]).ravel() for k in K]).astype('<f4');assert a.size==sum(np.size(v) for v in P.values())
open('ear-w.js','w').write('const EARW="'+base64.b64encode(a.tobytes()).decode()+'"\n')
