import json
from conv2 import one
from multiprocessing import Pool
J=[('arab1','Arabesque_L._66_No._1_in_E_Major'),('noct91','Chopin_-_Nocturne_Op._9_No._1'),('hung5','Hungarian_Dance_No_5_in_G_Minor'),('canon','Canon_in_D'),('swan','Swan_Lake'),('bumble','Flight_of_the_Bumblebee'),('air','J._S._Bach_-_Air_on_the_G_String_Piano_arrangement'),('sugar','Dance_of_the_sugar_plum_fairy'),('flowers','Waltz_of_the_Flowers'),('toccata','Bach_Toccata_and_Fugue_in_D_Minor_Piano_solo'),('ave','Ave_Maria_D839_-_Schubert_-_Solo_Piano_Arrg.'),('beet5','Beethoven_Symphony_No._5_1st_movement_Piano_solo'),('lacrimosa','Lacrimosa_-_Requiem')]
def go(j):
  r=one((j[0],f'mt/scores/{j[1]}.mxl'))
  if not isinstance(r,dict):return j[0],'ERR',str(r)[:200]
  json.dump(r,open(f'c2out/{j[0]}.json','w'));n=r['n'];return j[0],'bars',r['k'],'notes',len(n)//3,'bpm',r['bpm'],'graces',r['graces'],'orn',r['orn'],'lost',r['lost'],'L',sum(x>127 for x in n[2::3]),'gap',max(n[::3]),'cut',r['cut'],'bad',len(r['chk']) if r['chk'] else 0
if __name__=='__main__':
  with Pool(4) as p:
    for x in p.imap(go,J):print(*x)
