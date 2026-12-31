import sys; sys.path.insert(0,__file__.rsplit('/',2)[0]+'/engine')
import numpy as np, song
from song import Song, SFX, slide, noise, _seq, tt, glock, hz
# new sounds: tummy rumble, crunch, munch, popcorn pop, squelch, splat, burp, moo, meow, tweet, slurp, giggle, gulp, boing-up
def _rum(d):
    t=tt(d); f=62+22*np.sin(2*np.pi*1.7*t)+10*np.sin(2*np.pi*5.3*t); p=2*np.pi*np.cumsum(f)/song.R; am=.35+.65*np.clip(np.sin(2*np.pi*(9*t+1.5*np.sin(2*np.pi*1.1*t))),0,1); y=(np.sin(p)+.7*np.sin(2*p)+.5*np.sin(3*p)+.35*np.sin(5*p))*am+noise(d,90,420,0)*.5*am
    return y*np.sin(np.pi*np.clip(t/d,0,1))**.5*.33
SFX['rumble']=lambda:_rum(1.25)
SFX['crunch']=lambda:_seq([(k*.028,noise(.05,900,9000,75)*(1-k*.12)) for k in range(6)]+[(0,slide(300,140,.08,20,.4)*.3)])*.6
SFX['munch']=lambda:_seq([(k*.05,noise(.09,400,3500,40)) for k in range(3)])*.55
SFX['puff']=lambda:_seq([(0,slide(420,1300,.055,8,.3)*.5),(.01,noise(.06,1500,9000,55)*.4)])
SFX['squish']=lambda:(lambda t:(slide(180,620,.5,1,.6)*.18+noise(.5,300,2600,0)*.22*(.5+.5*np.sin(2*np.pi*19*t)))*np.sin(np.pi*t/.5)**.6)(tt(.5))
SFX['splat']=lambda:_seq([(0,noise(.3,150,2600,13)*.75),(0,slide(300,70,.22,9,.5)*.6),(.12,noise(.25,500,4500,14)*.3),(.26,slide(700,380,.06,8)*.16),(.4,slide(820,430,.06,8)*.12)])
def _burp():
    d=.95; t=tt(d); f=np.interp(t,[0,.12,.5,.95],[95,150,120,70])*(1+.05*np.sin(2*np.pi*27*t)); p=np.cumsum(f)/song.R%1; y=np.tanh(3*(np.exp(-p*7)-.14)); y=song.ss.sosfilt(song.ss.butter(2,[180,1500],'band',fs=song.R,output='sos'),y); return y*np.minimum(t/.03,1)*np.minimum((d-t)/.15,1)*.95
SFX['burp']=_burp
def _moo():
    d=1.2; t=tt(d); f=np.interp(t,[0,.2,.8,1.2],[150,205,195,140]); p=2*np.pi*np.cumsum(f)/song.R; o=np.interp(t,[0,.3,1.2],[.1,1,.5]); return sum(np.sin(k*p)*a*(o if k>2 else 1) for k,a in ((1,.6),(2,.8),(3,.6),(4,.35),(5,.2)))*np.minimum(t/.08,1)*np.minimum((d-t)/.2,1)*.2
SFX['moo']=_moo
SFX['meow']=lambda:_seq([(0,slide(620,1050,.2,1,.6)*.25),(.2,slide(1050,520,.38,3,.6)*.25)])
SFX['tweet']=lambda:_seq([(k*.25,slide(2500,3500,.09,4,.05)*.16) for k in range(3)]+[(k*.25+.1,slide(3500,2700,.07,4,.05)*.13) for k in range(3)])
SFX['lick']=lambda:slide(330,980,.2,2,.5)*.24
SFX['tee']=lambda:_seq([(k*.125,slide(640+90*(k%2),850+80*(k%2),.085,8,.5)*.3) for k in range(8)])
SFX['gulp']=lambda:_seq([(0,slide(420,170,.11,4,.4)*.4),(.11,slide(170,330,.07,6,.4)*.3)])
SFX['gasp']=lambda:noise(.38,900,6000,0)*np.sin(np.pi*tt(.38)/.38)**1.5*.24
SFX['shake']=lambda:_seq([(k*.09,noise(.05,3000,9000,50)*.25) for k in range(5)])
SFX['up']=lambda:slide(250,1250,.55,.4,.3)*.2
s=Song(bars=62,key=3,style='ukulele')
f=s.sfx
def put(b,ls,M,C,color=None):
    for i,l in enumerate(ls): s.sing(b+i,l,M[i],color); s.chords[b+i]=C[i]
