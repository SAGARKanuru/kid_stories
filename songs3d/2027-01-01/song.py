import sys; sys.path.insert(0,__file__.rsplit('/',2)[0]+'/engine')
import numpy as np, song
from song import Song, SFX, slide, noise, _seq, tt, glock, hz, clap
# new sounds: balloon pop, balloon squeak, feather poof, cluck, pom-pom plip, sniff, heartbeat, sun yawn, giggle, flying up, falling down, soft bounce
SFX['bang']=lambda:_seq([(0,noise(.16,300,9000,38)*1.2),(0,slide(900,120,.07,14,.4)*.8),(.05,noise(.3,700,5000,16)*.25)])
SFX['rub']=lambda:_seq([(k*.13,slide(700+120*(k%2),1150+90*(k%2),.1,1,.7)*.16) for k in range(3)])
SFX['poof']=lambda:_seq([(0,noise(.5,120,1400,8)*.9),(0,slide(240,90,.2,9,.4)*.6),(.05,noise(.7,1500,7000,5)*.22)])
def _cl(f,d): t=tt(d); p=2*np.pi*np.cumsum(f*(1+.25*np.sin(np.pi*t/d)))/song.R; return (np.sin(p)+.7*np.sin(2*p)+.5*np.sin(3*p)+.3*np.sin(4*p))*np.sin(np.pi*t/d)**.5*.17
SFX['cluck']=lambda:_seq([(0,_cl(430,.09)),(.16,_cl(450,.09)),(.32,_cl(560,.28))])
SFX['cluck1']=lambda:_cl(470,.1)
SFX['plip']=lambda:_seq([(0,slide(520,1050,.07,10,.3)*.5),(.05,noise(.06,800,3500,50)*.3)])
SFX['sniff']=lambda:_seq([(0,noise(.16,1800,6500,0)*np.sin(np.pi*tt(.16)/.16)*.16),(.22,noise(.22,1800,6500,0)*np.sin(np.pi*tt(.22)/.22)*.2)])
SFX['heart']=lambda:_seq([(0,slide(95,60,.14,14,.2)*.9),(.2,slide(85,55,.16,14,.2)*.7)])
SFX['yawn']=lambda:slide(330,620,.45,0,.5)*.12
SFX['tee']=lambda:_seq([(k*.125,slide(660+90*(k%2),870+80*(k%2),.085,8,.5)*.3) for k in range(6)])
SFX['up']=lambda:slide(260,1500,.8,.3,.3)*.2
SFX['down']=lambda:slide(1400,240,.85,.2,.3)*.18
SFX['soft']=lambda:_seq([(0,slide(190,420,.16,6,.3)*.6),(.15,slide(300,560,.12,7,.3)*.3)])
SFX['gasp']=lambda:noise(.38,900,6000,0)*np.sin(np.pi*tt(.38)/.38)**1.5*.24
SFX['shake']=lambda:_seq([(k*.09,noise(.05,3000,9000,50)*.25) for k in range(5)])
s=Song(bars=62,key=1,style='marimba')
f=s.sfx
def L(b,text,notes,c,color=None): s.sing(b,text,notes,color); s.chords[b]=c
def big(b,w,ns,c=('C','F'),at=0): s.line(b,[(w,at,ns)],big=True); s.chords[b]=c
def chorus(b):
    L(b,'Hop-py, hop-py, hap-py, hey!','G4 A4 G4 A4 C5 A4 C5',('C','Am')); L(b+1,"Hap-py, hap-py New Year's Day!",'A4 F4 A4 F4 G4 E4 D4',('F','G'))
    L(b+2,'Clap your hands and dance and play!','E4 E4 G4 G4 A4 G4 B4',('C','G')); L(b+3,'Hop, hop, hop! Hoo-ray, hoo-ray!','C5 A4 F4 G4 E4 D4 C4',('F','C'))
