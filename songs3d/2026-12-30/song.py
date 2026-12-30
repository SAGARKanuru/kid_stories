import sys; sys.path.insert(0,__file__.rsplit('/',2)[0]+'/engine')
import numpy as np, song
from song import Song, SFX, slide, noise, _seq, tt, glock, hz
# new sounds: tick, tock, big clock bong, slurp, hiccup, ding-dong laugh, feather tickle, firework whistle and boom, crickets, giggle, gasp, sad slide
SFX['tick']=lambda:_seq([(0,slide(2100,1500,.035,40,.4)*.5),(0,noise(.03,2000,9000,120)*.35)])
SFX['tock']=lambda:_seq([(0,slide(1300,900,.045,35,.4)*.55),(0,noise(.03,1200,6000,120)*.3)])
SFX['bong']=lambda:(lambda t:sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in ((196,.5,1.6),(392,.5,2.2),(470,.3,3),(588,.25,3.5),(1050,.12,6)))*np.minimum(t/.004,1)*.38)(tt(1.9))
SFX['slurp']=lambda:(lambda t:(noise(1.2,500,3800,0)*(.45+.55*np.clip(np.sin(2*np.pi*(17*t+5*t*t)),0,1))*.34+slide(260,900,1.2,0,.6)*(.5+.5*np.sin(2*np.pi*31*t))*.10)*np.minimum(t/.08,1)*np.minimum((1.2-t)/.05,1))(tt(1.2))
SFX['hic']=lambda:_seq([(0,slide(420,1150,.09,2,.5)*.42),(.09,slide(1150,700,.05,6,.4)*.25)])
SFX['tee']=lambda:_seq([(k*.12,slide(560+90*(k%2),760+90*(k%2),.085,8,.5)*.34) for k in range(7)])
SFX['ding']=lambda:_seq([(0,glock(988,1.3)*.3),(.5,glock(784,1.3)*.3)])
SFX['fly']=lambda:slide(700,2600,.6,.5,.1)*.085
SFX['boom']=lambda:_seq([(0,slide(170,45,.4,7,.4)*.6),(0,noise(.5,120,1800,9)*.42),(.12,noise(.9,3500,12000,4)*.12*(.4+.6*(np.sin(2*np.pi*23*tt(.9))>0)))])
SFX['crickets']=lambda:_seq([(k*.5+j*.05,slide(4200,4300,.03,5,0)*.12) for k in range(3) for j in range(3)])
SFX['giggle']=lambda:_seq([(k*.13,slide(760+60*(k%2),960+40*(k%2),.09,8,.4)*.3) for k in range(5)])
SFX['gasp']=lambda:noise(.38,900,6000,0)*np.sin(np.pi*tt(.38)/.38)**1.5*.24
SFX['sad']=lambda:_seq([(0,slide(500,430,.35,2,.4)*.22),(.38,slide(440,290,.7,2,.4)*.22)])
SFX['flop']=lambda:slide(620,170,.3,4,.4)*.3
s=Song(bars=62,key=2,style='piano')
A=['C4 E4 D4 F4 E4 G4 G4','A4 G4 E4 F4 G4 E4 D4','C4 E4 D4 F4 E4 G4 A4','C5 A4 F4 G4 E4 D4 C4']; AC=[('C','Dm'),('F','G'),('C','Am'),('F','C')]
K=['G4 C5 G4 E4 F4 G4 E4','F4 A4 F4 D4 E4 F4 D4','E4 E4 G4 G4 C5 C5 A4','A4 B4 G4 A4 B4 G4 C5']; KC=[('C','Am'),('Dm','G'),('C','F'),('G','C')]
X=['E4 A4 G4 E4 F4 E4 D4','D4 F4 E4 G4 A4 G4 B4']; XC=[('Am','Dm'),('Dm','G')]
D=['A4 A4 G4 E4 F4 E4 D4','F4 F4 E4 C4 D4 E4 D4','E4 G4 F4 E4 D4 C4 A3','D4 E4 F4 G4 A4 A4 B4']; DC=[('Am','Dm'),('F','G'),('Am','F'),('Dm','G')]
L=['E4 G4 C5 B4 A4 G4 A4','F4 A4 G4 E4 F4 E4 D4','E4 G4 C5 B4 A4 B4 C5','A4 G4 F4 E4 F4 D4 C4']; LC=[('C','F'),('F','G'),('C','Am'),('Dm','C')]
def put(b,ls,M,C,color=None):
    for i,l in enumerate(ls): s.sing(b+i,l,M[i],color); s.chords[b+i]=C[i]
