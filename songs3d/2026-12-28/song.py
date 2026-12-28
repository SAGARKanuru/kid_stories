import sys; sys.path.insert(0,__file__.rsplit('/',2)[0]+'/engine')
import numpy as np, song
from song import Song, SFX, slide, noise, _seq, tt, glock, hz
# new sounds: beep-beep, engine purr, brakes, rubber stretch, big boing, squeeze, party horn, gulp, burp, crickets, giggle, hush
def _bp(f,d): t=tt(d); return sum(np.sin(2*np.pi*f*k*t)/k for k in (1,2,3,4))*np.minimum(t/.01,1)*np.minimum((d-t)/.03,1)
SFX['beep']=lambda:_seq([(0,(_bp(466,.13)+_bp(587,.13))*.11),(.2,(_bp(466,.24)+_bp(587,.24))*.11)])
SFX['engine']=lambda:(lambda t:np.sin(2*np.pi*62*t+1.5*np.sin(2*np.pi*31*t))*(.6+.4*np.sin(2*np.pi*8*t))*np.minimum(t/.3,1)*np.minimum((2.0-t)/.5,1)*.16)(tt(2.0))
SFX['brake']=lambda:slide(1500,900,.4,1.5,.5)*.07
SFX['stretch']=lambda:(lambda t:slide(180,330,.42,0,.6)*(1+.5*np.sin(2*np.pi*34*t))*.2)(tt(.42))
SFX['bigboing']=lambda:_seq([(0,(lambda t:np.sin(2*np.pi*np.cumsum(150+240*np.exp(-t*3)+70*np.sin(2*np.pi*9*t)*np.exp(-t*2.5))/song.R)*np.exp(-t*3.2)*.55)(tt(1.0))),(0,SFX['pop']()*.7)])
SFX['squeeze']=lambda:slide(520,240,.42,0,.7)*(1+.5*np.sin(2*np.pi*40*tt(.42)))*.16
SFX['blower']=lambda:_seq([(0,_bp(520,.12)*.1),(.12,_bp(700,.5)*.1)])
SFX['gulp']=lambda:_seq([(0,slide(300,110,.13,2,.3)*.6),(.16,slide(130,420,.1,3,.3)*.5)])
SFX['burp']=lambda:(lambda t:np.tanh(2.5*np.sin(2*np.pi*np.cumsum(105-45*t+9*np.sin(2*np.pi*23*t))/song.R))*(.6+.4*np.sin(2*np.pi*27*t))*np.minimum(t/.03,1)*np.minimum((.75-t)/.2,1)*.34)(tt(.75))
SFX['crickets']=lambda:_seq([(k*.5+j*.05,slide(4200,4300,.03,5,0)*.12) for k in range(4) for j in range(3)])
SFX['giggle']=lambda:_seq([(k*.13,slide(640+60*(k%2),840+40*(k%2),.09,8,.4)*.3) for k in range(5)])
SFX['aww']=lambda:_seq([(0,slide(520,430,.3,2,.4)*.25),(.32,slide(430,300,.6,2,.4)*.25)])
SFX['baa']=lambda:(lambda t:sum(np.sin(k*2*np.pi*np.cumsum(330-60*t+14*np.sin(2*np.pi*9*t))/song.R)/k for k in range(1,9))*(.65+.35*np.sin(2*np.pi*9*t))*np.minimum(t/.03,1)*np.minimum((.6-t)/.1,1)*.13)(tt(.6))
s=Song(bars=63,key=0,style='ukulele')
A=['G4 E4 C4 E4 G4 A4 G4','A4 G4 F4 D4 F4 G4 E4','G4 E4 C4 E4 A4 C5 A4','G4 F4 D4 E4 F4 A4 G4']; AC=[('C','C'),('F','C'),('C','Am'),('Dm','G')]
K=['C5 B4 A4 G4 A4 B4 C5','A4 G4 F4 E4 F4 G4 A4','G4 A4 B4 G4 E4 G4 A4','F4 G4 A4 B4 C5 G4 C5']; KC=[('C','Am'),('F','Dm'),('G','Em'),('F','C')]
X=['E4 G4 A4 A4 C5 A4 G4','F4 A4 G4 F4 E4 F4 D4']; XC=[('C','F'),('Dm','G')]
T=['E4 E4 F4 E4 D4 E4 C4','D4 D4 E4 F4 A4 G4 E4','F4 F4 E4 D4 F4 A4 G4','E4 D4 E4 F4 G4 A4 B4']; TC=[('Am','Am'),('Dm','Em'),('F','Dm'),('Em','G')]
P=['C5 G4 A4 B4 C5 B4 A4','F4 A4 C5 A4 G4 A4 G4','E4 G4 C5 C5 B4 A4 G4','F4 E4 F4 G4 A4 B4 C5']; PC=[('C','Am'),('F','C'),('C','Am'),('F','G')]
D=['C4 E4 G4 C5 A4 G4 A4','C5 A4 G4 E4 F4 A4 G4','E4 E4 G4 G4 F4 E4 D4','D4 E4 F4 G4 B4 A4 C5']; DC=[('C','F'),('C','G'),('Am','G'),('Dm','C')]
def put(b,ls,M,C,color=None):
    for i,l in enumerate(ls): s.sing(b+i,l,M[i],color); s.chords[b+i]=C[i]
