import sys; sys.path.insert(0,__file__.rsplit('/',2)[0]+'/engine')
import numpy as np, song
from song import Song, SFX, slide, noise, _seq, tt, glock, hz
# new sounds: snores of every size (breath in = rattle, breath out = whistle), tiny peep, yawn, ribbit, hoot-hoot, crickets, giggle, tiptoe
def _in(f,d,r=24):  # rattling breath in
    t=tt(d); f0=f*(1+.35*(t/d)); ph=2*np.pi*np.cumsum(f0)/song.R; saw=sum(np.sin(k*ph)/k for k in range(1,14)); gate=(.35+.65*np.clip(np.sin(2*np.pi*r*t),0,1)); env=np.sin(np.pi*np.clip(t/d,0,1)**1.6)**.7
    return np.tanh(1.5*saw*gate)*env*.26+noise(d,300,2600,0)*gate*env*.22
def _out(f1,f2,d): t=tt(d); f=f1*(f2/f1)**(t/d)+f1*.02*np.sin(2*np.pi*7*t); env=np.sin(np.pi*(t/d))**.6; return np.sin(2*np.pi*np.cumsum(f)/song.R)*env*.13+noise(d,900,5000,0)*env*.07
SFX['snorein']=lambda:_in(88,.98); SFX['snoreout']=lambda:_out(1500,620,.95)
SFX['hugein']=lambda:_in(70,1.9,20)*1.2; SFX['hugeout']=lambda:_seq([(0,_out(1250,420,1.6)*1.1),(0,noise(1.7,200,3000,1.2)*.3)])
SFX['bearsn']=lambda:_in(62,.46,22); SFX['lionsn']=lambda:_in(105,.44,28); SFX['pandasn']=lambda:_in(150,.4,30)*.9; SFX['koalasn']=lambda:_in(215,.36,32)*.8; SFX['whist']=lambda:_out(1700,1000,.42)
SFX['peep']=lambda:_seq([(0,slide(1500,1750,.09,3,0)*.2),(.16,slide(1750,1250,.2,4,0)*.16)])
SFX['yawn']=lambda:(lambda t:(lambda f:sum(np.sin(2*np.pi*k*np.cumsum(f)/song.R)/k**1.6 for k in (1,2,3)))(330+190*np.sin(np.pi*np.minimum(t/.9,1))-120*np.clip(t-.9,0,1))*np.sin(np.pi*t/1.6)**.8*.13)(tt(1.6))
SFX['ribbit']=lambda:_seq([(0,(lambda t:np.tanh(3*np.sin(2*np.pi*170*t))*(.5+.5*np.sin(2*np.pi*42*t))*np.sin(np.pi*t/.16)*.22)(tt(.16))),(.19,(lambda t:np.tanh(3*np.sin(2*np.pi*(190*t+140*t*t)))*(.5+.5*np.sin(2*np.pi*46*t))*np.sin(np.pi*t/.2)*.25)(tt(.2)))])
SFX['crickets']=lambda:_seq([(k*.5+j*.05,slide(4200,4300,.03,5,0)*.12) for k in range(4) for j in range(3)])
SFX['giggle']=lambda:_seq([(k*.13,slide(640+60*(k%2),840+40*(k%2),.09,8,.4)*.3) for k in range(5)])
SFX['tip']=lambda:_seq([(0,slide(900,700,.05,30,.3)*.25),(0,noise(.04,1500,6000,90)*.12)])
s=Song(bars=60,key=1,style='marimba')
A=['E4 A4 A4 B4 C5 B4 A4','G4 G4 E4 G4 A4 G4 E4','F4 A4 A4 C5 B4 A4 G4','E4 F4 G4 B4 A4 G4 C5']; AC=[('Am','Am'),('C','Em'),('F','G'),('G','C')]
K=['G4 G4 G4 E4 C5 C5 C5','A4 F4 A4 F4 G4 E4 C4','D4 F4 E4 G4 A4 G4 F4','E4 G4 B4 A4 B4 B4 C5']; KC=[('C','C'),('F','C'),('Dm','F'),('G','C')]
X=['A4 A4 C5 B4 A4 G4 E4','C5 C5 G4 E4 F4 E4 D4']; XC=[('Am','Em'),('C','G')]
C4=['A3 C4 E4 E4 D4 C4 E4','F4 F4 E4 D4 E4 E4 A3','A4 A4 A4 G4 E4 F4 G4','C5 A4 G4 E4 G4 A4 B4']; C4C=[('Am','Am'),('Dm','Am'),('F','C'),('F','G')]
Q=['E4 E4 G4 G4 C5 B4 A4','F4 F4 A4 A4 G4 F4 E4','D4 E4 F4 A4 G4 A4 B4']; QC=[('C','Am'),('F','C'),('Dm','G')]
L=['C5 B4 A4 G4 A4 G4 E4','A4 G4 F4 E4 F4 E4 D4','E4 F4 G4 E4 A4 A4 G4','F4 E4 D4 G4 F4 D4 C4']; LC=[('C','Am'),('F','G'),('C','F'),('G','C')]
S=['C4 E4 G4 C5 B4 G4 A4','F4 A4 C5 A4 G4 A4 B4','C5 C5 A4 A4 G4 E4 G4','A4 F4 E4 F4 D4 E4 C4']; SC=[('C','Em'),('F','G'),('Am','C'),('F','C')]
def put(b,ls,M,C,color=None):
    for i,l in enumerate(ls): s.sing(b+i,l,M[i],color); s.chords[b+i]=C[i]
