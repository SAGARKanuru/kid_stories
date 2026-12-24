import sys; sys.path.insert(0,__file__.rsplit('/',2)[0]+'/engine')
from song import Song
s=Song(bars=62,key=2,style='marimba')
# verse tune, refrain tune, chorus tune: all new for this song
V=['G4 E4 C4 E4 G4 A4 G4','A4 F4 D4 F4 A4 B4 A4','C5 B4 A4 G4 A4 F4 D4','G4 E4 D4 G4 E4 D4 C4']; VC=[('C','C'),('Dm','Dm'),('Am','Dm'),('G','C')]
K=['C5 A4 F4 A4 G4 E4 G4','A4 G4 E4 G4 F4 D4 F4','G4 A4 B4 G4 A4 B4 C5','C5 A4 G4 E4 F4 D4 C4']; KC=[('F','C'),('Am','Dm'),('G','G'),('F','C')]
Q=['E4 E4 G4 E4 A4 A4 G4','C5 C5 A4 A4 G4 F4 E4']; QC=[('Am','C'),('F','C')]
D=['C5 A4 B4 G4 A4 F4 G4','E4 F4 G4 E4 F4 G4 A4','C5 A4 B4 G4 A4 F4 E4','D4 E4 F4 D4 G4 A4 G4']; DC=[('Am','F'),('C','F'),('Am','F'),('Dm','G')]
def put(b,ls,M,C,color=None):
    for i,l in enumerate(ls): s.sing(b+i,l,M[i%len(M)],color); s.chords[b+i]=C[i%len(C)]
put(2,['Lit-tle tree is cold and bare!','Not one pret-ty thing to wear!','Come on, friends, what can we do?','We will make you shine like new!'],V,VC)
verses=[('yellow',6,['One gold bell goes ding ding ding!','Hang it up and hear it ring!','Lit-tle deer jumps way up high!','Ding dong ding, up in the sky!']),
 ('red',12,['Two red balls go round and round!','Roll-ing, roll-ing on the ground!','Lit-tle fox says, catch them, tree!','Up they go now, one, two, whee!']),
 ('blue',22,['Three blue mit-tens, soft and warm!','Keep you co-zy in the storm!','Lit-tle pen-guin slides on through!','Look at all that love-ly blue!']),
 ('pink',28,['Four pink bows, so soft and sweet!','Lit-tle bun-ny taps her feet!','Hop hop hop, a-round we go!','Four pink bows all in a row!'])]
for c,b,ls in verses:
    put(b,ls,V,VC,c)
    s.sing(b+4,'Shake shake, lit-tle tree!','C5 A4 G4 E4 G4','green'); s.sing(b+5,'Hee hee hee, you tic-kle me!','E4 G4 E4 G4 A4 B4 C5','green'); s.chords[b+4:b+6]=[('F','C'),('G','C')]
    t=(b+4)*2
    for k in range(4): s.sfx('boing',t+k*.5,.8,(-1)**k*.4)
    s.sfx('whoosh',t+.9); s.sfx('thud',t+2.0)
put(18,['Shake shake, lit-tle Christ-mas tree!','Shake your snow all o-ver me!','Red and gold and pink and blue!','We will dress you up, woo hoo!'],K,KC)
put(34,['Bell and balls and mit-tens too!','But the top needs some-thing new!'],V[:2],VC[:1]+[('Dm','G')])
put(36,['Put a car-rot up on top!','No no no, it goes plop plop!','Put a smel-ly sock on, too!','No no no, a-choo, a-choo!'],Q,QC,'orange')
put(40,["Look up high, it's night-time now!","Some-one's shi-ning! Oh my, wow!",'Down she falls with one big whee!','Lit-tle star lands next to me!'],D,DC,'yellow')
put(44,['Lit-tle star, please jump up high!','You can light the win-ter sky!'],V[:2],[('C','C'),('F','G')],'yellow')
s.line(46,[('Three!',0,[('C4',.8)]),('Two!',1,[('E4',.8)]),('One!',2,[('G4',.8)])]); s.chords[46]=('stop','stop')
s.line(47,[('SHINE!',0,[('C5',1.6)])],'yellow',big=True); s.chords[47]=('C','C')
put(48,['Shine shine, lit-tle Christ-mas tree!','Shine your light on you and me!','Red and gold and pink and blue!','All your friends are danc-ing too!'],K,KC)
put(52,['Ding ding ding goes lit-tle deer!','Fox and bun-ny dance right here!','Pen-guin slides and star shines bright!','Hap-py, hap-py snow-y night!'],V,VC)
put(56,['Mer-ry Christ-mas, lit-tle tree!','Mer-ry Christ-mas, you and me!','Close your eyes and sleep now, too!','Stars are shi-ning down on you!'],K,KC)
s.line(60,[('Good',0,[('E4',.9)]),('night!',1,[('C4',1.8)])]); s.chords[60:62]=[('F','C'),('C','stop')]
for t in (.5,2.5,82,83,94,96,104,118,121): s.sfx('sparkle',t)
for t in (13,13.5,14,15,16.9,18,18.5,19,104,104.5,105): s.sfx('bell',t)
for t in (24.5,25,25.5,26,26.5,27): s.sfx('thud',t,.5)
for t in (16,28,28.5,47.8,60,72.4,76.3,88.6): s.sfx('whoosh',t)
for t in (17,29,29.5,49,49.5,50,61,61.5,62,62.5): s.sfx('pop',t,.35)
for t in (73.1,77.1,86,90.4): s.sfx('boing',t)
s.sfx('thud',75.5); s.sfx('splash',79.0,.8); s.sfx('splash',79.5,1); s.sfx('squeak',44.5); s.sfx('squeak',108.5)
s.sfx('pop',94); s.sfx('clap',94)
s.save(__file__.rsplit('/',1)[0]+'/build')
