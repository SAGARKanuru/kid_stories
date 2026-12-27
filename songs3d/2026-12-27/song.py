import sys; sys.path.insert(0,__file__.rsplit('/',2)[0]+'/engine')
import numpy as np, song
from song import Song, SFX, slide, noise, _seq, tt
# new sounds: big sneeze, breath in, rain shower, howling wind, sad slide, flutter, giggle, wool pop
SFX['sneeze']=lambda:_seq([(0,noise(.5,900,9000,7)*.9),(0,slide(700,180,.22,6,.5)*.5),(.03,noise(.35,200,1200,10)*.6)])*.6
SFX['breath']=lambda:(lambda t:noise(.4,900,5000,.1)*(t/.4)**1.5*np.minimum((.4-t)/.05,1)*.22)(tt(.4))
SFX['rain']=lambda:(lambda t:noise(6.2,1800,9000,.05)*np.minimum(t/.3,1)*np.minimum((6.2-t)/1.2,1)*.09)(tt(6.2))
SFX['wind']=lambda:(lambda t:sum(noise(6.2,300*k,520*k,.05)*(.55+.45*np.sin(2*np.pi*(.4+.13*k)*t+k)) for k in (1,2,3))*np.minimum(t/.3,1)*np.minimum((6.2-t)/1.2,1)*.17)(tt(6.2))
SFX['aww']=lambda:_seq([(0,slide(520,430,.3,2,.4)*.25),(.32,slide(430,300,.6,2,.4)*.25)])
SFX['flutter']=lambda:_seq([(k*.055,noise(.04,1200,5000,60)*.35) for k in range(10)])
SFX['giggle']=lambda:_seq([(k*.13,slide(640+60*(k%2),840+40*(k%2),.09,8,.4)*.3) for k in range(5)])
SFX['slide']=lambda:slide(1100,320,.8,.6,.3)*.2
def _baa():
    t=tt(.6); p=2*np.pi*np.cumsum(330-60*t+14*np.sin(2*np.pi*9*t))/song.R
    return sum(np.sin(k*p)/k for k in range(1,9))*(.65+.35*np.sin(2*np.pi*9*t))*np.minimum(t/.03,1)*np.minimum((.6-t)/.1,1)*.13
SFX['baa']=_baa
_say=song.K.create
song.K.create=lambda x,**k:_say(x.replace('achoo','ah choo'),**k)   # said 'ah-choo', written 'achoo'
s=Song(bars=63,key=2,style='marimba')
A=['E4 G4 A4 G4 C5 A4 G4','F4 A4 G4 F4 E4 G4 D4','E4 G4 A4 G4 C5 B4 A4','F4 F4 A4 G4 B4 A4 G4']; AC=[('C','C'),('F','G'),('C','Am'),('F','G')]
K=['C5 C5 G4 A4 F4 G4 E4','D4 E4 F4 A4 G4 F4 D4','E4 E4 G4 G4 A4 A4 B4']; KC=[('C','C'),('Dm','G'),('Am','G')]
X=['A4 A4 G4 G4 C5 B4 A4','F4 A4 G4 E4 F4 E4 D4','E4 G4 B4 C5 A4 B4 C5']; XC=[('Am','F'),('F','G'),('G','C')]
S=['E4 F4 G4 E4 A4 G4 E4','D4 E4 F4 D4 G4 F4 D4','E4 F4 G4 A4 B4 A4 B4','C5 G4 A4 G4 A4 B4 C5']; SC=[('C','Am'),('Dm','G'),('Em','G'),('C','G')]
T=['A4 G4 A4 C5 B4 A4 E4','F4 E4 F4 A4 G4 E4 D4','E4 G4 G4 A4 G4 F4 A4','F4 A4 G4 B4 A4 B4 C5']; TC=[('Am','Em'),('F','G'),('C','F'),('G','C')]
N=['E4 E4 G4 G4 A4 F4 D4','F4 F4 A4 A4 B4 G4 E4','G4 A4 C5 B4 A4 F4 E4','D4 E4 F4 G4 A4 A4 B4']; NC=[('C','Dm'),('F','Em'),('C','F'),('Dm','G')]
D=['C5 C5 G4 E4 F4 G4 A4','B4 B4 G4 D4 E4 F4 G4','A4 A4 E4 G4 C5 C5 C5','F4 A4 G4 F4 E4 D4 C4']; DC=[('C','F'),('G','C'),('Am','C'),('F','C')]
def put(b,ls,M,C,color=None):
    for i,l in enumerate(ls): s.sing(b+i,l,M[i],color); s.chords[b+i]=C[i]