def snore(b,n='C5',c=('stop','stop')): s.line(b,[('SNORE!',0,[(n,1.6)])],big=True); s.chords[b]=c
CH=['Who, who, who goes snore, snore, snore?','Loud-er, loud-er than be-fore!','Tip-toe, tip-toe, come with me!','Who, who, who, who can it be?']
s.chords[0:2]=[('Am','Am'),('F','G')]
put(2,['Stars are out, the moon is bright!','Cud-dle up and say good night!','Close your eyes now, one, two, three!','Not a sound from you and me!'],A,AC)
snore(6)
put(7,['Li-on! Pan-da! Is it you?',"No, no, no, it's not us two!"],X,XC,'pink')
put(9,CH,K,KC)
put(13,['Is it Owl, up in the tree?',"Hoo, hoo, hoo! No, it's not me!"],X,XC,'purple'); snore(15)
put(16,['Is it Frog, down by the lake?',"Rib-bit! No, I'm wide a-wake!"],X,XC,'green'); snore(18)
put(19,CH,K,KC)
put(23,['Here is a cave, so dark and deep!'.replace('Here is','Here\'s'),'Some-one big is fast a-sleep!','Big, big Bear, oh, is it you?',"No! I'm just as tired as you!"],C4,C4C,'orange')
snore(27)
put(28,['Look! That flow-er shook and shook!','Tip-toe, tip-toe, have a look!','O-pen, pet-als! One, two, three!'],Q,QC,'pink')
s.line(31,[('LADYBUG?!',0,[('G4',.5),('B4',.5),('C5',1.4)])],'red',big=True); s.chords[31]=('C','stop')
put(32,["She's so lit-tle, she's so small!",'But she snores the most of all!'],X,XC,'red')
s.line(34,[('SNORE!',0,[('B4',2.4)])],big=True); s.chords[34]=s.chords[35]=('stop','stop')
put(36,['Tuck her in, so warm and tight!','Pat her back and dim the light!','Now she makes a ti-ny peep!','Peep, peep, peep! Now we can sleep!'],L,LC)
put(40,['Stretch up high and touch the moon!','Yawn with me, we\'ll sleep so soon!','Wig-gle toes and blink your eyes!','Good night, stars up in the skies!'],S,SC)
put(44,['No more, no more snore, snore, snore!','Soft and qui-et, like be-fore!','Ev-ery-bod-y, one by one,','Falls a-sleep, the day is done!'],K,KC,'#bfe0ff')
s.chords[48:53]=[('stop','stop')]*5
snore(52)
s.sing(53,'Hey! Who goes snore, snore, snore, snore?','C5 G4 E4 C5 C5 C5 C5','red'); s.chords[53]=('C','C')
s.sing(54,"I can't sleep here an-y-more!",'A4 F4 A4 F4 G4 E4 C4','red'); s.chords[54]=('F','C')
s.sing(55,'Who, who, who, who can it be?','E4 G4 B4 A4 B4 B4 C5'); s.chords[55]=('G','C')
s.sing(56,'Ev-ery-one! And you and me!','D4 F4 A4 B4 A4 G4 C5'); s.chords[56]=('Dm','G')
s.line(57,[('Good',0,[('G4',.9)]),('night!',1,[('E4',1.6)])]); s.chords[57]=('C','F')
s.chords[58:60]=[('C','stop'),('stop','stop')]
f=s.sfx
f('sparkle',.2); f('crickets',.4,.7); f('yawn',1.6,.9); f('yawn',2.6,.6); f('crickets',3.8,.4); f('squeak',6.2,.4); f('sparkle',4.6,.6); f('thud',9.5,.4)
def big(b,g=1.2): f('snorein',b*2,g); f('snoreout',b*2+1,g*1.2); f('whoosh',b*2+1,1.2)
big(6,1.3); f('boing',13,.9); f('boing',13.2,.7); f('boing',13.4,.7); f('squeak',15,.5); f('squeak',16.6,.6)
for b in (9,19):
    for k in range(4): f('stomp',b*2+k*.5,.3)
    for k in range(8): f('tip',b*2+4+k*.25,1)
    f('boing',b*2+6.0,.4); f('boing',b*2+7,.4)
