"""Song maker for songs3d: a sung vocal (Kokoro voice + WORLD pitch) and a band, always 120 bpm, 4/4, bar = 2 s.

from song import Song
s = Song(bars=58, key=0, style="ukulele")
s.sing(2, "Wob-ble wob-ble yel-low egg!", "G4 E4 G4 E4 A4 A4 G4", color="yellow")  # hyphens split syllables; 1-8 per bar
s.line(4, [("Crack!",0,[("C4",.7)]), ("Crack!",1,[("E4",.7)])], beats=2)           # free rhythm: (word, beat, [(note, beats)])
s.line(4, [("POP!",2,[("C5",.9)])], start=2, beats=2, big=True)                    # big = giant caption
s.chords[0] = ("C","F")      # two chords per bar: C F G Am Dm Em; "stop" = band silent
s.sfx("pop", t) ...          # names in SFX below, t in seconds
s.save("build")              # voc.wav, mix.wav, lyrics.json
"""
import json, os, urllib.request
import numpy as np, soundfile as sf, pyworld as pw, scipy.signal as ss
from kokoro_onnx import Kokoro
HERE=os.path.dirname(os.path.abspath(__file__)); MD=os.path.join(HERE,'models'); os.makedirs(MD,exist_ok=True)
for _f in ('kokoro-v1.0.int8.onnx','voices-v1.0.bin'):
    _p=os.path.join(MD,_f)
    if not os.path.exists(_p): urllib.request.urlretrieve('https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'+_f,_p+'.part'); os.rename(_p+'.part',_p)
K=Kokoro(os.path.join(MD,'kokoro-v1.0.int8.onnx'),os.path.join(MD,'voices-v1.0.bin')); SR=24000; R=48000; B=.5; KEY=0
rng=np.random.default_rng(3)
N={n:60+i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}
def hz(n): return 440*2**((n-69)/12)
def m(s): return N[s[:-1]]+12*(int(s[-1])-4)+KEY
# spoken words are kept on disk, so a second run after small lyric changes is quick
import hashlib
_KC=K.create
def _create(txt,**k):
    f=os.path.join(MD,'tts',hashlib.md5(repr((txt,sorted(k.items()))).encode()).hexdigest()+'.npy'); os.makedirs(os.path.dirname(f),exist_ok=True)
    if not os.path.exists(f): np.save(f,np.asarray(_KC(txt,**k)[0]))
    return np.load(f),SR
K.create=_create
cache={}
def src(w):
    t=w.strip('!?,').lower()
    if t not in cache:
        y,_=K.create({'pop':'Pop!','crack':'Crack!'}.get(t,t+'.'),voice='af_heart',speed=.85,lang='en-us',trim=False)
        y=np.asarray(y,float); e=np.convolve(np.abs(y),np.ones(240)/240,'same'); ix=np.where(e>.006*e.max())[0]
        y=y[max(0,ix[0]-360):ix[-1]+240]
        f0,tt=pw.harvest(y,SR,f0_floor=80,f0_ceil=500); f0=pw.stonemask(y,f0,tt,SR)
        cache[t]=(f0,pw.cheaptrick(y,f0,tt,SR),pw.d4c(y,f0,tt,SR),y)
    return cache[t]