def ah(b): s.line(b,[('Ah,',0,[('G4',.7)]),('ah,',1,[('A4',.7)]),('AH...',2,[('B4',1.5)])],'white'); s.chords[b]=('G','stop')
def choo(b,c=('C','F')): s.line(b,[('ACHOO!',0,[('G4',.5),('C5',1.3)])],big=True); s.chords[b]=c
CH=["Lit-tle cloud, what's in-side you?",'What will come when you a-choo?','Tick-le, tick-le goes her nose!']
put(2,['Lit-tle cloud is float-ing by,','Soft and puf-fy in the sky!','Some-thing tick-les on her nose!','Hold your hats, for here it goes!'],A,AC)
for b in (6,14,26): put(b,CH,K,KC); ah(b+3); choo(b+4)
put(11,['Pit-ter pat-ter, rain rain rain!','Splash and splash all down the lane!',"Oh no, Pup-py! Wet a-gain!"],X,XC,'blue')
put(19,['Look, look! See the big wind blow!','Hats fly high and round they go!','Who has my hat? Oh no no!'],X,XC,'green')
put(22,['Look! A ba-by cloud down there!','White and puf-fy, curl-y hair!','Are you, are you a cloud too?',"No! I'm Sheep! How do you do?"],S,SC)
put(31,['Snow-flakes, snow-flakes, soft and white!','Roll a snow-man, what a sight!',"Wait! It's Pig-gy, wrapped up tight!"],X,XC,'#bfe6ff')
put(34,['Lit-tle cloud be-gins to cry,','Why do I keep sneez-ing, why?',"Don't be sad, we're here with you!",'We will find the tick-ler too!'],T,TC)
put(38,['Is it Pup-py? No no no!','Is it feath-ers? No no no!','Look up high and look down low!','Who is hid-ing? Do you know?'],N,NC)
s.line(42,[('PEEKABOO!',0,[('G4',.5),('E4',.5),('C5',1.2)])],'pink',big=True); s.chords[42]=('C','F')
put(43,["It's a ti-ny but-ter-fly!",'Snug in-side your fluff so high!','One more tick-le, oh my my!'],X,XC,'pink')
put(46,CH[:2]+['Ev-ery-one can sneeze it too!'],K,KC); ah(49); choo(50)
put(51,['Red and yel-low, green and blue!','Shin-ing rain-bow, just for you!','Down we slide now, woo hoo hoo!'],X,XC)
put(54,['Rain goes pit pat, tap your knees!','Wind goes whoosh, so sway like trees!','Snow falls slow, now freeze freeze freeze!','No more tick-les, no more sneeze!'],D,DC)
s.sing(58,"Look! The sheep is tick-ly too!",'A4 F4 G4 A4 G4 E4 G4'); s.chords[58]=('F','G'); ah(59); choo(60,('C','stop'))
s.line(61,[('Oops!',0,[('E4',.9)]),('Baa!',2,[('C4',1.4)])]); s.chords[61:63]=[('stop','F'),('G','C')]
f=s.sfx
f('sparkle',.3); f('whoosh',.8); f('boing',2.2,.5); f('flutter',5.6,.6); f('squeak',8.8,.6); f('flutter',9,.8)
for b in (6,14,26,46,56): 
    if b<56: f('flutter',b*2+4.2,.8); f('squeak',b*2+5,.5)
for b in (9,17,29,49,59):
    for k in range(3): f('breath',b*2+k*.5+.3,.7+.3*k)
for b in (10,18,30,50,60): f('sneeze',b*2,1.3); f('thud',b*2,.7)
f('rain',20.3,1.5); 
for t in (22.5,23,23.5,24,24.5,25,25.5): f('splash',t,.45)
f('boing',22.3,.6)
for k in range(6): f('squelch' if 'squelch' in SFX else 'splash',26.2+k*.22,.5,(-1)**k*.5)
f('squeak',27.5)
f('wind',36.3,1.6); f('whoosh',38.5); f('whoosh',40); f('whoosh',40.7); f('whoosh',41.4); f('boing',42,.7); f('boing',42.3,.7); f('boing',42.6,.7); f('squeak',43.2)
f('boing',44.1,.8); f('sparkle',46); f('squeak',48.4); f('baa',50.05,1.2); f('boing',50.6)
f('sparkle',60.3); f('sparkle',62); f('whoosh',62.6); f('whoosh',63.3); f('thud',64,.8); f('thud',64.7,.7); f('thud',65.4,.6); f('bell',65.5,.6); f('boing',66.2); f('pop',66.8,1); f('squeak',67.4)
f('aww',68.2,1.1); f('aww',70.3,.9); f('sparkle',73); f('sparkle',75,.7)
f('boing',76.1); f('squeak',77); f('squeak',77.5); f('whoosh',78); f('boing',79,.6); f('boing',79.5,.6); f('boing',80); f('whoosh',81); f('flutter',82.2); f('flutter',83.2,1.2); f('boing',83.2,.5)
f('pop',84,1.2); f('sparkle',84.5); f('flutter',86); f('flutter',87); f('sparkle',88); f('flutter',89); f('squeak',90.5); f('giggle',91.1)
f('sparkle',100.2,1.3); f('sparkle',101); f('sparkle',102.4); f('whoosh',104.1); f('whoosh',104.5); f('whoosh',104.9); f('boing',105.6)
f('slide',106.1); f('slide',106.6); f('slide',107.1); f('thud',107,.6); f('thud',107.5,.6); f('thud',107.9,.6)
for t in (108.5,109,109.5): f('clap',t,.8)
f('whoosh',110.5); f('whoosh',111.5); f('bell',113,.8); f('bell',113.5,.8); f('bell',114); f('pop',115.5,.5)
f('squeak',116.6); f('squeak',117.2); f('pop',120.05,1); f('boing',121); f('baa',123.05,.8); f('giggle',124.1,1.2); f('giggle',124.9,1); f('sparkle',125)
s.save(__file__.rsplit('/',1)[0]+'/build')