f('hoot',28.1,1.1); f('whoosh',27.5,.6); big(15,1.35); f('chirp',31.3); f('thud',31.8,.6)
f('splash',33.2,.7); f('ribbit',34.0,1.6); big(18,1.4); f('splash',37.2,1.4); f('squeak',37.9,1)
f('bearsn',46.1,.8); f('whist',47,.6); f('bearsn',48.1,.8); f('whist',49,.6); f('sparkle',50.3,.5); f('roar',52,.8); f('squeak',53.3,.6); big(27,1.5); f('boing',55.5,.8); f('thud',55.7,.8)
for k in range(4): f('squeak',56.3+k*.4,.35)
for k in range(8): f('tip',58+k*.25,1)
for t in (61,61.5,62-.05): f('boing',t,.6)
f('pop',62,1.5); f('sparkle',62.7); f('peep',63.2,.8); f('squeak',64.6,.5); f('squeak',65.4,.5)
f('hugein',68,1.7); f('snorein',68.9,.8); f('hugeout',70,1.8); f('whoosh',70,1.6); f('whoosh',70.5,1.5); f('chirp',70.6); f('squeak',70.9,.8); f('thud',71.5,1.3)
f('whoosh',72.6,.6); f('squeak',73.4,.4); f('sparkle',75.3,.6); f('peep',77.5,1.4)
for t in (78,78.5,79): f('peep',t,1.4)
f('stretch' if 'stretch' in SFX else 'whoosh',80.3,.8); f('sparkle',81,.9); f('yawn',82.3,1.2); f('yawn',83,.7); f('squeak',84.2,.7); f('squeak',84.7,.7); f('bell',85,.6); f('bell',85.5,.6); f('sparkle',86.6,.8)
f('peep',89.2,.6); f('peep',91.2,.6); f('yawn',93,.7); f('thud',93.5,.5); f('thud',94.2,.5); f('thud',95,.6)
f('crickets',96.4,1); f('peep',97.4,.9)
# the snoring band: bar 49 bear, bar 50 lion + panda, bar 51 all of them on the beat
for t in (98,99,100,101,102,103): f('bearsn',t,1.5)
for t in (98.5,99.5): f('whist',t,1)
for t in (100.5,101.5,102.5,103.5): f('lionsn',t,1.4,-.3)
for t in (100.25,101.25,102.25,103.25): f('pandasn',t,1,.3)
for t in (102.75,103.75,101.75): f('koalasn',t,1.1,.5)
for t in (102,102.5,103,103.5): f('clap',t,.6); f('ribbit',t+.25,.5)
f('hoot',102,.4); f('hoot',103,.4)
big(52,1.8); f('hugein',104,.7); f('pop',105,.9); f('boing',105.2,.9)
f('squeak',107,.6); f('stomp',109.5,.6); f('stomp',110,.6); f('giggle',112,1.2); f('sparkle',113.5,.8); f('whoosh',114.6,.6)
f('sparkle',115.5,.6); f('bearsn',116.6,1); f('peep',117.3,1.5); f('crickets',117.6,.6); f('peep',118.4,1.4); f('sparkle',118.8,.5)
s.save(__file__.rsplit('/',1)[0]+'/build')
