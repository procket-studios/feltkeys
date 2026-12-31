# id | file | composer | title | level (1 beginner .. 4 advanced)
import json
T='''
fantimp Chopin/chpn_op66|Chopin|Fantaisie-Impromptu Op. 66|4
chval18 Chopin/chp_op18|Chopin|Grande valse brillante Op. 18|4
noct271 Chopin/chpn_op27_1|Chopin|Nocturne Op. 27 No. 1|4
noct272 Chopin/chpn_op27_2|Chopin|Nocturne Op. 27 No. 2|4
et253 Chopin/chpn_op25_e3|Chopin|Étude Op. 25 No. 3|4
hr9 Liszt/liz_rhap09|Liszt|Hungarian Rhapsody No. 9, Carnival in Pest|4
hr10 Liszt/liz_rhap10|Liszt|Hungarian Rhapsody No. 10|4
hr12 Liszt/liz_rhap12|Liszt|Hungarian Rhapsody No. 12|4
hr15 Liszt/liz_rhap15|Liszt|Hungarian Rhapsody No. 15, Rákóczi March|4
donjuan Liszt/liz_donjuan|Liszt|Réminiscences de Don Juan|4
pag1 Liszt/liz_et1|Liszt|Paganini Étude No. 1|4
pag2 Liszt/liz_et2|Liszt|Paganini Étude No. 2|4
pag4 Liszt/liz_et4|Liszt|Paganini Étude No. 4|4
pag5 Liszt/liz_et5|Liszt|Paganini Étude No. 5, La Chasse|4
wildjagd Liszt/liz_et_trans8|Liszt|Transcendental Étude No. 8, Wilde Jagd|4
rac32 Rachmaninoff/rac_op3_2|Rachmaninoff|Prelude in C-sharp minor, Op. 3 No. 2|4
rac232 Rachmaninoff/rac_op23_2|Rachmaninoff|Prelude Op. 23 No. 2|4
rac233 Rachmaninoff/rac_op23_3|Rachmaninoff|Prelude Op. 23 No. 3|4
rac235 Rachmaninoff/rac_op23_5|Rachmaninoff|Prelude in G minor, Op. 23 No. 5|4
rac237 Rachmaninoff/rac_op23_7|Rachmaninoff|Prelude Op. 23 No. 7|4
rac321 Rachmaninoff/rac_op32_1|Rachmaninoff|Prelude Op. 32 No. 1|4
rac3213 Rachmaninoff/rac_op32_13|Rachmaninoff|Prelude Op. 32 No. 13|4
rac335 Rachmaninoff/rac_op33_5|Rachmaninoff|Étude-Tableau Op. 33 No. 5|4
rac336 Rachmaninoff/rac_op33_6|Rachmaninoff|Étude-Tableau Op. 33 No. 6|4
rac338 Rachmaninoff/rac_op33_8|Rachmaninoff|Étude-Tableau Op. 33 No. 8|4
sbprel Debussy/deb_prel|Debussy|Suite bergamasque: Prélude|3
sbmen Debussy/deb_menu|Debussy|Suite bergamasque: Menuet|4
sbpass Debussy/deb_pass|Debussy|Suite bergamasque: Passepied|4
cc1 Debussy/debussy_cc_1|Debussy|Children’s Corner: Doctor Gradus ad Parnassum|4
cc2 Debussy/debussy_cc_2|Debussy|Children’s Corner: Jimbo’s Lullaby|3
cc3 Debussy/debussy_cc_3|Debussy|Children’s Corner: Serenade for the Doll|3
cc4 Debussy/debussy_cc_4|Debussy|Children’s Corner: The Snow Is Dancing|4
cc5 Debussy/debussy_cc_5|Debussy|Children’s Corner: The Little Shepherd|2
cc6 Debussy/debussy_cc_6|Debussy|Children’s Corner: Golliwogg’s Cakewalk|3
jeuxdeau Ravel/rav_eau|Ravel|Jeux d’eau|4
gibet Ravel/rav_gib|Ravel|Gaspard de la nuit: Le Gibet|4
scarbo Ravel/rav_scarbo|Ravel|Gaspard de la nuit: Scarbo|4
noctuelles Ravel/ravel_miroirs_1|Ravel|Miroirs: Noctuelles|4
kin1 Schumann/scn15_1|Schumann|Scenes from Childhood: Of Foreign Lands and Peoples|2
kin2 Schumann/scn15_2|Schumann|Scenes from Childhood: A Curious Story|2
kin3 Schumann/scn15_3|Schumann|Scenes from Childhood: Blind Man’s Buff|3
kin4 Schumann/scn15_4|Schumann|Scenes from Childhood: Pleading Child|2
kin5 Schumann/scn15_5|Schumann|Scenes from Childhood: Happy Enough|3
kin6 Schumann/scn15_6|Schumann|Scenes from Childhood: An Important Event|2
kin7 Schumann/scn15_7|Schumann|Träumerei (Scenes from Childhood)|3
kin8 Schumann/scn15_8|Schumann|Scenes from Childhood: At the Fireside|3
kin9 Schumann/scn15_9|Schumann|Scenes from Childhood: Knight of the Hobbyhorse|3
kin10 Schumann/scn15_10|Schumann|Scenes from Childhood: Almost Too Serious|3
kin11 Schumann/scn15_11|Schumann|Scenes from Childhood: Frightening|3
kin12 Schumann/scn15_12|Schumann|Scenes from Childhood: Child Falling Asleep|3
kin13 Schumann/scn15_13|Schumann|Scenes from Childhood: The Poet Speaks|2
abegg Schumann/schum_abegg|Schumann|Abegg Variations Op. 1|4
kre8 Schumann/scn16_8|Schumann|Kreisleriana No. 8|4
alb10 Schumann/scn68_10|Schumann|The Happy Farmer|2
alb12 Schumann/scn68_12|Schumann|Knecht Ruprecht|2
schu1422 Schubert/schubert_d935_2|Schubert|Impromptu Op. 142 No. 2|3
schu1424 Schubert/schubert_d935_4|Schubert|Impromptu Op. 142 No. 4|4
schumm2 Schubert/schumm-2|Schubert|Moment musical No. 2|3
schumm4 Schubert/schumm-4|Schubert|Moment musical No. 4|3
schumm5 Schubert/schumm-5|Schubert|Moment musical No. 5|3
schumm6 Schubert/schumm-6|Schubert|Moment musical No. 6|2
d7841 Schubert/schu_143_1|Schubert|Sonata D. 784, movement 1|4
d7842 Schubert/schu_143_2|Schubert|Sonata D. 784, movement 2|3
d7843 Schubert/schu_143_3|Schubert|Sonata D. 784, movement 3|4
d8501 Schubert/schubert_d850_1|Schubert|Sonata D. 850, movement 1|4
d8502 Schubert/schubert_d850_2|Schubert|Sonata D. 850, movement 2|4
d8503 Schubert/schubert_d850_3|Schubert|Sonata D. 850, movement 3|4
d8504 Schubert/schubert_d850_4|Schubert|Sonata D. 850, movement 4|4
d9601 Schubert/schub_d960_1|Schubert|Sonata D. 960, movement 1|4
d9602 Schubert/schub_d960_2|Schubert|Sonata D. 960, movement 2|3
d9603 Schubert/schub_d960_3|Schubert|Sonata D. 960, movement 3|4
d9604 Schubert/schub_d960_4|Schubert|Sonata D. 960, movement 4|4
bra1162 Brahms/br_im2|Brahms|Intermezzo Op. 116 No. 2|3
bra1165 Brahms/br_im5|Brahms|Intermezzo Op. 116 No. 5|3
bra1166 Brahms/br_im6|Brahms|Intermezzo Op. 116 No. 6|3
bra1171 Brahms/brahms_opus117_1|Brahms|Intermezzo Op. 117 No. 1|3
bra1172 Brahms/brahms_opus117_2|Brahms|Intermezzo Op. 117 No. 2|4
bra1194 Brahms/br_rhap|Brahms|Rhapsody Op. 119 No. 4|4
bra11 Brahms/brahms_opus1_1|Brahms|Sonata No. 1, movement 1|4
bra12 Brahms/brahms_opus1_2|Brahms|Sonata No. 1, movement 2|3
bra13 Brahms/brahms_opus1_3|Brahms|Sonata No. 1, movement 3|4
bra14 Brahms/brahms_opus1_4|Brahms|Sonata No. 1, movement 4|4
gri122 Grieg/grieg_walzer|Grieg|Waltz Op. 12 No. 2|2
gri123 Grieg/grieg_waechter|Grieg|Watchman’s Song|2
gri124 Grieg/grieg_elfentanz|Grieg|Elves’ Dance|2
gri381 Grieg/grieg_berceuse|Grieg|Berceuse Op. 38 No. 1|3
gri384 Grieg/grieg_halling|Grieg|Halling Op. 38 No. 4|2
gri431 Grieg/grieg_butterfly|Grieg|Butterfly|4
gri432 Grieg/grieg_wanderer|Grieg|Solitary Traveller|3
gri434 Grieg/grieg_voeglein|Grieg|Little Bird|3
gri436 Grieg/grieg_spring|Grieg|To Spring|3
gri472 Grieg/grieg_album|Grieg|Album Leaf Op. 47 No. 2|3
gri542 Grieg/grieg_march|Grieg|Norwegian March|3
gri543 Grieg/grieg_zwerge|Grieg|March of the Trolls|4
gri624 Grieg/grieg_brooklet|Grieg|Brooklet|4
gri656 Grieg/grieg_wedding|Grieg|Wedding Day at Troldhaugen|4
gri711 Grieg/grieg_once_upon_a_time|Grieg|Once Upon a Time|3
gri713 Grieg/grieg_kobold|Grieg|Puck|3
ty1 Tchaikovsky/ty_januar|Tchaikovsky|The Seasons: January, By the Fireside|3
ty2 Tchaikovsky/ty_februar|Tchaikovsky|The Seasons: February, Carnival|4
ty3 Tchaikovsky/ty_maerz|Tchaikovsky|The Seasons: March, Song of the Lark|2
ty4 Tchaikovsky/ty_april|Tchaikovsky|The Seasons: April, Snowdrop|3
ty5 Tchaikovsky/ty_mai|Tchaikovsky|The Seasons: May, Starlit Nights|3
ty6 Tchaikovsky/ty_juni|Tchaikovsky|The Seasons: June, Barcarolle|3
ty7 Tchaikovsky/ty_juli|Tchaikovsky|The Seasons: July, Song of the Reaper|3
ty8 Tchaikovsky/ty_august|Tchaikovsky|The Seasons: August, Harvest|4
ty9 Tchaikovsky/ty_september|Tchaikovsky|The Seasons: September, The Hunt|4
ty10 Tchaikovsky/ty_oktober|Tchaikovsky|The Seasons: October, Autumn Song|3
ty11 Tchaikovsky/ty_november|Tchaikovsky|The Seasons: November, Troika|4
ty12 Tchaikovsky/ty_dezember|Tchaikovsky|The Seasons: December, Christmas|3
men191 Mendelssohn/mendel_op19_1|Mendelssohn|Song Without Words Op. 19 No. 1, Sweet Remembrance|3
men192 Mendelssohn/mendel_op19_2|Mendelssohn|Song Without Words Op. 19 No. 2|3
men193 Mendelssohn/mendel_op19_3|Mendelssohn|Song Without Words Op. 19 No. 3, Hunting Song|4
men194 Mendelssohn/mendel_op19_4|Mendelssohn|Song Without Words Op. 19 No. 4|2
men195 Mendelssohn/mendel_op19_5|Mendelssohn|Song Without Words Op. 19 No. 5|4
men196 Mendelssohn/mendel_op19_6|Mendelssohn|Venetian Boat Song Op. 19 No. 6|2
men301 Mendelssohn/mendel_op30_1|Mendelssohn|Song Without Words Op. 30 No. 1|3
men302 Mendelssohn/mendel_op30_2|Mendelssohn|Song Without Words Op. 30 No. 2|4
men303 Mendelssohn/mendel_op30_3|Mendelssohn|Song Without Words Op. 30 No. 3, Consolation|2
men304 Mendelssohn/mendel_op30_4|Mendelssohn|Song Without Words Op. 30 No. 4|4
men305 Mendelssohn/mendel_op30_5|Mendelssohn|Song Without Words Op. 30 No. 5|3
men535 Mendelssohn/mendel_op53_5|Mendelssohn|Song Without Words Op. 53 No. 5, Folk Song|4
men623 Mendelssohn/mendel_op62_3|Mendelssohn|Song Without Words Op. 62 No. 3, Funeral March|3
men624 Mendelssohn/mendel_op62_4|Mendelssohn|Song Without Words Op. 62 No. 4, Morning Song|3
men625 Mendelssohn/mendel_op62_5|Mendelssohn|Venetian Boat Song Op. 62 No. 5|3
mus1 Mussorgsky/muss_1|Mussorgsky|Pictures at an Exhibition: Promenade and Gnomus|4
mus2 Mussorgsky/muss_2|Mussorgsky|Pictures at an Exhibition: The Old Castle|3
mus3 Mussorgsky/muss_3|Mussorgsky|Pictures at an Exhibition: Tuileries|4
mus4 Mussorgsky/muss_4|Mussorgsky|Pictures at an Exhibition: Bydło|3
mus5 Mussorgsky/muss_5|Mussorgsky|Pictures at an Exhibition: Ballet of the Unhatched Chicks|4
mus6 Mussorgsky/muss_6|Mussorgsky|Pictures at an Exhibition: Goldenberg and Schmuÿle|3
mus7 Mussorgsky/muss_7|Mussorgsky|Pictures at an Exhibition: Limoges and Catacombs|4
mus8 Mussorgsky/muss_8|Mussorgsky|Pictures at an Exhibition: Baba Yaga and The Great Gate of Kiev|4
esp1 Albeniz/alb_esp1|Albéniz|España: Prelude|3
esp2 Albeniz/alb_esp2|Albéniz|España: Tango|3
esp3 Albeniz/alb_esp3|Albéniz|España: Malagueña|3
esp4 Albeniz/alb_esp4|Albéniz|España: Serenata|3
esp5 Albeniz/alb_esp5|Albéniz|España: Capricho catalán|3
esp6 Albeniz/alb_esp6|Albéniz|España: Zortzico|3
ses1 Albeniz/alb_se1|Albéniz|Suite española: Granada|3
ses2 Albeniz/alb_se2|Albéniz|Suite española: Cataluña|3
ses3 Albeniz/alb_se3|Albéniz|Suite española: Sevilla|4
ses4 Albeniz/alb_se4|Albéniz|Suite española: Cádiz|3
ses5 Albeniz/alb_se5|Albéniz|Asturias (Leyenda)|4
ses6 Albeniz/alb_se6|Albéniz|Suite española: Aragón|4
ses7 Albeniz/alb_se7|Albéniz|Suite española: Castilla|4
ses8 Albeniz/alb_se8|Albéniz|Suite española: Cuba|3
gra2 Granados/gra_esp_2|Granados|Spanish Dance No. 2, Oriental|3
gra3 Granados/gra_esp_3|Granados|Spanish Dance No. 3, Zarabanda|3
gra4 Granados/gra_esp_4|Granados|Spanish Dance No. 4, Villanesca|3
bor1 Borodin/bor_ps1|Borodin|Petite Suite: In the Monastery|3
bor2 Borodin/bor_ps2|Borodin|Petite Suite: Intermezzo|3
bor3 Borodin/bor_ps3|Borodin|Petite Suite: Mazurka in C|3
bor4 Borodin/bor_ps4|Borodin|Petite Suite: Mazurka in D-flat|3
bor5 Borodin/bor_ps5|Borodin|Petite Suite: Rêverie|2
bor6 Borodin/bor_ps6|Borodin|Petite Suite: Serenade|2
bor7 Borodin/bor_ps7|Borodin|Petite Suite: Nocturne|3
burg1 Burgmueller/burg_perlen|Burgmüller|The Pearls, Op. 109|3
burg2 Burgmueller/burg_quelle|Burgmüller|The Spring, Op. 109|3
burg3 Burgmueller/burg_agitato|Burgmüller|Agitato, Op. 109|3
burg4 Burgmueller/burg_geschwindigkeit|Burgmüller|Velocity, Op. 109|3
burg5 Burgmueller/burg_erwachen|Burgmüller|Awakening in the Woods, Op. 109|3
burg6 Burgmueller/burg_gewitter|Burgmüller|The Thunderstorm, Op. 109|3
burg7 Burgmueller/burg_sylphen|Burgmüller|The Sylphs, Op. 109|3
burg8 Burgmueller/burg_trennung|Burgmüller|Separation, Op. 109|3
burg9 Burgmueller/burg_spinnerlied|Burgmüller|Spinning Song, Op. 109|3
sinding Sinding/fruehlingsrauschen|Sinding|Rustle of Spring|4
etincelles Moszkowski/mos_op36_6|Moszkowski|Étincelles|4
'''
L=[]
for x in T.strip().split('\n'):
  a,c,t,l=x.split('|');i,f=a.split();L.append((i,f,c,t,int(l)))