def st(b,w='Stretch',n=('E4','G4','B4')): s.line(b,[(w+',',0,[(n[0],.8)]),(w.lower()+',',1,[(n[1],.8)]),(w.upper()+'...',2,[(n[2],1.5)])],'white'); s.chords[b]=('G','stop')
def big(b,w,ns,c=('C','F')): s.line(b,[(w,0,ns)],big=True); s.chords[b]=c
CH=['Stretch-y bus, oh stretch-y bus!','There is room for all of us!','Hop on in and hold on tight!','Bounce a-long from left to right!']
put(2,['Lit-tle bus goes beep beep beep!','Down the hill and past the sheep!','Who is wait-ing? Who, who, who?','May I come a-long with you?'],A,AC)
put(6,['Here is tall, tall, tall gi-raffe!',"She's too tall! Oh, what a laugh!"],X,XC,'yellow'); st(8); big(9,'TALL!',[('C5',1.6)])
put(10,CH,K,KC)
put(14,['Look! A hip-po, big and wide!','Can he ev-er fit in-side?'],X,XC,'purple'); st(16); big(17,'WIDE!',[('C5',1.6)])
put(18,['Here is long, long croc-o-dile!','Long, long tail and long, long smile!'],X,XC,'green'); st(20); big(21,'LONG!',[('C5',1.6)])
put(22,CH,K,KC)
put(26,['Ev-ery-one has got a box!',"What's in-side it? No one talks!","Hush, hush, hush! It's a sur-prise!",'Lit-tle bus rolls both his eyes!'],A,AC)
put(30,['Wait for me! sings ti-ny snail!','Slow, slow, slow, she leaves a trail!'],X,XC,'pink'); st(32); s.line(33,[('Ting!',1,[('C5',.9)]),('Hee',2,[('E4',.5)]),('hee!',2.5,[('G4',.9)])]); s.chords[33]=('stop','C')
put(34,["Oh no! Here's a tun-nel, see?",'Ti-ny as a door can be!','We are long and tall and wide!',"Push, push, push! We're stuck in-side!"],T,TC)
put(38,['Lit-tle bus be-gins to frown.','Ti-ny snail says, Don\'t feel down!','Ev-ery-one, breathe in with me!','Now be small as small can be!'],T,TC)
st(42,'Squeeze',('B4','G4','E4')); big(43,'POP!',[('C5',1.2)])
put(44,['Who turned off the lights in here?','I see eyes, both far and near!'],['A4 A4 G4 E4 F4 E4 D4','E4 E4 G4 G4 A4 A4 B4'],[('Am','Dm'),('Am','G')],'#c9a2ff')
big(46,'SURPRISE!',[('G4',.5),('C5',1.5)])
put(47,["It's your birth-day, lit-tle bus!",'All the box-es are from us!','Look! A cake! And look! A hat!','And a cher-ry, just like that!'],P,PC)
put(51,['Stretch-y bus, oh stretch-y bus!','Bir-thday hugs from all of us!','Clap your hands and hold on tight!','Bounce a-long from left to right!'],K,KC)
put(55,['Stretch up tall and touch the sky!','Stretch out wide, like wings to fly!','Stretch out long, now touch your toes!','Squeeze in small and wig-gle nose!'],D,DC)
s.sing(59,'Bus eats all the cake, yum yum!','A4 A4 F4 G4 A4 G4 E4'); s.chords[59]=('F','C')
s.line(60,[('Uh',0,[('E4',.6)]),('oh!',.75,[('G4',.9)]),('Tum-tum-tum!'.replace('-',' ').split()[0],2,[('C4',.45)]),('tum',2.5,[('D4',.45)]),('tum!',3,[('E4',.8)])]); s.chords[60]=('F','stop')
big(61,'BURP!',[('G4',1.4)],('stop','stop')); s.chords[61]=('stop','C'); s.line(62,[('Beep!',0,[('G4',.8)]),('Beep!',1,[('C5',1.2)])]); s.chords[62]=('G','C')
f=s.sfx
f('engine',.2); f('beep',1.0); f('beep',3); f('engine',4,.7); f('beep',5.0,.8); f('baa',7,.9); f('baa',7.6,.5,.4); f('brake',8.6); f('bell',9.5); f('boing',11.2,.6)
f('boing',12.2,.7); f('whoosh',13); f('thud',15,1); f('squeak',15.4)
for b in (8,16,20): 
    for k in range(3): f('stretch',b*2+k*.5,.8+.2*k)
    f('bigboing',b*2+2,1.2); f('sparkle',b*2+2.6,.7); f('beep',b*2+3.1,.7)
