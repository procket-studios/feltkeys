# first bars of the piano-midi pieces as sheet music, for the covers: one voice a hand, lead-ins left out
import mido,json,sys,re
from fractions import Fraction as Fr
from multiprocessing import Pool
from music21 import stream,note,chord,meter,clef,layout,key
import eng
KS={'C':0,'G':1,'D':2,'A':3,'E':4,'B':5,'F#':6,'C#':7,'F':-1,'Bb':-2,'Eb':-3,'Ab':-4,'Db':-5,'Gb':-6,'Cb':-7}
def mk(a):
  id,f,*mul=a;mul=mul[0] if mul else 1
  try:
    m=mido.MidiFile(f,clip=True);z=mul/m.ticks_per_beat;ks=0;ts=[];H={0:{},1:{}}
    for t in m.tracks:
      x=0;h=1 if re.search('left|l hand',t.name,re.I) else 0;dead=re.search('pedal',t.name,re.I)
      for e in t:
        x+=e.time;q=x*z
        if e.type=='key_signature' and x==0:
          k=e.key;mi=k.endswith('m');ks=KS[{'C#':'Db','D#':'Eb','G#':'Ab','A#':'Bb'}.get(k[:-1],k[:-1])]-3 if mi else KS[k]
          if mi and k[:-1] in('C#','G#','F#','D#','A#'):ks={'F#':3,'C#':4,'G#':5,'D#':6,'A#':7}[k[:-1]]
        if e.type=='time_signature' and q<24:ts.append((q,e.numerator,e.denominator))
        if e.type=='note_on' and e.velocity and q<26 and not dead:H[h].setdefault(round(q*12)/12,set()).add(e.note)
    ts=ts or[(0,4,4)];sig=ts[0] if ts[0][1]*4/ts[0][2]>=1.5 or len(ts)<2 else ts[1];bar=sig[1]*4/sig[2]
    pick=ts[1][0] if sig is not ts[0] else 0
    fl=['C','D-','D','E-','E','F','G-','G','A-','A','B-','B'];sh=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];nm=fl if ks<0 else sh
    S=[];t0=pick-bar if pick else 0;n=max(2,min(6,round(16/bar)));L=n*bar
    for h in(0,1):
      p=stream.Part();on=sorted(q for q in H[h] if q-t0<L)
      on=[q for q,r in zip(on,on[1:]+[1e9]) if r-q>.11];ps=[x for q in on for x in H[h][q]]
      p.insert(0,(clef.TrebleClef() if sum(ps)/max(1,len(ps))>=(60 if h else 57) else clef.BassClef()));p.insert(0,key.KeySignature(ks));p.insert(0,meter.TimeSignature(f'{sig[1]}/{sig[2]}'))
      for q,r in zip(on,on[1:]+[t0+L]):
        s=Fr(q-t0).limit_denominator(12);d=min(Fr(r-t0).limit_denominator(12)-s,Fr(bar)-s%Fr(bar));names=[f'{nm[x%12]}{x//12-1}' for x in sorted(H[h][q])]
        e=note.Note(names[0]) if len(names)==1 else chord.Chord(names);e.quarterLength=d;p.insert(s,e)
      if on:p=p.makeRests(refStreamOrTimeRange=[0,L],fillGaps=True) or p
      S.append(p.makeNotation())
    sc=stream.Score(S);sc.insert(0,layout.StaffGroup(S,symbol='brace',barTogether=True));g=f'eng/{id}.musicxml';sc.write('musicxml',g);return eng.one((id,g))
  except Exception as e:return id,repr(e)[:160]
if __name__=='__main__':
  J=json.load(open('new.json'))+[x for x in json.load(open('ex.json'))[1:]]
  with Pool(4) as p:R=p.map(mk,J,chunksize=2)
  import mtx;R+=[eng.one((i,f'mt/scores/{f}.mxl')) for i,f in mtx.J]
  print(len(R),[r for r in R if not isinstance(r[1],int)])
