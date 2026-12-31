# put the rebuilt notes into the app, keeping titles, levels and speeds
import json,re,collections,sys
D='/home/user/feltkeys/';s=open(D+'songs.js').read();i=s.index('SONGS=')+6;j=s.rindex(';');S=json.loads(s[i:j])
N={r['id']:r for r in [json.load(open(f)) for f in __import__('glob').glob('c2out/*.json')]};packs=collections.defaultdict(dict);gone=[]
dz=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
# how it is played, from ex/: v = loudness of each note, q = speed at each beat, p = pedal [ticks up, ticks down, ...]
import math
ch=lambda c:chr(c+35+(c>=57))
def play(id,r,x):
  e=json.load(open(f'ex/{id}.json'));s=e['s'];end=r['bars'][-1];assert len(e['v'])*3==len(r['n']),id
  nb=-(-end//120);s=s[:nb+1]
  while len(s)<nb+1:s.append(s[-1]+max(.05,s[-1]-s[-2]))
  d=[max(.02,b-a) for a,b in zip(s,s[1:])];mean=sum(d)/len(d)
  l=[max(-3,min(1.3,math.log2(mean/y))) for y in d];l=[(l[max(0,i-1)]+2*l[i]+l[min(len(l)-1,i+1)])/4 for i in range(len(l))]
  # speed 100% = the time the performance takes
  x['bpm']=max(20,round(60/mean if e['src']!='print' and e['src']!='rules' else x['bpm']))
  p=[];o=0
  for a,b in e['p']:
    a=max(a,o);b=min(b,end)
    if b-a>8:p+=[a-o,b-a];o=b
  return dict(v=''.join(ch(min(84,round(y/1.5))) for y in e['v']),q=''.join(ch(44+round(14*y)) for y in l),**({'p':p} if p else {}))
for x in S:
  if not x.get('g'):continue
  r=N.get(x['id'])
  if not r:gone.append(x['id']);continue
  e=play(x['id'],r,x);packs[x['g']][x['id']]=dict(bars=r['bars'],n=r['n'],**e,**({'r':r['g']} if r['g'] else {}),**({'o':r['o']} if r['o'] else {}));x['k']=len(r['bars'])-1
assert not gone,gone
open(D+'songs.js','w').write('// Public-domain compositions. g = file in pieces/ that holds the notes. k = bar count. n = [ticks since last note, length, midi + 128 if left hand]; 120 ticks a beat.\n// In pieces/: r = [note index, ticks to the move it belongs to], for grace notes, rolls and ornaments; o = ornament notes that are optional; v, q, p = loudness, speed, pedal (see score-conversion/pack2.py).\nconst SONGS=[\n'+',\n'.join(map(dz,S))+'];\n')
for k,v in packs.items():open(D+f'pieces/{k}.js','w').write('PIECES('+dz(v)+');\n')
print(len(S),'pieces')