def sing(w,ns,warp=1.,det=0):
    f0,sp,ap,raw=src(w); fr=.005
    en=sp.sum(1); v=(f0>0)
    # vowel nucleus: strong voiced region
    s=np.where(v&(en>.08*en.max()))[0]; a,b=s[0],s[-1]+1
    tot=sum(d for _,d in ns)*B; coda=min(len(f0)-b,int((.13 if tot>.3 else .09)/fr)); vt=max(int(tot*.97/fr)-int(coda*.8),9); cut=max(0,a-int(.26/fr))
    cuts=[a,b]; tc=[0,vt]
    if len(ns)>1:  # split syllables at the quietest spot near each expected boundary
        q=len(ns); cuts=[a]; tc=[0]; cum=np.cumsum([d for _,d in ns])/sum(d for _,d in ns)
        for j in range(1,q):
            mid=a+(b-a)*(j/q); w2=(b-a)*(.2 if q==2 else .1); lo,hi=int(max(cuts[-1]+2,mid-w2)),int(min(b-2,mid+w2)); cuts.append(lo+int(np.argmin(en[lo:hi])) if hi>lo else int(mid)); tc.append(int(vt*cum[j-1]))
        cuts.append(b); tc.append(vt)
    vm=np.interp(np.arange(vt),tc,cuts)
    idx=np.concatenate([np.arange(a),vm,np.arange(b,b+coda)]); idx=np.clip(idx,0,len(f0)-1)
    i0=idx.astype(int); i1=np.minimum(i0+1,len(f0)-1); fx=(idx-i0)[:,None]
    S=np.exp((1-fx)*np.log(sp[i0]+1e-16)+fx*np.log(sp[i1]+1e-16)); A=(1-fx)*ap[i0]+fx*ap[i1]
    if warp!=1:
        q=np.arange(S.shape[1])/warp; S=np.exp(np.array([np.interp(q,np.arange(S.shape[1]),r) for r in np.log(S)])); 
    p=np.zeros(len(idx)); edges=[a+x for x in tc]; edges[0]=0; edges[-1]=len(idx)
    for j,(nt,_) in enumerate(ns): p[edges[j]:edges[j+1]]=m(nt)
    p=ss.filtfilt(np.ones(7)/7,1,np.pad(p,20,'edge'))[20:-20]
    tt=np.arange(len(p))*fr; vib=np.clip((tt-a*fr-.25)/.2,0,1)*.22*np.sin(2*np.pi*5.4*tt)
    p=p+vib+det-.5*np.exp(-np.maximum(tt-a*fr,0)/.03)
    f=440*2**((p-69)/12); f[~v[np.round(idx).astype(int)]]=0
    y=pw.synthesize(f.astype(float),S.copy(order='C'),A.copy(order='C'),SR)
    y*=.22/np.sqrt(np.mean(y[a*120:(a+vt)*120]**2)+1e-9); gr=.22/np.sqrt(np.mean(raw[a*120:b*120]**2)+1e-9)
    if a>3:
        o=raw[:a*120]*gr*1.7; o[:cut*120]=0; z=min(360,(a-cut)*120); o[cut*120:cut*120+z]*=np.linspace(0,1,z); x=min(240,a*60); f=np.convolve(np.repeat((~v[:a]).astype(float),120),np.ones(240)/240,'same'); f[-x:]*=np.linspace(1,0,x); y[:a*120]=y[:a*120]*(1-f)+o*f
    y[:cut*120]=0; y[(a+vt)*120:]*=1.6; k=min(len(y),400); y[-k:]*=np.linspace(1,0,k)
    return y,a*fr
# --- whole-line singing: speak the line naturally, align it to the words, then move every syllable onto its beat and note
MEL=None
def _feat(sp):
    global MEL
    if MEL is None:
        n=sp.shape[1]; f=np.linspace(0,SR/2,n); e=700*(10**(np.linspace(0,2595*np.log10(1+7600/700),28)/2595)-1); MEL=np.array([np.clip(np.minimum((f-e[i])/(e[i+1]-e[i]),(e[i+2]-f)/(e[i+2]-e[i+1])),0,None) for i in range(26)]).T; MEL/=MEL.sum(0)+1e-9
    x=np.log(sp@MEL+1e-12); en=x.mean(1,keepdims=True); return np.hstack([x-en,1.5*(en-np.percentile(en,95)).clip(-9,0)])
import numba
@numba.njit(cache=True)
def _dtw(A,B_):
    n,k=A.shape[0],B_.shape[0]; C=np.full((n+1,k+1),np.inf); C[0,0]=0; P=np.zeros((n+1,k+1),np.int8)
    for i in range(1,n+1):
        for j in range(1,k+1):
            d=np.sqrt(((A[i-1]-B_[j-1])**2).mean()); x,y,z=C[i-1,j-1],C[i-1,j]+.15,C[i,j-1]+.15; q=0 if x<=y and x<=z else 1 if y<=z else 2; C[i,j]=min(x,y,z)+d; P[i,j]=q
    i,j=n,k; mp=np.zeros(n)
    while i>0 and j>0:
        mp[i-1]=j-1; q=P[i,j]
        if q!=2: i-=1
        if q!=1: j-=1
    return mp
