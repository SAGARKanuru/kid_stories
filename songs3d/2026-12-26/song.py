import sys; sys.path.insert(0,__file__.rsplit('/',2)[0]+'/engine')
import numpy as np, song
from song import Song, SFX, slide, noise, _seq, tt, glock
# new sounds: steam whistle, chug, rocket lift-off, giggle, wooden block click
def _whistle(d=.5):
    t=tt(d); e=np.minimum(t/.03,1)*np.minimum((d-t)/.08,1); return sum(np.sin(2*np.pi*f*t+.3*np.sin(2*np.pi*6*t)) for f in (622,740,932))*e*.06+noise(d,1500,6000,1)*e*.05
SFX['choo']=lambda:_seq([(0,_whistle(.28)),(.36,_whistle(.6))])
SFX['chug']=lambda:noise(.16,250,2500,20)*.4
SFX['rocket']=lambda:(lambda t:(noise(2.6,60,900,.4)*.55+noise(2.6,900,6000,.8)*.12)*np.minimum(t/.15,1)*np.minimum((2.6-t)/1.2,1)+slide(140,900,2.6,.6,.3)*.1)(tt(2.6))
SFX['giggle']=lambda:_seq([(k*.13,slide(620+60*(k%2),820+40*(k%2),.09,8,.4)*.3) for k in range(5)])
SFX['block']=lambda:_seq([(0,slide(760,520,.07,30,.4)*.6),(0,noise(.05,800,4000,70)*.4)])*.7
s=Song(bars=62,key=-1,style='ukulele')
A=['G4 E4 F4 G4 A4 G4 E4','F4 D4 E4 F4 G4 F4 D4','E4 G4 C5 B4 A4 G4 A4','G4 A4 G4 F4 E4 D4 C4']; AC=[('C','C'),('Dm','G'),('C','F'),('G','C')]
K=['C5 G4 A4 A4 G4 E4','F4 F4 G4 A4 A4 G4 F4','E4 E4 G4 G4 C5 B4 A4','B4 A4 G4 F4 G4 B4 C5']; KC=[('C','F'),('F','Dm'),('C','Am'),('G','C')]
M=['C4 E4 G4 G4 A4 G4 E4','D4 F4 A4 A4 B4 A4 G4','A4 A4 A4 C5 G4 F4 E4','F4 G4 A4 B4 C5 G4 C5']; MC=[('C','Am'),('Dm','G'),('Am','C'),('F','C')]
Z=['C5 C5 B4 G4 A4 B4 C5','A4 A4 G4 E4 F4 G4 A4','A4 B4 C5 A4 G4 E4 G4','F4 G4 A4 F4 D4 E4 C4']; ZC=[('C','C'),('F','F'),('Am','C'),('F','C')]
P=['E4 G4 A4 G4 E4 G4 A4','A4 G4 F4 E4 D4 E4 G4']; PC=[('Am','C'),('F','G')]
def put(b,ls,T,C,color=None):
    for i,l in enumerate(ls): s.sing(b+i,l,T[i],color); s.chords[b+i]=C[i]
