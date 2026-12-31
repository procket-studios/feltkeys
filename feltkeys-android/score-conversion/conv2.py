# Every piece from its engraved score: each section once (second ending, not the first), grace notes, rolled chords and ornaments kept.
# n = [ticks since last note, length, midi + 128 if left hand]; g = [index, ticks] pairs: that note belongs to the move `ticks` later (negative: earlier)
import verovio,mido,io,base64,re,glob,os,json,sys,signal,zipfile,bisect,collections
from multiprocessing import Pool
from lxml import etree
from big import notes,meta
verovio.enableLog(verovio.LOG_OFF)
X='{http://www.w3.org/XML/1998/namespace}id';M='{http://www.music-encoding.org/ns/mei}'
def rd(f):
  if f.endswith('.mxl'):
    z=zipfile.ZipFile(f);return z.read([x for x in z.namelist() if x.endswith(('.xml','.musicxml')) and 'META' not in x][0]).decode()
  return open(f,errors='replace').read()
TK=None
def load(d):
  global TK
  if TK is None:TK=verovio.toolkit(False);TK.setResourcePath(os.path.dirname(verovio.__file__)+'/data')
  TK.setOptions({'expandNever':True});assert TK.loadData(d),'load';return TK
def fr(q):return q[0]/q[1]*120
TD={}
def times(t,d):
  t.renderToMIDI();o={};TD.clear()
  for e in d.iter(M+'note'):
    x=t.getTimesForElement(e.get(X))
    if x and x.get('qfracOn') and x['qfracOn'][0]:o[e.get(X)]=(fr(x['qfracOn'][0]),fr(x['qfracOff'][0]));y=(x.get('qfracTiedDuration') or [[0,1]])[0];TD[e.get(X)]=max(0,fr(y))
  return o
LONG={'ball1','a_balakirev_islamey','a_chopin_barcarolle','a_chopin_sonata_3_3rd','a_liszt_sonata','a_ravel_miroirs_4_alborada_del_gracioso'}
def pieces(mei,step=4):
  # verovio's fractions overflow in long pieces with odd tuplets: time a few bars at a time and add up. Returns note times and bar starts
  P0=etree.XMLParser(collect_ids=False,huge_tree=True);ids=[m.get(X) for m in etree.fromstring(mei.encode(),P0).iter(M+'measure')];T={};D={};B=[];base=0.
  for i in range(0,len(ids),step):
    keep=set(ids[i:i+step+1]);x=etree.fromstring(mei.encode(),P0)
    for m in list(x.iter(M+'measure')):
      if m.get(X) not in keep:m.getparent().remove(m)
    t=load(etree.tostring(x).decode());o=times(t,x);b=[(q['qstamp']*120,q['measureOn']) for q in t.renderToTimemap({'includeMeasures':True}) if 'measureOn' in q]
    own=set(ids[i:i+step]);mine={n.get(X) for m in x.iter(M+'measure') if m.get(X) in own for n in m.iter(M+'note')}
    for k in mine&o.keys():T[k]=(o[k][0]+base,o[k][1]+base);D[k]=TD[k]
    B+=[(a+base,m) for a,m in b if m in own]
    nx=[a for a,m in b if m not in own];base+=nx[0] if nx else 0
  TD.clear();TD.update(D);return T,B
def up(e,tag):
  while e is not None and e.tag!=M+tag:e=e.getparent()
  return e