for i,(n,k) in enumerate(((1,3),(2,3),(3,3),(4,3),(5,3),(6,2))):
  for m in range(1,k+1):L.append((f'cle{n}{m}',f'Clementi/clementi_opus36_{n}_{m}','Clementi',f'Sonatina Op. 36 No. {n}, movement {m}',2 if n<4 else 3))
X=[('minute','Chopin','Minute Waltz, Op. 64 No. 1',3),('noct91','Chopin','Nocturne Op. 9 No. 1',3),('noct481','Chopin','Nocturne Op. 48 No. 1',4),('noct551','Chopin','Nocturne Op. 55 No. 1',3),('arab1','Debussy','Arabesque No. 1',3),('hung5','Brahms','Hungarian Dance No. 5',3),('canon','Pachelbel','Canon in D',3),('swan','Tchaikovsky','Swan Lake theme',2),('sugar','Tchaikovsky','Dance of the Sugar Plum Fairy',3),('flowers','Tchaikovsky','Waltz of the Flowers',2),('bumble','Rimsky-Korsakov','Flight of the Bumblebee',4),('air','Bach','Air on the G String',2),('toccata','Bach','Toccata and Fugue in D minor',4),('ave','Schubert','Ave Maria',2),('beet5','Beethoven','Symphony No. 5, 1st movement',4),('lacrimosa','Mozart','Lacrimosa',2)]
if __name__=='__main__':
  json.dump([[i,f'hr/pm/midis/{f}.mid'] for i,f,*_ in L],open('new.json','w'));print(len(L),len({x[0] for x in L}))