put(2,['Round round cir-cles roll a-long!','Blue square hops and sings a song!','Green rec-tan-gle, tall and wide!','Tri-an-gle comes down the slide!'],A,AC)
CH=['Shapes, shapes, what can we make?','Stack them up, give them a shake!','Turn a-round and close your eyes!','O-pen up for a sur-prise!']
put(6,CH,K,KC); put(24,CH,K,KC)
put(10,['Blue square sits down on the ground!','Tri-an-gle jumps up, spins round!','Is it a hat? No no no!',"It's a lit-tle house, hel-lo!"],M,MC,'blue')
put(14,["Knock knock knock, who's in the house?",'Peek-a-boo! A lit-tle mouse!','Can you help me, can you please?','I can see a moon of cheese!'],A,AC,'yellow')
put(18,['Tri-an-gle turns up-side down!','Cir-cles on top, roll a-round!','Is it a tree? No no no!',"It's an ice cream! Yum, let's go!"],M,MC,'orange')
put(22,['Mouse goes lick lick, oh dear me!','Stop, that tick-les! Hee hee hee!'],P,PC,'pink')
put(28,['Green rec-tan-gle, big and long!','Cir-cles un-der, roll a-long!','Is it a cake? No no no!',"It's a choo choo train, let's go!"],M,MC,'green')
put(32,['Choo choo choo, a-round the hill!','Chug-ga chug-ga, hold on still!','But the moon is up so high!','Choo choo trains can nev-er fly!'],A,AC,'yellow')
put(36,['Ev-ery shape now, come with me!','Square and cir-cles, one two three!','Rec-tan-gle stands up so tall!','Tri-an-gle on top of all!'],['C4 D4 E4 E4 G4 E4 G4','D4 E4 F4 F4 A4 F4 A4','E4 F4 G4 G4 B4 G4 B4','F4 G4 A4 A4 B4 B4 C5'],[('C','C'),('Dm','F'),('Em','G'),('F','G')])
s.line(40,[('Three!',0,[('G4',.8)]),('Two!',1,[('E4',.8)]),('One!',2,[('G4',.8)])]); s.chords[40]=('stop','stop')
s.line(41,[('ZOOM!',0,[('C5',1.6)])],'yellow',big=True); s.chords[41]=('C','C')
put(42,['Zoom zoom, rock-et, to the moon!',"Past the clouds, we'll be there soon!",'Lit-tle stars go whoosh-ing by!','Wave hel-lo up in the sky!'],Z,ZC,'blue')
put(46,['Is the moon a big round cheese?','Can I have a nib-ble, please?','Hee hee hee, that tick-les me!',"I'm a cir-cle, don't you see?"],A,AC,'yellow')
put(50,['Shapes, shapes, what did we make?','For my friends, a big moon cake!','One for you and one for me!','Down we float now, whee whee whee!'],K,KC)
put(54,['Cir-cles roll and square goes hop!','Tri-an-gle spins like a top!','Rec-tan-gle can bend and sway!','We made some-thing fun to-day!'],Z,ZC)
put(58,['Thank you, moon, we wave good-bye!','Moon winks back, high in the sky!'],P,[('Am','C'),('F','G')],'yellow')
s.line(60,[('Good',0,[('E4',.9)]),('night!',1,[('C4',1.8)])]); s.chords[60:62]=[('F','C'),('C','stop')]
f=s.sfx
for i,t in enumerate((.55,.95,1.35,1.75,2.15)): f('boing',t,.9,i*.3-.6); f('thud',t,.5)
f('sparkle',3)
for t in (6,6.5,7,7.5): f('boing',t,.6)
f('whoosh',4); f('whoosh',8); f('boing',9); f('whoosh',10.2); f('thud',11.3)
for t in (13.9,14.1,14.4,50,50.2,50.4,50.7): f('block',t)
f('whoosh',16); f('whoosh',52); f('sparkle',18); f('pop',18.05,.5)
f('block',20.5,1.2); f('whoosh',22); f('block',22.8,1.2); f('pop',24.1,.35); f('boing',25.5); f('whoosh',25.9); f('pop',26,.8)
for t in (28.1,28.6,29.1): f('stomp',t,.8); f('block',t)
f('pop',30.05,.7); f('squeak',30.3); f('squeak',32.4,.8); f('sparkle',34)
f('whoosh',36); f('boing',36.7); f('block',38.4,1.2); f('block',38.9,1.2); f('squeak',39.3,.6); f('pop',40.1,.35); f('boing',41.5); f('whoosh',41.9); f('pop',42,.8); f('sparkle',42.5)
f('squeak',44.6); f('squeak',45.1); f('giggle',46.2); f('giggle',47.1)
f('boing',54.2); f('thud',54.5); f('thud',54.8); f('thud',55.1); f('pop',54.2,.4)
f('block',56.7); f('block',58.5); f('block',58.9); f('block',59.3); f('block',59.6); f('pop',60.1,.35); f('boing',61.5); f('whoosh',61.9); f('pop',62,.8); f('choo',62.9,1.2)
f('choo',64.1,1.1)
for k in range(8): f('chug',64+k*.5,.9); f('chug',64.25+k*.5,.6)
f('squeak',67.8); f('sparkle',68); f('boing',70.2,1.2); f('thud',70.8); f('boing',71.1,1.2); f('thud',71.7,1.2)
f('whoosh',72); f('block',74.5,1.2); f('block',75,1.2); f('block',75.4,1.2); f('boing',76.1); f('block',76.8,1.2); f('whoosh',78); f('block',78.8,1.2); f('squeak',79.4)
for t in (80,80.5,81): f('bell',t)
f('rocket',81.9,1.7); f('pop',82,.5); f('whoosh',84.5); f('whoosh',86); f('whoosh',87); f('sparkle',88); f('sparkle',89); f('bell',90,.7); f('bell',90.5,.7)
f('boing',94); f('squeak',94.6); f('squeak',95.1); f('giggle',96.1,1.3); f('giggle',97,1.2); f('sparkle',98)
f('pop',102.1,.8); f('sparkle',103); f('squeak',104.5); f('squeak',105.5); f('whoosh',106); f('whoosh',107)
f('sparkle',108); 
for t in (109,109.5): f('boing',t,.7)
f('whoosh',110); f('whoosh',111); f('boing',112.5,.6); f('boing',113.5,.6); f('pop',114,.6); f('sparkle',118.5); f('bell',118,.8); f('sparkle',121.5)
s.save(__file__.rsplit('/',1)[0]+'/build')
