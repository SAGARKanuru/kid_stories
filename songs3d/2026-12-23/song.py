import sys; sys.path.insert(0,__file__.rsplit('/',2)[0]+'/engine')
from song import Song
s=Song(bars=58)
A='G4 E4 G4 E4 A4 A4 G4'.split()
colors=['yellow','green','blue','pink',None]
pets=['chick!','tur-tle!','pen-guin!','di-no!','owl!']
def egg(b,col,pet,color):
    c={'yellow':'yel-low'}.get(col,col)
    if col: s.sing(b,f'Wob-ble wob-ble {c} egg!',' '.join(A if col=='yellow' else ['G4','E4','G4','E4','A4','G4']),color) if col=='yellow' else s.line(b,[('Wobble',0,[('G4',.5),('E4',.5)]),('wobble',1,[('G4',.5),('E4',.5)]),(col,2,[('A4',.95)]),('egg!',3,[('G4',.8)])],color)
    else: s.line(b,[('Wobble',0,[('G4',.5),('E4',.5)]),('wobble',1,[('G4',.5),('E4',.5)]),('one',2,[('A4',.5)]),('more',2.5,[('A4',.5)]),('egg!',3,[('G4',.8)])])
    s.line(b+1,[('Who',0,[('F4',.5)]),('is',.5,[('F4',.5)]),('hiding',1,[('E4',.5),('E4',.5)]),('in',2,[('D4',.9)]),('there?',3,[('G4',.85)])],color)
    s.line(b+2,[('Crack!',0,[('C4',.7)]),('Crack!',1,[('E4',.7)])],color,beats=2); s.line(b+2,[('POP!',2,[('C5',.9)])],color or 'purple',big=True,start=2,beats=2)
    q=pet.split('-'); s.line(b+3,[('Hello,',0,[('E4',.5),('F4',.5)]),('baby',1,[('G4',.5),('E4',.5)]),(''.join(q),2,[('C4',1.3)] if len(q)==1 else [('D4',.6),('C4',1.1)])],color or 'purple')
    s.chords[b:b+4]=[('C','C'),('F','G'),('stop','C'),('C','C')]
    t=b*2; s.sfx('thud',t+.2)
    for k in range(4): s.sfx('boing',t+.25+k*.5,.8,(-1)**k*.4)
    s.sfx('crack',t+4); s.sfx('crack',t+4.5); s.sfx('pop',t+5)
M7=['E4 E4 G4 G4 A4 A4 G4','F4 F4 A4 A4 G4 F4 E4','D4 D4 F4 F4 A4 G4 F4','E4 G4 E4 D4 D4 D4 C4']
M6=['E4 E4 G4 A4 A4 G4','F4 F4 A4 G4 F4 E4','D4 D4 F4 A4 G4 F4','E4 E4 G4 D4 D4 C4']
def four(b,ls,color=None):
    for i,l in enumerate(ls):
        n=sum(len(w.split('-')) for w in l.split()); s.sing(b+i,l,(M7 if n==7 else M6)[i%4],color)
    s.chords[b:b+4]=[('C','C'),('F','C'),('G','G'),('C','G')]
verses=[['Flap your wings, flap flap flap!','Flap your wings, clap clap clap!','Lit-tle chick says cheep cheep cheep!','Hop hop hop on ti-ny feet!'],
 ['Stretch your neck, reach reach reach!','Walk so slow-ly on the beach!','Lit-tle tur-tle, one two three!','Slow slow slow, come walk with me!'],
 ['Wad-dle left and wad-dle right!','Slip and slide on snow so white!','Lit-tle pen-guin, slide slide slide!','Flap your flip-pers side to side!'],
 ['Stomp your feet, stomp stomp stomp!','Munch some leaves, chomp chomp chomp!','Lit-tle di-no, roar roar roar!','Swish your tail and stomp some more!']]
for i in range(4): egg(2+8*i,colors[i],pets[i],colors[i]); four(6+8*i,verses[i],colors[i])
s.line(34,[('One,',0,[('C4',.8)]),('two,',1,[('D4',.8)]),('three,',2,[('E4',.8)]),('four!',3,[('G4',.85)])])
s.sing(35,"Ba-by friends, let's dance some more!",'A4 A4 G4 F4 E4 D4 C4'); s.chords[34:36]=[('C','G'),('F','C')]
egg(36,None,'owl!',None)
four(40,['Flap up high, hoo hoo hoo!','Pur-ple owl says I see you!','Lit-tle owl so soft and round!','Flies at night with-out a sound!'],'purple')
four(44,['Yel-low chick goes cheep cheep cheep!','Lit-tle tur-tle takes a peep!','Lit-tle pen-guin slides so low!','Lit-tle di-no roars hel-lo!'])
four(48,['Pur-ple owl says hoo hoo hoo!','Ba-by friends, we love you too!','One two three four five, hoo-ray!','Come and dance with us to-day!'])
four(52,['Bye bye chick and tur-tle green!','Best-est friends I\'ve ev-er seen!','Pen-guin, di-no, owl, bye bye!','Wave your wings up to the sky!'])
s.line(56,[('See',0,[('E4',.9)]),('you',1,[('D4',.9)]),('soon!',2,[('C4',1.6)])]); s.chords[56:58]=[('C','G'),('C','stop')]
for t in (7,7.25,24,24.5,25,88.5,89.5): s.sfx('chirp',t if t<20 else t-7.5 if t<30 else t,1,.2)
for t in (23.5,38): s.sfx('squeak',t)
for t in (39.5,46,94): s.sfx('whoosh',t)
for k in range(8): s.sfx('stomp',60+k*.5,.7)
for t in (64.3,95.3): s.sfx('roar',t)
for t in (79.3,81.2,97.2): s.sfx('hoot',t)
s.sfx('sparkle',101); s.sfx('sparkle',114); s.sfx('sparkle',.5); s.sfx('sparkle',2.5)
s.save(__file__.rsplit('/',1)[0]+'/build')