def big(b,w,ns,c=('C','F')): s.line(b,[(w,0,ns)],big=True); s.chords[b]=c
def nums(b,ws,ns,c): s.line(b,[(w,k,[(n,.45)]*2 if w=='Seven!' else [(n,.85)]) for k,(w,n) in enumerate(zip(ws.split(),ns.split()))],'#ffd21f'); s.chords[b]=c
CH=['Where, oh where is Num-ber One?',"We can't start with-out our One!",'Look up high and look down low!','Come on, One, it\'s time to go!']
s.chords[0:2]=[('C','F'),('Dm','G')]
put(2,['Tick tock, tick tock, hear the clock!','Num-bers dance a-round the block!','Hur-ry, hur-ry, find your place!','New Year smile on ev-ery face!'],A,AC)
nums(6,'Ten! Nine! Eight! Seven!','C5 B4 A4 G4',('C','F')); nums(7,'Six! Five! Four! Three!','A4 G4 F4 E4',('F','C'))
s.line(8,[('Two!',0,[('D4',1.2)]),('One?',2,[('E4',1.4)])],'#ff9ccb'); s.chords[8]=('G','stop')
s.line(9,[('Uh',2,[('G4',.6)]),('oh!',2.75,[('E4',1.0)])],'white'); s.chords[9]=('stop','stop')
put(10,CH,K,KC)
put(14,['Thin and strip-y, stand-ing up!','Is that One, in-side the cup?'],X,XC,'#7fe3ff'); big(16,'SLURP!',[('C5',1.0)],('stop','C')); s.sing(17,'It\'s a straw! He drank it up!',"C5 A4 A4 G4 F4 D4 C4",'#7fe3ff'); s.chords[17]=('F','C')
put(18,['Long and thin, be-hind the tree!','Is that One? Come out and see!'],X,XC,'orange'); big(20,'HELLO!',[('G4',.6),('C5',1.6)]); s.sing(21,"That's my leg! Oh, sil-ly me!","C5 A4 A4 G4 F4 D4 C4",'orange'); s.chords[21]=('F','C')
put(22,CH,K,KC)
put(26,["Look up there! It's on the clock!","That's my hand! says Mis-ter Tock."],X,XC,'yellow')
s.sing(28,'Tick-le, tick-le, tick-le, tee!','E4 G4 E4 G4 E4 G4 C5','yellow'); s.chords[28]=('C','stop')
s.line(29,[('Ding!',0,[('C5',.8)]),('Dong!',1,[('G4',.8)]),('Hee',2,[('E4',.45)]),('hee',2.5,[('G4',.45)]),('hee!',3,[('C5',.8)])],'yellow'); s.chords[29]=('stop','C')
put(30,['Al-most mid-night! Where is One?',"With-out One, it can't be done.",'Bun-ny cries. Her ears go flop.','But one ear stays up on top!'],D,DC,'#ff9ccb')
s.line(34,[('One',0,[('C4',.45)]),('ear,',.5,[('E4',.45)]),('two',1,[('E4',.45)]),('ears,',1.5,[('G4',.45)]),('three',2.5,[('B4',.9)]),('ears?',3.5,[('C5',.48)])],'#ff9ccb'); s.chords[34]=('C','stop')
big(35,'THREE?!',[('G4',1.5)],('stop','stop'))
s.sing(36,"Bun-nies don't have three! Oh no!",'E4 F4 G4 G4 A4 A4 B4','#ff9ccb'); s.chords[36]=('F','G')
s.line(37,[("IT'S",0,[('G4',.8)]),('ONE!',1,[('C5',1.8)])],'#ff9ccb',big=True); s.chords[37]=('C','F')
put(38,["I'm so small, said lit-tle One.","I come last. I'm not much fun.",'One big moon and one big sun!',"There's just one you, Num-ber One!"],L,LC,'#ffb9dc')
put(42,["Hold my hand! It's time! Let's go!",'Ev-ery-one now, nice and slow!'],['G4 G4 E4 F4 G4 A4 G4','A4 A4 A4 G4 A4 B4 B4'],[('C','F'),('F','G')])
nums(44,'Ten! Nine! Eight! Seven!','C5 B4 A4 G4',('C','F')); nums(45,'Six! Five! Four! Three!','A4 G4 F4 E4',('F','G'))
s.line(46,[('Two!',0,[('G4',1.2)]),('ONE!',2,[('C5',1.8)])],'#ff9ccb',big=True); s.chords[46]=('G','stop')
s.line(47,[('Happy',0,[('G4',.5),('G4',.45)]),('New',1,[('B4',.9)]),('Year!',2,[('C5',1.8)])],'yellow'); s.chords[47]=('C','C')
put(48,['Hap-py New Year, Num-ber One!','Now the fun has just be-gun!','Look up high and look down low!','See the spar-kles, watch them glow!'],K,KC)
def move(b,ws,c): s.line(b,ws,'white'); s.chords[b]=c
move(52,[('One',0,[('C4',.8)]),('big',1,[('E4',.8)]),('clap!',2,[('G4',.8)])],('C','stop'))
move(53,[('Two',0,[('D4',.8)]),('big',1,[('F4',.8)]),('stomps!',2,[('A4',.8)])],('Dm','stop'))
move(54,[('Three',0,[('E4',.8)]),('big',1,[('G4',.8)]),('jumps!',2,[('B4',.8)])],('Em','stop'))
s.sing(55,'Spin a-round and wave hel-lo!','C5 A4 F4 G4 A4 B4 C5','white'); s.chords[55]=('F','G')
s.sing(56,"Let's all count a-gain! Let's go!",'G4 C5 G4 E4 F4 G4 E4'); s.chords[56]=('C','Am')
s.line(57,[('Five!',0,[('G4',.85)]),('Four!',1,[('F4',.85)]),('Three!',2,[('E4',.85)])],'#ffd21f'); s.chords[57]=('F','stop')
s.line(58,[("WHERE'S",.5,[('G4',.8)]),('TWO?!',1.5,[('C5',1.8)])],'orange',big=True); s.chords[58]=('stop','stop')
s.chords[59]=('stop','C'); s.line(59,[('Hee',2,[('E4',.45)]),('hee',2.5,[('G4',.45)]),('hee!',3,[('C5',.8)])],'orange')
s.sing(60,'Hap-py New Year, ev-ery-one!','A4 A4 B4 G4 A4 B4 C5'); s.chords[60]=('F','G'); s.chords[61]=('C','stop')
f=s.sfx
f('bong',.05,1.1); f('sparkle',1,.8); f('bong',2,.9); f('boing',2.6,.4); f('boing',3.1,.4); f('sparkle',3.5,.5)
for b in (2,3,4): 
    for k in range(4): f('tick' if k%2==0 else 'tock',b*2+k*.5,.6)