# 1. first morning of the year
s.line(0,[('Happy',0,[('G4',.5),('E4',.45)]),('New',1,[('A4',.9)]),('Year!',2,[('C5',1.7)])],'yellow'); s.chords[0]=('C','F'); s.chords[1]=('G','G')
L(2,'Good morn-ing, sun! Good morn-ing, you!','E4 G4 E4 C4 E4 G4 A4 G4',('C','Am'),'yellow'); L(3,"It's New Year's Day! The sky is blue!",'D4 F4 D4 C4 D4 F4 G4 A4',('Dm','F'))
L(4,'Lit-tle Fox and Mon-key, hey!','E4 E4 G4 E4 A4 G4 E4',('C','Am')); L(5,"Dance and hug on New Year's Day!",'F4 E4 D4 F4 E4 D4 C4',('G','C'))
L(6,'Here comes Pip! She says: hug me!','G4 G4 C5 G4 A4 B4 C5',('C','G')); L(7,'Rea-dy, stead-y, one, two, three!','A4 F4 A4 F4 G4 A4 B4',('F','G'))
big(8,'POP!',[('C5',1.2)],('stop','C'))
L(9,'Ouch, ouch, ouch! Those prick-ly spikes!','A4 A4 A4 G4 F4 E4 D4',('F','Dm'),'red')
L(10,'How do you hug a hedge-hog, hey?','E4 G4 E4 G4 A4 G4 F4 E4',('C','Am')); L(11,"Let's find a brand new way to-day!",'F4 A4 F4 A4 G4 A4 B4 G4',('F','G'))
chorus(12)
# 2. bump
L(16,"Fox says: let's go bump, bump, bump!",'C5 G4 A4 G4 E4 E4 E4',('C','Am'),'orange'); L(17,'Side to side and jump, jump, jump!','A4 F4 G4 F4 A4 B4 C5',('F','stop'),'orange')
big(18,'BOING!',[('C5',1.4)],('stop','C'))
L(19,'Up goes Fox, so high, high, high!','C4 E4 G4 A4 G4 A4 C5',('C','F')); L(20,"Not that way! An-oth-er try!",'A4 F4 D4 E4 F4 G4 G4',('Dm','G'))
# 3. pillow
L(21,'Mon-key says: a pil-low hug!','C5 G4 A4 F4 G4 E4 F4',('C','F'),'pink'); L(22,'Nice and soft and warm and snug!','D4 F4 A4 G4 F4 A4 B4',('Dm','stop'),'pink')
big(23,'POOF!',[('C5',1.2)],('stop','C'))
L(24,'Feath-ers on my nose and head!','E4 G4 A4 G4 E4 G4 C5',('Am','C'),'white'); L(25,"I'm a chick-en! Mon-key said.",'A4 F4 G4 E4 F4 D4 C4',('F','C'),'white')
s.line(26,[('Cluck,',0,[('G4',.8)]),('cluck,',1,[('G4',.8)]),('cluck!',2,[('C5',1.2)])],'yellow'); s.chords[26]=('C','stop')
L(27,'Flap your wings now! One, two, three!','A4 F4 A4 F4 G4 A4 B4',('F','G'),'yellow')
chorus(28)
# 4. a tear, then an idea
L(32,'Pip sits down. A ti-ny tear.','A4 G4 E4 E4 F4 E4 D4',('Am','Dm'),'blue'); L(33,'Will I get a hug this year?','E4 E4 G4 F4 E4 D4 B3',('Am','G'),'blue')
L(34,'Look! The pom-poms, soft and round!','C5 G4 A4 G4 E4 F4 G4',('C','F')); L(35,'In the box that Mon-key found!','A4 F4 A4 G4 F4 E4 D4',('F','G'))
L(36,'Red one, blue one, yel-low too!','E4 G4 E4 G4 A4 G4 E4',('C','Am')); L(37,'Stick, stick, stick, we stick a few!','F4 F4 F4 E4 D4 E4 F4',('Dm','F'))
L(38,'More and more and more and more!','G4 E4 A4 F4 B4 G4 C5',('C','F')); L(39,'Soft-er than she was be-fore!','A4 A4 G4 F4 G4 A4 B4',('F','stop'))
big(40,'FLUFFY!',[('G4',.6),('C5',1.8)])
L(41,'Pip, may we hug you to-day?','G4 E4 F4 G4 A4 G4 E4',('C','Am')); L(42,'Yes, oh yes! Come here! Hoo-ray!','A4 F4 A4 G4 A4 G4 B4',('F','stop'),'pink')
big(43,'HUG!',[('C5',2.4)],('C','F'))
L(44,'Warm and fluf-fy, soft and snug!','E4 G4 A4 G4 C5 B4 A4',('C','Am'),'pink'); L(45,"That's the ver-y best New Year hug!",'F4 F4 A4 A4 G4 E4 D4 C4',('G','C'),'pink')
chorus(46)
# 5. who is in the pom-pom?
L(50,'Wait! One pom-pom moves. But who?','A4 E4 G4 E4 A4 B4 C5',('Am','G'),'yellow'); L(51,'Yel-low pom-pom, is that you?','A4 F4 A4 F4 E4 F4 G4',('Dm','stop'),'yellow')
big(52,'CHEEP!',[('C5',1.3)],('stop','C'))
L(53,'Lit-tle Chick says: hug me too!','G4 E4 G4 C5 A4 B4 C5',('F','C'),'yellow')
L(54,"Who will you hug on New Year's Day?",'E4 G4 E4 G4 A4 G4 F4 E4',('C','Am')); L(55,'Ask them first, then hug a-way!','F4 A4 G4 F4 G4 A4 B4',('F','G'))
chorus(56)
s.line(60,[('Happy',0,[('G4',.5),('E4',.45)]),('New',1,[('B4',.9)]),('Year!',2,[('C5',1.8)])],'yellow'); s.chords[60]=('G','C'); s.chords[61]=('C','stop')
# effects (seconds)
f('pop',0,.9); f('sparkle',.9); f('tee',2.3); f('yawn',3.0); f('chirp',3.5); f('chirp',4.4); f('sparkle',6.1,.7); f('boing',8); f('boing',9); f('boing',10,.7); f('squeak',11,.7)
for k in range(6): f('boing',12+k*.25,.5)
f('whoosh',14.9,.9); f('rub',15.45,1.4); f('bang',16,1.5); f('gasp',16.5); f('thud',16.9,.8)
for t in (18,18.5,19): f('squeak',t)
f('sparkle',22.4,.6)
for b in (12,28,46,56):
    for k in range(4): f('boing',b*2+k*.5,.55)
    f('clap',b*2+2,1); f('clap',b*2+2.5,1); f('whoosh',b*2+3,.8); f('sparkle',b*2+5.2,.9)