def _syl(w,ns):
    f0,sp,ap,_=src(w); en=sp.sum(1); v=f0>0; s=np.where(v&(en>.08*en.max()))[0]; a,b=s[0],s[-1]+1; q=len(ns); cu=[a]
    for j in range(1,q):
        mid=a+(b-a)*j/q; w2=(b-a)*(.2 if q==2 else .1); lo,hi=int(max(cu[-1]+2,mid-w2)),int(min(b-2,mid+w2)); cu.append(lo+int(np.argmin(en[lo:hi])) if hi>lo else int(mid))
    return cu,b,_feat(sp)
_LC={}
def _speech(txt):
    if txt not in _LC:
        y,_=K.create(txt+'.',voice='af_heart',speed=1.0,lang='en-us',trim=False); y=np.asarray(y,float); e=np.convolve(np.abs(y),np.ones(240)/240,'same'); ix=np.where(e>.006*e.max())[0]; y=y[max(0,ix[0]-360):ix[-1]+360]
        f0,tt=pw.harvest(y,SR,f0_floor=80,f0_ceil=500); f0=pw.stonemask(y,f0,tt,SR); _LC[txt]=(f0,pw.cheaptrick(y,f0,tt,SR),pw.d4c(y,f0,tt,SR))
    return _LC[txt]
def sing_line(words,warp=1.,det=0):
    """words = [(word, beat, [(note, beats)])] -> audio, lead-in seconds before the first beat"""
    fr=.005; f0,sp,ap=_speech(' '.join(w.strip('!?,.').lower() for w,_,_ in words)); L=len(f0); off=0; F=[]; anc=[]; beats=[]; notes=[]
    for w,b,ns in words:
        cu,e,ft=_syl(w,ns); x=b
        for c,(nt,d) in zip(cu,ns): anc.append(off+c); beats.append(x); notes.append(nt); x+=d
        last=off+e; F.append(ft); off+=len(ft)
    mp=_dtw(np.vstack(F),_feat(sp)); an=[mp[min(k,len(mp)-1)] for k in anc]; end=max(mp[min(last,len(mp)-1)],an[-1]+8)
    for i in range(1,len(an)): an[i]=max(an[i],an[i-1]+10)
    b0=beats[0]; tg=[(b-b0)*B/fr for b in beats]; tend=(x-b0)*B/fr*.97; lead=an[0]; xs=[0,lead]; ys=[0,lead]   # xs: output frame, ys: source frame
    for i in range(len(an)):
        s0,o0=an[i],tg[i]+lead; s1,o1=(an[i+1],tg[i+1]+lead) if i+1<len(an) else (max(end,s0+8),max(tend,tg[i]+18)+lead)
        k=min(16,(s1-s0)*.45); r=max(1.,(s1-s0)/(o1-o0)); kk=min(k/r,(o1-o0)*.5)   # consonant just before the next syllable keeps its natural speed
        if o1-kk>xs[-1]+1: xs.append(o1-kk); ys.append(s1-k)
        xs.append(o1); ys.append(s1)
    tail=min(L-ys[-1],30); xs.append(xs[-1]+max(tail,1)); ys.append(min(ys[-1]+max(tail,1),L-1)); n=int(xs[-1]); idx=np.clip(np.interp(np.arange(n),xs,ys),0,L-1)
    i0=idx.astype(int); i1=np.minimum(i0+1,L-1); fx=(idx-i0)[:,None]; S=np.exp((1-fx)*np.log(sp[i0]+1e-16)+fx*np.log(sp[i1]+1e-16)); A=(1-fx)*ap[i0]+fx*ap[i1]
    if warp!=1: q=np.arange(S.shape[1])/warp; S=np.exp(np.array([np.interp(q,np.arange(S.shape[1]),r) for r in np.log(S)]))
    p=np.zeros(n); o=[0]+[int(t+lead)-8 for t in tg[1:]]+[n]
    for j,nt in enumerate(notes): p[o[j]:o[j+1]]=m(nt)
    p=ss.filtfilt(np.ones(7)/7,1,np.pad(p,20,'edge'))[20:-20]; tt=np.arange(n)*fr
    for j,t in enumerate(tg): u=tt-(t+lead)*fr; dl=(tg[j+1]-t if j+1<len(tg) else tend-t)*fr; z=(u>.22)&(u<dl); p[z]+=np.clip((u[z]-.22)/.2,0,1)*.2*np.sin(2*np.pi*5.4*u[z])
    f=440*2**((p+det-69)/12); f[f0[np.round(idx).astype(int)]<=0]=0
    y=pw.synthesize(f.astype(float),S.copy(order='C'),A.copy(order='C'),SR); y=y+.55*ss.sosfilt(ss.butter(1,3500,'high',fs=SR,output='sos'),y); y*=.2/np.sqrt(np.mean(y[np.abs(y)>.05*np.abs(y).max()]**2)+1e-9); k=min(len(y),480); y[-k:]*=np.linspace(1,0,k); return y,lead*fr