f('boing',7,.4); f('boing',7.5,.4); f('squeak',9.0,.6); f('squeak',10.2,.7); f('squeak',10.7,.7); f('squeak',11.2,.6); f('squeak',11.6,.5)
for b in (6,44):
    for k in range(8): f('pop',b*2+k*.5,.22)
f('pop',16,.6); f('bell',17,.8); f('gasp',17.7,.8); f('crickets',18,1.2); f('tick',18,.6); f('tock',18.5,.6)
for b in (10,22): f('whoosh',b*2+4,.9); f('whoosh',b*2+5,.9); f('boing',b*2+7,.5); f('squeak',b*2+1.5,.4)
f('squeak',28.3,.4); f('squeak',28.8,.4); f('squeak',29.3,.4); f('gasp',31.4,.7); f('slurp',32.45,1.6); f('pop',33.65,.5); f('hic',35.4,1.3); f('hic',35.8,.9)
f('squeak',36.3,.4); f('squeak',36.8,.4); f('squeak',37.3,.4); f('gasp',39.4,.7); f('pop',40,1.1); f('boing',40.1,.8); f('whoosh',41,1); f('squeak',42.6,.7); f('squeak',43,.7); f('boing',43.5,.7)
f('sparkle',52.4,.7); f('tock',53.4,.8); f('boing',54.2,.6); f('squeak',55.4,.4)
for k in range(4): f('squeak',56+k*.5,.45)
f('tee',57.0,.8); f('ding',58,1.5); f('tee',59,1.1); f('boing',58,.5); f('boing',58.5,.5); f('bong',60,.9)
f('tick',61,.7); f('tock',61.5,.7); f('sad',62.8,1); f('sad',64.6,.9); f('flop',65.4,1.2); f('flop',65.75,1.1); f('boing',67,1); f('bell',68.2,.9); f('bell',69,1); f('gasp',69.75,.8); f('bigone' if 0 else 'boing',70,.9); f('gasp',70.9,1.2); f('crickets',71,.5)
f('squeak',72.5,.6); f('squeak',73.5,.6); f('pop',74,1.4); f('boing',74.1,.8); f('sparkle',75,1); f('giggle',75.3,.7)
f('sad',77,.6); f('sparkle',80,.9); f('sparkle',81,.9); f('clap',82.5,.4); f('squeak',83.2,.5); f('sparkle',83.4,.7)
f('boing',84.5,.5); f('boing',85.5,.5); f('tick',86,.7); f('tock',86.5,.7); f('tick',87,.8); f('tock',87.5,.8)
f('pop',92,.3); f('gasp',92.5,.9); f('pop',93,.8); f('fly',93.4,.9); f('bong',94,.7)
for t,g in ((94,.7),(95.4,1.1),(96.5,.7),(97.5,.7),(98.5,.6),(99.5,.7),(101,.6),(102,.7),(103,.8),(103.5,.6)): f('boom',t,g); 
for t in (95.9,97.9,100.4,102.4): f('fly',t,.7)
f('sparkle',94.5,1); f('sparkle',96,.6); f('whoosh',100,.8); f('whoosh',101,.8)
f('clap',105.5,2.6); f('stomp',107.25,1.7); f('stomp',107.7,1.7); f('boing',109.1,1); f('boing',109.4,1); f('boing',109.7,1.1); f('whoosh',110.2,1.2); f('whoosh',111,.8); f('sparkle',111.5,.7)
for t in (114,114.5,115): f('pop',t,.6)
f('gasp',115.6,1); f('crickets',116.2,.6); f('squeak',118.2,.7); f('boing',118.6,.8); f('giggle',119,1); f('boom',120,.3); f('boom',121,.25); f('boom',122,1.2); f('bong',122,1.2); f('sparkle',122.3,1); f('giggle',122.8,.8)
s.save(__file__.rsplit('/',1)[0]+'/build')
