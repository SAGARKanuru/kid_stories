import sys; sys.path.insert(0,__file__.rsplit('/',2)[0]+'/engine')
import numpy as np, song
from song import Song, SFX, slide, noise, _seq, tt
# new sounds: wet squelch, mud bubble, baby elephant trumpet, long shower
SFX['squelch']=lambda:_seq([(0,noise(.2,150,1400,16)*.8),(.02,slide(190,95,.16,9,.6)*.6),(.09,noise(.12,500,2600,30)*.35)])*.6
SFX['blub']=lambda:_seq([(0,slide(150,420,.11,6,.3)*.5),(.16,slide(180,520,.09,6,.3)*.4)])*.5
def _toot():
    t=tt(.75); f=np.interp(t,[0,.12,.5,.75],[430,760,820,560])*(1+.025*np.sin(2*np.pi*22*t)); p=2*np.pi*np.cumsum(f)/song.R
    return sum(np.sin(k*p)/k**1.15 for k in range(1,8))*np.minimum(t/.04,1)*np.minimum((.75-t)/.15,1)*.13
SFX['toot']=_toot
SFX['shower']=lambda:(lambda t:noise(1.9,1500,9000,.3)*np.minimum(t/.1,1)*np.minimum((1.9-t)/.4,1)*.2)(tt(1.9))
s=Song(bars=62,key=1,style='piano')
A=['C4 E4 G4 E4 F4 A4 G4','A4 A4 G4 E4 F4 E4 D4','E4 G4 B4 G4 A4 C5 A4','G4 F4 E4 D4 G4 D4 C4']; AC=[('C','F'),('F','G'),('Em','Am'),('G','C')]
K=['G4 G4 C5 B4 A4 G4 E4','F4 F4 A4 G4 F4 E4 D4','E4 F4 C5 G4 F4 E4 C4','D4 E4 F4 G4 A4 B4 C5']; KC=[('C','Am'),('F','G'),('C','F'),('G','C')]
P=['C5 C5 A4 A4 B4 G4 E4','F4 A4 F4 G4 E4 G4 D4','E4 E4 E4 G4 A4 A4 A4 C5','B4 G4 B4 A4 G4 F4 G4']; PC=[('Am','Em'),('F','G'),('Am','F'),('G','G')]
N=['C5 A4 G4 E4 F4 D4 E4','D4 E4 F4 G4 E4 D4 C4']; NC=[('F','C'),('G','C')]
R=['G4 C5 C5 B4 C5 A4 G4','A4 B4 C5 A4 G4 E4 G4','A4 A4 F4 G4 G4 E4 F4','E4 F4 G4 A4 B4 A4 C5']; RC=[('C','F'),('F','C'),('Dm','C'),('G','C')]
def put(b,ls,M,C,color=None):
    for i,l in enumerate(ls): s.sing(b+i,l,M[i],color); s.chords[b+i]=C[i]