def one(j):
  id,f=j;signal.alarm(900)
  try:
    src=rd(f);t=load(src);mei=t.getMEI();d=etree.fromstring(mei.encode(),etree.XMLParser(collect_ids=False,huge_tree=True))
    mid=mido.MidiFile(file=io.BytesIO(base64.b64decode(t.renderToMIDI())),clip=True);_,bpm,_=notes(mid);T0=times(t,d);T1=TD.copy()
    staffs=sorted({int(s.get('n')) for s in d.iter(M+'staff')})
    # the principal note of each grace note: the next ordinary note in its layer
    G={};info={}
    for ly in d.iter(M+'layer'):
      L=list(ly.iter(M+'note'));isg=lambda e:any(a.get('grace') for a in [e,*e.iterancestors()] if a.tag in(M+'note',M+'chord',M+'graceGrp'));st=int(up(ly,'staff').get('n'));pr=None
      for e in reversed(L):
        info[e.get(X)]=st
        if isg(e):G[e.get(X)]=pr
        else:pr=e.get(X)
    # invisible notes are for a computer to play and double what is printed
    hid={e.get(X) for e in d.iter(M+'note') if e.get('visible')=='false' or e.getparent().get('visible')=='false'}
    if id in LONG:
      T0,_=pieces(mei);T1=TD.copy();t=load(mei);t.renderToMIDI()
      for e in d.iter(M+'note'):info.setdefault(e.get(X),0)
    c=etree.fromstring(mei.encode(),etree.XMLParser(collect_ids=False,huge_tree=True))
    for e in list(c.iter()):
      if e.tag in(M+'arpeg',M+'trill',M+'mordent',M+'turn') or isinstance(e.tag,str) and e.get('grace'):e.getparent().remove(e)
    t=load(etree.tostring(c).decode());C=times(t,c)
    B=[(x['qstamp']*120,x['measureOn']) for x in t.renderToTimemap({'includeMeasures':True}) if 'measureOn' in x];end=0
    if id in LONG:C,B=pieces(etree.tostring(c).decode());t=load(mei);t.renderToMIDI()
    end=max(b for a,b in C.values())
    # leave out a first ending that is followed by a second
    E=list(c.iter(M+'ending'));cut=set()
    for a,b in zip(E,E[1:]):
      if (a.get('n') or '').startswith('1') and (b.get('n') or '').startswith('2'):cut|={m.get(X) for m in a.iter(M+'measure')}
    edge=[a for a,_ in B]+[end];gone=[(edge[i],edge[i+1]) for i,(a,m) in enumerate(B) if m in cut]
    def mv(x):
      for a,b in gone:
        if a-.5<=x<b-.5:return None
      return x-sum(b-a for a,b in gone if b-.5<=x)
    # written notes by pitch, and how much a tie adds
    P={};T=T1
    for k,(a,b) in T0.items():
      v=t.getMIDIValuesForElement(k) if k not in G else None
      P[k]=v['pitch'] if v else None
    if G:
      t=load(mei);t.renderToMIDI()
      for k in G:v=t.getMIDIValuesForElement(k);P[k]=v.get('pitch') if v else None
    main=sorted((a,b,P[k],info[k],k) for k,(a,b) in C.items() if P.get(k) is not None and k not in hid)
    av={s:[q[2] for q in main if q[3]==s] for s in staffs};av={s:sum(v)/len(v) for s,v in av.items() if v}
    # the two busiest staffs are the hands; a third or fourth goes with the nearer one
    if len(av)>1:
      lo_,hi_=sorted(sorted(av,key=lambda s:-len([1 for q in main if q[3]==s]))[:2],key=av.get);hand={s:int(abs(av[s]-av[lo_])<abs(av[s]-av[hi_])) for s in av}
    else:hand=None
    out={};hidk=orn=lost=0;seen=set()
    # read every printed note itself; a note tied to the one before is not struck again
    tied={(e.get('endid') or '')[1:] for e in d.iter(M+'tie')}|{e.get(X) for e in d.iter(M+'note') if e.get('tie') and e.get('tie')[0] in'mt'}
    byst=collections.defaultdict(list)
    for q in main:byst[q[3]].append(q)
    has=set(G.values());real=collections.defaultdict(list);opt=set()
    for k,(a0_,b0_) in T0.items():
      p=P.get(k);st=info[k]
      if k in tied or not p or not 21<=p<=108:continue
      w=G[k] if k in G else k
      if k in hid:
        # an invisible note inside a printed one close by is the ornament written out; elsewhere it stands for a note of its own
        cand=[q for q in byst[st] if q[0]-1<=a0_<q[1]-1 and abs(q[2]-p)<=4]
        if cand:
          q=min(cand,key=lambda q:(-q[0],abs(q[2]-p)))
          if q[4] not in has:real[q[4]].append((a0_,b0_,p))
          continue
        hidk+=1
      if k in G and w is None:lost+=1
      step=C[w][0] if w in C else a0_;a=mv(step)
      if a is None:continue
      off=a0_-step
      if abs(off)>600:off=0
      z=max(0,round(a+off));a=round(a);H=hand.get(st,1) if hand else int(p<60);du=max(8,round(b0_-a0_+T[k])-1)
      key=(z,p) if k in G else ('m',a,p)
      if key not in out or out[key][1]<du:out[key]=(z,du,p,H,a)
    done=set()
    for k,x in real.items():
      a=mv(C[k][0]) if k in C else None
      if a is None or ('m',round(a),P[k]) not in out:continue
      sh=round(a-C[k][0]);x=[q for q in x if not(abs(q[0]-C[k][0])<1 and q[2]==P[k])]
      if not x or all(q[2]==P[k] for q in x):continue
      done.add(k);orn+=1;a=round(a);z0,du,p,H,_=out['m',a,P[k]];f=min([q[0] for q in x if q[2]==P[k]] or [q[0] for q in x])+sh
      if f>z0+7:out['m',a,p]=(z0,round(f-z0)-1,p,H,a)
      for q in x:z=round(q[0]+sh);out['o',z,q[2]]=(z,max(8,round(q[1]-q[0])-1),q[2],H,a);opt.add((z,q[2]))
    # trills, mordents and turns are only signs in the score: write them out. They are optional extras (list o)
    # shortcut: neighbours follow the key signature and the sign's own accidental, not accidentals earlier in the bar; look those up if one sounds wrong
    key={};ks={};cur='0'
    for e in d.iter():
      if not isinstance(e.tag,str):continue
      if e.tag==M+'keySig':
        sd=up(e,'staffDef');v=e.get('sig','0');n_=int(sd.get('n')) if sd is not None and sd.get('n') else 0
        if n_:ks[n_]=v
        else:ks={};cur=v
      elif e.tag in(M+'scoreDef',M+'staffDef') and (e.get('key.sig') or e.get('keysig')):
        v=e.get('key.sig') or e.get('keysig')
        if e.tag==M+'staffDef':ks[int(e.get('n'))]=v
        else:ks={};cur=v
      elif e.tag==M+'note':key[e.get(X)]=(ks.get(info.get(e.get(X)),cur),e.get('pname'),int(e.get('oct') or 4))
    PC=dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11);LT='cdefgab'
    def nb(k,dr,acc):
      sig,pn,oc=key[k];i=LT.index(pn)+dr;oc+=i//7;l=LT[i%7];c_=int(re.match(r'\d+',sig)[0]) if re.match(r'\d+',sig) else 0
      al={'s':1,'f':-1,'n':0,'x':2,'ss':2,'ff':-2}.get(acc);
      if al is None:al=(1 if l in 'fcgdaeb'[:c_] else 0) if sig.endswith('s') else (-1 if l in 'beadgcf'[:c_] else 0)
      q=PC[l]+al+12*(oc+1);w=abs(q-P[k]);return q if 1<=w<=3 else P[k]+(2 if dr>0 else -2)
    q0=max(8,round(bpm*2/10))
    for e in d.iter(M+'trill',M+'mordent',M+'turn'):
      k=(e.get('startid') or '')[1:];el=d.xpath('//*[@xml:id=$i]',i=k) if k else []
      if el and el[0].tag==M+'chord':
        ch=[x.get(X) for x in el[0].iter(M+'note') if P.get(x.get(X))];k=max(ch,key=lambda x:P[x]) if ch else ''
      if k not in C or k not in P or not P[k] or k in G or k in done:lost+=k not in done;continue
      s0,e0=C[k];p=P[k];kind=e.tag[len(M):];hi=nb(k,1,e.get('accidupper'));lo=nb(k,-1,e.get('accidlower') or ('n' if id=='noct92' and kind=='turn' else None));D=e0-s0
      a=mv(s0)
      if a is None:continue
      if kind=='trill':w=max(8,min(q0,D/4));m=max(2,int(D/w)//2)*2;seq=[p,hi]*(m//2);at=0
      elif kind=='mordent':w=max(8,min(q0,D/4));seq=[p,hi if e.get('form')=='upper' or e.get('form') is None and False else lo,p];at=0
      else:
        inv=e.get('form')=='lower';seq=[lo,p,hi,p] if inv else [hi,p,lo,p];late=e.get('delayed')=='true' or D>=100;w=max(8,min(q0,D/(6 if late else 4)));at=D/2 if late else 0
      H=hand.get(info[k],1) if hand else int(p<60);a0=round(a);mk_=('m',a0,p)
      if mk_ not in out:continue
      orn+=1;z0,du,_,_,_=out[mk_]
      if at==0 and seq[0]==p or at>0:out[mk_]=(z0,max(8,round(at or w)-1),p,H,a0)
      else:out[mk_]=(z0+round(w),max(8,round(D-w)),p,H,a0)
      for i,x in enumerate(seq):
        z=round(a0+at+i*w)
        if (at==0 and seq[0]==p and i==0) or (at==0 and seq[0]!=p and i==1):continue
        last=i==len(seq)-1;ln=round(D-at-i*w) if last and kind!='trill' else round(w)-1
        out[('o',z,x)]=(z,max(8,ln),x,H,a0);opt.add((z,x))
    # the same key twice at the same moment is one key
    fin={}
    for z,du,p,H,a in out.values():
      if (z,p) not in fin or (fin[z,p][2]!=z and a==z) or fin[z,p][0]<du and not(fin[z,p][2]==z and a!=z):fin[z,p]=(du,H,a)
    N=sorted((z,p,*v) for (z,p),v in fin.items());end=max(z+du for z,p,du,H,a in N)
    if id=='gnos':B=[(x,'') for x in range(0,int(end),480)] # written without bar lines
    b=sorted({round(mv(x)) for x,_ in B if mv(x) is not None});b=[0]+[x for x in b if 0<x<end-10];b.append(max(end,b[-1]+60))
    n=[];g=[];o_=[];l=0
    for i,(z,p,du,H,a) in enumerate(N):
      n+=[z-l,du,p+128*H];l=z
      if a!=z:g+=[i,a-z]
      if (z,p) in opt and ('m',a,p) not in {('m',z,p)}&out.keys():o_.append(i)
    # the clean written notes, for checking against another parser
    chk=sorted({(round(C[k][0]),P[k]) for k in C if P.get(k) is not None and k not in hid and k not in tied})
    return dict(id=id,bars=b,n=n,g=g,o=o_,k=len(N),bpm=bpm,graces=len(G),orn=orn,lost=lost,hid=len(hid),hidk=hidk,cut=len(gone),st=len(staffs),chk=chk,tied=len(tied))
  except BaseException as e:
    import traceback;return('ERR',id,f,repr(e)[:120],traceback.format_exc()[-300:])
def jobs():
  s=open('/home/user/feltkeys/songs.js').read();s=s[s.index('SONGS=')+6:s.rindex(';')];S=json.loads(s);F={}
  K={'maz':'k/chopin-mazurkas/kern/*.krn','pre':'cp/kern/*.krn','joplin':'k/joplin/**/*.krn','mozart':'k/mozart-piano-sonatas/**/*.krn','scar':'k/scarlatti-keyboard-sonatas/**/*.krn','beet':'k/beethoven-piano-sonatas/**/*.krn','haydn':'k/haydn-keyboard-sonatas/**/*.krn','hummel':'k/hummel-preludes/**/*.krn'}
  for k,g in K.items():
    for f in glob.glob(g,recursive=True):F[k+'_'+os.path.basename(f)[:-4].replace('-','_')]=f
  for f in glob.glob('asap/**/xml_score.musicxml',recursive=True):F['a_'+re.sub(r'\W+','_','_'.join(f.split('/')[1:-1])).lower()]=f
  L=eval(re.search(r'^L=(\[.*?\])\nout',open('conv.py').read(),re.M|re.S)[1])
  for x in L:F[x[0]]='mt/scores/'+x[3]+'.mxl'
  # scholarly editions where there is one
  F.update(turca='k/mozart-piano-sonatas/kern/sonata11-3.krn',ball1='asap/Chopin/Ballades/1/xml_score.musicxml',camp='asap/Liszt/Gran_Etudes_de_Paganini/2_La_campanella/xml_score.musicxml',preludec='asap/Bach/Prelude/bwv_846/xml_score.musicxml',prel4='cp/kern/prelude28-04.krn',k545='k/mozart-piano-sonatas/kern/sonata15-1.krn',moon1='k/beethoven-piano-sonatas/kern/sonata14-1.krn',path2='k/beethoven-piano-sonatas/kern/sonata08-2.krn')
  return S,F
if __name__=='__main__':
  S,F=jobs();only=sys.argv[1:];J=[(s['id'],F.get(s['id'])) for s in S if s['g']!='' and s.get('g') and (not only or s['id'] in only)] if 0 else [(s['id'],F.get(s['id'])) for s in S if s.get('g') and (not only or s['id'] in only)]
  no=[i for i,f in J if not f];J=[j for j in J if j[1]]
  with Pool(4,maxtasksperchild=12) as p:R=list(p.imap_unordered(one,J,chunksize=1))
  bad=[r for r in R if isinstance(r,tuple)];ok=[r for r in R if isinstance(r,dict)]
  json.dump(ok,open('big2.json' if not only else 'few.json','w'));print(len(S),len(J),len(ok),'nofile',no,'bad',len(bad),*bad[:6],sep='\n')