def big(b,w,ns,c=('C','F'),at=0): s.line(b,[(w,at,ns)],big=True); s.chords[b]=c
def free(b,ws,c,color=None): s.line(b,ws,color); s.chords[b]=c
K=['G4 A4 C5 G4 E4 F4 G4','A4 A4 G4 F4 D4 E4 F4','E4 G4 C5 B4 G4 A4 B4','C5 B4 A4 F4 G4 D4 C4']; KC=[('C','C'),('F','Dm'),('C','Em'),('F','C')]
V=['E4 E4 G4 E4 A4 G4 E4','F4 F4 A4 G4 F4 E4 D4','E4 E4 G4 E4 C5 B4 A4','G4 F4 E4 D4 F4 E4 C4']; VC=[('C','Am'),('F','G'),('C','Am'),('G','C')]
O=['C5 G4 A4 F4 G4 E4 F4','D4 F4 A4 G4 F4 A4 G4']; OC=[('C','F'),('Dm','G')]
Y=['G4 G4 C5 A4 B4 A4 G4','A4 F4 G4 E4 F4 D4 C4']; YC=[('C','G'),('F','C')]
CH=['Just one bite, one lit-tle bite!','You might like it! Yes, you might!','Chew chew chew and count to three!','What new col-or will you be?']
s.chords[0:2]=[('stop','C'),('Am','G')]
put(2,['Rum-ble, rum-ble! What was that?','Was it Cow or was it Cat?','Rum-ble, rum-ble! Look and see!','Lit-tle Fluff says: it was me!'],V,VC)
put(6,["Here's a car-rot, crunch-y, sweet!","Come on, Fluff, it's time to eat!"],O,OC,'orange')
s.line(8,[('No!',0,[('C5',.8)]),('No!',1,[('A4',.8)]),('No!',2,[('F4',1.3)])],big=True); s.chords[8]=('F','stop')
s.sing(9,'Fluff says no, from head to toe!','G4 F4 E4 G4 F4 D4 C4'); s.chords[9]=('G','C')
put(10,CH,K,KC)
free(14,[('Crunch!',0,[('G4',.8)]),('Crunch!',1,[('A4',.8)]),('Crunch!',2,[('B4',1.2)])],('G','stop'),'orange')
free(15,[('One!',0,[('G4',.8)]),('Two!',1,[('A4',.8)]),('Three!',2,[('B4',1.3)])],('stop','stop'))
big(16,'ORANGE!',[('C5',.7),('G4',1.4)])
put(17,['I am or-ange! Look at me!','Hop-ping high and run-ning free!'],Y,YC,'orange')
put(19,["Here's some broc-co-li, so green!","Small-est tree you've ev-er seen!"],O,OC,'green')
s.sing(21,'No, no, no... well, may-be so!','A4 F4 D4 E4 F4 G4 A4'); s.chords[21]=('Dm','F')
s.sing(22,'Munch, munch! One, two, three!','G4 G4 G4 A4 B4','green'); s.chords[22]=('G','stop')
big(23,'GREEN!',[('C5',1.8)])
put(24,["There's a tree on top of me!"],Y[1:],YC[1:],'green')
put(25,['Lit-tle bird sings: tweet, tweet, tweet!','What a com-fy, leaf-y seat!'],['E4 G4 A4 B4 C5 A4 C5','A4 G4 F4 E4 F4 D4 C4'],[('Am','C'),('F','C')],'green')
put(27,['Here is corn, so yel-low bright!','Go on, Fluff, just one more bite!'],O,OC,'yellow')
s.sing(29,'Nib-ble, nib-ble! One, two, three!','G4 E4 G4 E4 G4 A4 B4','yellow'); s.chords[29]=('G','stop')
free(30,[('Pop!',0,[('C4',.6)]),('Pop!',1,[('E4',.6)]),('Pop!',2,[('G4',.6)]),('Pop!',3,[('B4',.6)])],('stop','stop'),'yellow')
big(31,'POPCORN!',[('C5',.8),('C5',1.2)])
put(32,['Yel-low Fluff has pop-corn hair!','Pop-corn, pop-corn, ev-ery-where!'],Y,YC,'yellow')
put(34,CH,K,KC)
put(38,['Red to-ma-to, round and fat!','Care-ful, care-ful! Watch out, Cat!'],O,[('C','F'),('Dm','stop')],'red')
big(40,'SPLAT!',[('C5',1.2)],('stop','C'))
put(41,['Red on Cow and red on Cat!','Fluff goes hee hee, look at that!','Then he licks it! One, two, three!'],[V[2],V[1],'E4 G4 E4 G4 G4 A4 B4'],[('Am','C'),('F','G'),('G','stop')],'red')
big(44,'RED!',[('C5',1.8)])
put(45,['Or-ange, green and yel-low, red!','Can I try them all? he said!'],['C5 G4 A4 E4 F4 A4 G4','E4 F4 G4 A4 B4 A4 B4'],[('C','F'),('Am','G')])
s.sing(47,'Munch, crunch, nib-ble, gulp and slurp!','E4 E4 F4 F4 G4 A4 B4'); s.chords[47]=('G','stop')
big(48,'BURP!',[('C4',1.3)],('stop','stop'),1)
put(49,["Oops! Ex-cuse me! Look at me!","Rain-bow, rain-bow! One, two, three!"],['C5 A4 G4 E4 F4 A4 G4',Y[1]],[('C','G'),('F','C')])
put(51,['Your turn, Cow! Come, try it now!','No, no, no! says sil-ly Cow!'],['G4 A4 B4 G4 A4 B4 C5','A4 F4 D4 E4 F4 E4 D4'],[('G','C'),('F','G')])
put(53,CH[:3]+['What new col-or will she be?'],K,KC)
big(57,'MOO!',[('C5',1.8)])
put(58,['Rum-ble, rum-ble! Who, who, who?','Is that rum-ble sound from you?'],V[2:],[('C','Am'),('G','stop')])
s.chords[60:62]=[('C','F'),('G','C')]
# effects (seconds)
for t in (.08,2.0,8.0,10.1): f('rumble',t,1.0)
f('gasp',1.2); f('squeak',4.9); f('squeak',6.6); f('pop',10.0,.4); f('whoosh',9.8)
f('sparkle',12.1); f('gasp',14.6); 
for k in range(6): f('shake',16+k*.33,.7,(-1)**k*.3)
f('stomp',19.5,.8); f('stomp',19.0,.6); f('boing',20.0); f('boing',22.0); f('sparkle',26.6,.7)
for t in (28,28.5,29): f('crunch',t)
f('gulp',29.7); f('up',31.35); f('pop',32.0); f('whoosh',34.6); 
for t in (36,36.5,37,37.5): f('boing',t,.8)
f('sparkle',38.1); f('chirp',40.5); f('squeak',43.2)
for t in (44,44.25,44.5): f('munch',t)
f('up',45.4); f('pop',46.0); f('boing',48.0); f('tweet',51.0); f('boing',52.0); f('boing',53.0); f('chirp',53.4)
f('sparkle',54.1); 
for t in (58,58.25,58.5,58.75): f('munch',t,.9)
for i,t in enumerate((60,60.5,61,61.5)): f('puff',t,1.3,(-1)**i*.4)
f('chirp',60.1); f('pop',62.0)
for i in range(16): f('puff',62.05+i*.11+(i%3)*.03,.55,((i*7)%5-2)/3)
for i in range(7): f('puff',66.1+i*.25,.35,((i*7)%5-2)/3)
f('boing',68.0); f('boing',70.0); f('sparkle',74.6,.7)
f('sparkle',76.1); f('squish',78.0,.9); f('squish',78.9,1.2); f('up',79.4,.8); f('splat',80.0,1.4); f('splat',80.35,.5,-.4); f('meow',81.2); f('squeak',82.6); f('squeak',83.6)
f('tee',84.4); f('lick',86.1); f('lick',86.6); f('gulp',87.0); f('pop',88.0)
for t in (90,90.5,91,91.5): f('puff',t,1.2)
f('whoosh',92.2); f('gasp',93.4)
for t in (94,94.25): f('munch',t)
for t in (94.5,94.75): f('crunch',t,.8)
f('munch',95.0); f('gulp',95.55); f('rumble',95.3,.8); f('burp',96.5,1.5); f('whoosh',96.6,1.4); f('pop',97.2,.8); f('squeak',98.1); f('sparkle',100.2)
f('sparkle',102.1); 
for k in range(5): f('shake',104+k*.33,.7,(-1)**k*.3)
f('boing',106.0); f('boing',108.0); f('crunch',110.0); f('crunch',110.5); f('crunch',111); f('sparkle',112.6,.7); f('up',113.4); f('pop',114.0); f('moo',114.05,1.5)
f('rumble',116.0,1.1); f('gasp',117.2); f('pop',119.5,.5); f('sparkle',120.0); f('meow',120.6,.8); f('moo',121.2,.8); f('chirp',122.0); f('rumble',122.6,1.2)
s.save(__file__.rsplit('/',1)[0]+'/build')