for t in (33,33.25,33.5): f('thud',t,.9)
for t in (35,35.25,35.5): f('boing',t,.7)
f('boing',36,1.6); f('up',36.05,1.3); f('chirp',38.5); f('down',39.9,1.2); f('thud',40.75,1.5); f('tee',41.3,.6)
f('squeak',42.5); f('rub',44.5,.8); f('rub',45.2,1); f('poof',46,1.6); f('bang',46,.5); f('gasp',47.0,.9); f('squeak',48.6); f('cluck',50.9,.9)
for t in (52,52.5,53): f('cluck1',t,1.2)
f('cluck',53.25,1)
for t in (54,54.5,55,55.5): f('whoosh',t,.7)
f('sniff',64.9,1.3); f('sniff',66.9,1.3); f('gasp',68); f('sparkle',68.4,.8); f('pop',71.0,.5)
for t in (72,72.5,73,74,74.25,74.5): f('plip',t,1.2)
for k in range(4): f('plip',75+k*.25,1,(-1)**k*.3)
for k in range(15): f('plip',76+k*.25,.8,(-1)**k*.4)
f('up',79.0,.7); f('pop',80,1.0); f('soft',80.4); f('sparkle',80.9); f('squeak',85,.8); f('whoosh',85.5); f('soft',86,1.5); f('sparkle',86.3)
for t in (87,88,89,90,91): f('heart',t,1.1)
f('rub',100.4,.7); f('rub',101.3,.8); f('gasp',101.9,.7); f('rub',102.6,.9); f('rub',103.4,1); f('pop',104,1); 
for t in (104.1,104.6,105.1,106.2,107.3): f('chirp',t,1.3)
f('soft',107,1); f('sparkle',108.4,.7); f('heart',110.2); f('heart',111); f('pop',120,1); f('sparkle',120.4); f('soft',122,1.6); f('soft',122.5,.9); f('gasp',122.75,.8); f('bang',123.2,1.4); f('tee',123.4,1)
s.save(__file__.rsplit('/',1)[0]+'/build')