def add(buf,y,t):
    i=int(t*SR); 
    if i<0: y=y[-i:]; i=0
    y=y[:len(buf)-i]; buf[i:i+len(y)]+=y
def tt(d): return np.arange(int(d*R))/R
def glock(f,d=1.1): t=tt(d); return (np.sin(2*np.pi*f*t)*np.exp(-t*4.5)+.35*np.sin(2*np.pi*2.756*f*t)*np.exp(-t*11)+.12*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*25))*np.minimum(t/.002,1)
def pluck(f,d=.8):
    p=int(R/f); x=np.zeros(int(d*R)); x[:p]=ss.lfilter([.5,.5],1,rng.uniform(-1,1,p))
    a=np.zeros(p+2); a[0]=1; a[p]=-.4975; a[p+1]=-.4975
    y=ss.lfilter([1],a,x); t=tt(d); return y*np.exp(-t*2.2)*np.minimum((d-t)/.03,1)
def bass(f,d=.42): t=tt(d); return np.tanh(1.6*(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)))*np.exp(-t*3.5)*np.minimum(t/.004,1)*np.minimum((d-t)/.03,1)
def kick(): t=tt(.3); return np.sin(2*np.pi*(52*t+9*(1-np.exp(-t*28))))*np.exp(-t*12)
def noise(d,lo,hi,dec): t=tt(d); return ss.sosfilt(ss.butter(2,[lo,hi],'band',fs=R,output='sos'),rng.normal(size=len(t)))*np.exp(-t*dec)
def clap():
    y=noise(.22,900,5000,24); 
    for o in (.011,.022): k=int(o*R); y[k:]+=noise(.22,900,5000,60)[:-k]
    return y
def slide(f1,f2,d,dec=0,h=.2): t=tt(d); f=f1*(f2/f1)**(t/d); p=2*np.pi*np.cumsum(f)/R; return (np.sin(p)+h*np.sin(2*p))*np.exp(-t*dec)*np.minimum(t/.005,1)*np.minimum((d-t)/.02,1)

def marimba(f,d=.6): t=tt(d); return (np.sin(2*np.pi*f*t)*np.exp(-t*7)+.3*np.sin(2*np.pi*3.93*f*t)*np.exp(-t*22))*np.minimum(t/.002,1)*1.5
def piano(f,d=.9): t=tt(d); return sum(np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*(2.5+k*1.1))/k**1.4 for k in range(1,7))*np.minimum(t/.003,1)*.8
CH={'C':[60,64,67,72],'F':[60,65,69,72],'G':[59,62,67,71],'Am':[60,64,69,72],'Dm':[62,65,69,74],'Em':[59,64,67,71]}; ROOT={'C':36,'F':41,'G':43,'Am':45,'Dm':38,'Em':40}
def _w(f1,f2,d,dec,h=.2): return slide(f1,f2,d,dec,h)
def _seq(parts):
    n=int(max(t+len(y)/R for t,y in parts)*R)+1; o=np.zeros(n)
    for t,y in parts: i=int(t*R); o[i:i+len(y)]+=y[:n-i]
    return o