put(2,["Some-one's com-ing, squish squish squash!",'Some-one real-ly needs a wash!','Mud-dy head and mud-dy toes!','Who is it? No-bod-y knows!'],A,AC)
CH=['Scrub scrub, bub-bles in the tub!',"Splish splash, who's un-der the mud?",'Scrub it high and scrub it low!','Is it some-one that we know?']
put(6,CH,K,KC); put(22,CH,K,KC)
NO=['No no no, that is not me!','Scrub some more and you will see!']
put(10,['Pop pop! Look, two great big ears!','Flap flap flap, from there to here!','Is it a mouse? A big, big mouse?',"That won't fit in-side my house!"],P,PC); put(14,NO,N,NC,'blue')
put(16,['Pop pop! Look, two big round feet!','Stomp stomp stomp, now that is neat!','Is it a bear? A big, big bear?','But there is no fuzz-y hair!'],P,PC); put(20,NO,N,NC,'blue')
put(26,['Pop pop! Look, a curl-y tail!','Wag wag wag, it tips the pail!','Is it a pig? A big, big pig?',"Pigs don't grow so ve-ry big!"],P,PC); put(30,NO,N,NC,'blue')
put(32,['Pop pop! Look, a long long nose!','On and on and on it goes!','Is it a snake? A long, long snake?','Give the wa-ter one more shake!'],P,PC)
s.line(36,[('Three!',0,[('C4',.8)]),('Two!',1,[('E4',.8)]),('One!',2,[('G4',.8)])]); s.chords[36]=('stop','stop')
s.line(37,[('SPLASH!',0,[('C5',1.6)])],'blue',big=True); s.chords[37]=('C','C')
put(38,["It's an el-e-phant! Hoo-ray!",'Came to splash with us to-day!','Flap your ears and stomp your feet!','Wave your nose and feel the beat!'],R,RC)
put(42,['But oh dear, now look at you!','You are mud-dy, mud-dy too!','Fill my trunk up, one two three!',"Here's a show-er, come to me!"],A,AC,'blue')
put(46,['Scrub scrub, bub-bles in the tub!','Splish splash, wash a-way the mud!','Scrub it high and scrub it low!','Now we shine from head to toe!'],K,KC)
put(50,['Flap your ears and stomp stomp stomp!','Swish your tail and jump jump jump!','Swing your trunk way up up up!','Big big bub-bles, pop pop pop!'],R,RC)
put(54,['All dry now, so soft and clean!',"Clean-est friends you've ev-er seen!",'Time to hug and say good-bye!',"Wait! What's that? Oh no, oh my!"],A,AC)
s.line(58,[('SPLAT!',0,[('C5',1.6)])],'orange',big=True); s.chords[58]=('stop','stop')
s.sing(59,'Oops! Here we go a-gain!','G4 A4 G4 F4 D4 E4'); s.chords[59]=('F','G')
s.line(60,[('Scrub',0,[('E4',.9)]),('scrub',1,[('D4',.9)]),('scrub!',2,[('C4',1.7)])]); s.chords[60:62]=[('C','C'),('C','stop')]
f=s.sfx
for t in (.1,.8,1.5,115,115.6): f('blub',t,1.1)
for t in (2,2.5,3,3.5,4,4.5,5,5.5,6,6.5): f('squelch',t,.7)
f('squeak',8.5); f('whoosh',11.4); f('splash',12.2,1.2)
for b in (6,22,46):
    for k in range(4): f('squeak',b*2+k*.5+2.25,.5,(-1)**k*.4)
    f('sparkle',b*2+7)
for b in (10,16,26,32): f('pop',b*2,.5); f('pop',b*2+.25,.5); f('pop',b*2+4,.25)
for b in (14,20,30): f('splash',b*2+2.8,.6); f('squelch',b*2+3.3,1.2); f('pop',b*2+1.5,.2)
for t in (22,22.25,22.5,102,102.2): f('whoosh',t)
for t in (34,34.25,34.5,80.5,80.75,101,101.25,101.5): f('stomp',t,.7)
f('whoosh',54); f('whoosh',54.5); f('thud',55.2); f('splash',55.3); f('bell',55.7,1); f('boing',59)
f('whoosh',66); f('whoosh',67); f('boing',67.4); f('sparkle',68.5); f('splash',71,.7)
for t in (72,72.5,73): f('blub',t+.1,1.2)
f('splash',74,1.5); f('toot',74.15,1.3); f('pop',74,.8); f('clap',74); f('toot',83,.8); f('squeak',86.3)
for t in (89,89.25,89.5): f('blub',t,1)
f('shower',90.2,1.5); f('shower',92.2,.8); f('toot',98.8,.7)
for t in (103,103.25,103.5): f('boing',t,.7)
for t in (107,107.25,107.5): f('pop',t,.5)
f('sparkle',108.5); f('sparkle',110.5); f('squeak',113); f('boing',115.4); f('squelch',116,2); f('splash',116,1.1); f('thud',116); f('toot',117.1,.9); f('sparkle',122)
for t in (120,120.5,121): f('squeak',t,.6)
s.save(__file__.rsplit('/',1)[0]+'/build')