for b in (10,22,51):
    f('engine',b*2,.5) if b<51 else f('blower',b*2+.1,.8)
    for k in range(4): f('boing',b*2+4+k,.35); 
    f('whoosh',b*2+6); f('whoosh',b*2+7)
f('brake',27.3); f('stomp',28.1); f('stomp',28.6); f('stomp',29.1); f('stomp',29.6); f('whoosh',30.4); f('thud',31,1.2)
f('brake',35.4); f('boing',36.5,.6); f('boing',37,.6); f('whoosh',39.2); f('thud',39.8,1)
f('sparkle',52.2); f('squeak',53.2); f('squeak',54.2); f('thud',55,.5); f('squeak',55.5,.5); f('sparkle',56.6); f('boing',58.2,.7); f('boing',59.2,.7)
f('brake',59.7); f('squeak',60.5); f('squeak',62); f('squeak',63,.7); f('boing',63.6,.4)
for k in range(3): f('stretch',64+k*.5,.8)
f('bell',66.5,1.6); f('giggle',67.4,1)
f('beep',68.2,.7); f('engine',69.5,.9); f('brake',71.6); f('squeak',71); f('thud',72.2,.8); f('squeak',73)
for t in (74,74.5,75): f('thud',t,1.2); f('squeak',t+.1,.6)
f('aww',76.6,1.1); f('aww',77.6,.8); f('sparkle',78.4); f('boing',79.4,.5); f('whoosh',80.6,1.3); f('whoosh',82.6,1.2)
for k in range(3): f('squeeze',84+k*.5,.8+.2*k)
f('pop',86,1.5); f('bigboing',86,.8); f('whoosh',86.4,1.2); f('giggle',87)
f('crickets',88,1); f('crickets',90,.8); f('squeak',89.3,.5); f('squeak',91,.5)
f('pop',92,1.5); f('clap',92); f('blower',92.6,1); f('sparkle',93); f('blower',93.3,.8)
f('sparkle',94.3); f('clap',95); f('pop',96.4,.5); f('pop',97.0,.5); f('pop',97.5,.5); f('whoosh',98.2); f('thud',99,.8); f('boing',99.6); f('squeak',100.4); f('boing',101,.7); f('bell',101.5,1.4)
for t in (106,106.5,107,107.5): f('clap',t,1)
f('stretch',110.2); f('bigboing',111,.5); f('stretch',112.2); f('bigboing',113,.5); f('stretch',114.2); f('bigboing',115,.5); f('squeeze',116.2); f('pop',117,.7)
f('whoosh',118.3); f('gulp',119,1.3); f('stretch',120.2,.8); f('stretch',121,.9); f('stretch',121.5,1); f('burp',122,1.6); f('sparkle',122.6); f('giggle',123,1.2); f('beep',124,.8); f('beep',124.5,.8); f('sparkle',125)
s.save(__file__.rsplit('/',1)[0]+'/build')