SFX={
 'boing':lambda:_w(210,340,.18,7,.5)*.35, 'thud':lambda:_seq([(0,_w(420,130,.16,6)*.8),(0,noise(.12,80,600,30))])*.45,
 'crack':lambda:_seq([(k*.022,noise(.03,1500,9000,160)*(1-k*.1)) for k in range(6)])*.55,
 'pop':lambda:_seq([(0,_w(300,1500,.09,5)*.6),(0,noise(.25,400,8000,18)*.4)]+[(.04+k*.05,glock(hz(nt+KEY),1.4)*.16) for k,nt in enumerate([72,76,79,84,88,91])]),
 'sparkle':lambda:_seq([(k*.06,glock(hz(nt+KEY),1.2)*.13) for k,nt in enumerate([79,84,88,91,96])]),
 'chirp':lambda:_seq([(0,_w(2300,3700,.07,3)),(.09,_w(3500,2600,.07,3))])*.16, 'squeak':lambda:_w(330,520,.12,4,.5)*.25,
 'honk':lambda:ss.lfilter([1],[1,-.5],np.sign(slide(480,620,.13,3))*.25*np.exp(-tt(.13)*8))*.35,
 'roar':lambda:_w(260,560,.4,3,.6)*(1+.4*np.sin(2*np.pi*26*tt(.4)))*.28, 'hoot':lambda:_seq([(0,_w(420,400,.16,2,.1)),(.22,_w(430,360,.3,3,.1))])*.3,
 'whoosh':lambda:noise(.35,500,4000,5)*np.sin(np.pi*tt(.35)/.35)*.18, 'splash':lambda:noise(.45,700,7000,9)*.3, 'stomp':lambda:_seq([(0,kick()),(0,noise(.12,60,400,25))])*.7,
 'bell':lambda:glock(1568,1.4)*.2, 'horn':lambda:(_w(392,392,.3,1,.6)+_w(494,494,.3,1,.6))*.12, 'clap':lambda:clap()*.25,
}
SLOTS={1:[0],2:[0,2],3:[0,1,2],4:[0,1,2,3],5:[0,1,2,2.5,3],6:[0,.5,1,2,2.5,3],7:[0,.5,1,1.5,2,2.5,3],8:[0,.5,1,1.5,2,2.5,3,3.5]}
class Song:
    def __init__(self,bars,key=0,style='ukulele'):
        global KEY; KEY=key; self.bars=bars; self.T=bars*4*B; self.lines=[]; self.chords=[('C','C')]*bars; self.fx=[]; self.style=style; self.quiet=set()
    def line(self,bar,words,color=None,big=False,start=0,beats=4):
        self.lines.append(dict(t=(bar*4+start)*B,d=beats*B,color=color,big=big,w=[(w,bar*4+b,ns) for w,b,ns in words]))
    def sing(self,bar,text,notes,color=None):
        words=text.split(); syl=[w.split('-') for w in words]; n=sum(map(len,syl)); nt=notes.split(); assert n==len(nt),f'{text!r}: {n} syllables but {len(nt)} notes'; assert n<=8,text
        sl=SLOTS[n]; dur=[(sl[i+1] if i+1<n else 4)-sl[i] for i in range(n)]; dur=[min(d,.92 if d<=1 else 1.6) if d>.5 else d for d in dur]; dur[-1]=min(dur[-1],.9 if n<4 else .85) if n!=8 else .48; i=0; L=[]
        for s in syl: L.append((''.join(s),sl[i],[(nt[i+k],dur[i+k]) for k in range(len(s))])); i+=len(s)
        self.line(bar,L,color)
    def sfx(self,name,t,g=1.,pan=0.): assert name in SFX,name; self.fx.append((name,t,g,pan))
    def save(self,out):
        os.makedirs(out,exist_ok=True); T=self.T; n=int(T*SR); voc=np.zeros(n+SR); dbl=np.zeros(n+SR); M=int(T*R); band=np.zeros((M+R*2,2)); verb=np.zeros(M+R*2); fxb=np.zeros((M+R*2,2)); fxv=np.zeros(M+R*2)
        def put(y,t,g=1,pan=0,rv=.15,band=band,verb=verb):
            i=int(t*R)
            if i<0 or i>=len(band): return
            y=y[:len(band)-i]*g; band[i:i+len(y),0]+=y*np.sqrt((1-pan)/2)*1.4; band[i:i+len(y),1]+=y*np.sqrt((1+pan)/2)*1.4; verb[i:i+len(y)]+=y*rv
        for l in self.lines:
            W=l['w']
            if len(W)>1 and W[0][0].lower()[:5] not in ('crack','wobbl'): y,a=sing_line(W); add(voc,y,W[0][1]*B-a); y,a=sing_line(W,1.14,.06); add(dbl,y,W[0][1]*B-a+.015)
            else:
                for w,b,ns in W: y,a=sing(w,ns); add(voc,y,b*B-a); y,a=sing(w,ns,1.16,.06); add(dbl,y,b*B-a+.018)
            for w,b,ns in W:
                x=b
                for nt,d in ns: put(glock(hz(m(nt)+12)),x*B,.08,.35,.5); x+=d
        voc=voc[:n]; dbl=dbl[:n]
        ply={'ukulele':pluck,'marimba':marimba,'piano':piano}[self.style]
        for bi,(c1,c2) in enumerate(self.chords):
            for bt in range(4):
                c=c1 if bt<2 else c2; t=(bi*4+bt)*B
                if c=='stop': continue
                put(kick(),t,.62 if bt%2==0 else .3,0,.02); put(bass(hz(ROOT[c]+KEY+(7 if bt%2 else 0))),t,.3,0,0)
                if bt%2: put(clap(),t,.17,.1,.3)
                for h in (0,.5): put(noise(.06,6000,14000,70),t+h*B,.10 if h else .06,.4,0)
                for k,nt in enumerate(CH[c]): put(ply(hz(nt+KEY)),t+k*.007,.13,-.45); put(ply(hz(nt+KEY),.35),t+.5*B+(3-k)*.006,.09,-.45)
        for name,t,g,pan in self.fx: put(SFX[name](),t,g,pan,.35,fxb,fxv)
        ir=rng.normal(size=(int(1.1*R),2))*np.exp(-np.arange(int(1.1*R))/R*5.5)[:,None]; ir=ss.sosfilt(ss.butter(2,[300,7000],'band',fs=R,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0))
        # the words come first: dry, even voice in front; the band is quieter and makes room in the speech range while she sings; sound effects stay lively
        sos=lambda o,f,b: ss.butter(o,f,b,fs=R,output='sos')
        vo=ss.resample_poly(voc,2,1)[:M]; vo=ss.sosfilt(sos(2,140,'high'),vo); vo=vo+.9*ss.sosfilt(sos(1,4000,'high'),vo)
        vo=vo+.4*ss.sosfiltfilt(sos(1,[1800,4500],'band'),vo); vo=vo-.3*ss.sosfiltfilt(sos(1,[220,480],'band'),vo)
        vo/=np.sqrt(np.mean(vo[np.abs(vo)>.04*np.abs(vo).max()]**2)); e=np.sqrt(ss.sosfiltfilt(sos(1,12,'low'),vo**2).clip(1e-8)); vo=vo*np.minimum((np.maximum(e,.12)/.9)**-.35,2.2); vo=np.tanh(vo*.55)*.42
        a=np.clip(ss.sosfiltfilt(sos(1,6,'low'),np.abs(vo))/.14,0,1); mix=band*.3; mix[:M]-=.6*ss.sosfiltfilt(sos(1,[700,5000],'band'),mix,axis=0)[:M]*a[:,None]; mix[:M]*=(1-.65*a)[:,None]
        fxb*=.33; fxb[:M]*=(1-.65*a)[:,None]; mix+=fxb; mix[:M]+=vo[:,None]; wet=verb*.46; wet[:M]*=1-.65*a; fxv[:M]*=1-.65*a; wet+=fxv*.35
        mix+=.45*np.stack([ss.fftconvolve(wet+np.pad(vo,(0,len(verb)-M))*.03,ir[:,k])[:len(mix)] for k in (0,1)],1)
        mix=mix[:M]; mix=np.tanh(mix*1.1/np.percentile(np.abs(mix),99.7))*.48; f=int(.6*R); mix[-f:]*=np.linspace(1,0,f)[:,None]
        sf.write(f'{out}/voc.wav',voc/np.abs(voc).max()*.9,SR); sf.write(f'{out}/mix.wav',mix,R)
        json.dump([dict(t=l['t'],d=l['d'],color=l['color'],big=l['big'],words=[dict(w=w,t=b*B,d=sum(d for _,d in ns)*B) for w,b,ns in l['w']]) for l in sorted(self.lines,key=lambda l:l['t'])],open(f'{out}/lyrics.json','w'))
