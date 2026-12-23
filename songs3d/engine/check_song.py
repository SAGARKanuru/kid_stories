"""python check_song.py <episode>: prints what a speech recogniser hears in the vocal, next to the lyrics, and a match score (aim for 0.70+)."""
import sys,os,json,re,difflib,urllib.request,tarfile
import sherpa_onnx,soundfile as sf
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/models/sherpa-onnx-whisper-base.en'
if not os.path.isdir(D): f=H+'/models/w.tar.bz2'; urllib.request.urlretrieve('https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2',f); tarfile.open(f).extractall(H+'/models',filter='data'); os.remove(f)
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D+'/base.en-encoder.int8.onnx',decoder=D+'/base.en-decoder.int8.onnx',tokens=D+'/base.en-tokens.txt')
b=sys.argv[1]+'/build'; L=json.load(open(b+'/lyrics.json')); n=lambda s:re.sub(r"[^a-z' ]",'',s.lower()).split()
num=dict(zip('12345','one two three four five'.split())); out={}
for f in ('voc.wav','mix.wav'):
    y,s=sf.read(f'{b}/{f}'); y=y.mean(1) if y.ndim>1 else y; T=len(y)/s; sc=[]; t=0
    while t<T:
        want=' '.join(w['w'] for l in L if t<=l['t']<t+4 for w in l['words'])
        if want:
            q=r.create_stream(); q.accept_waveform(s,y[int(t*s):int((t+4)*s)]); r.decode_stream(q); got=re.sub('[1-5]',lambda m:num[m.group()]+' ',q.result.text); x=difflib.SequenceMatcher(None,n(want),n(got)).ratio(); sc.append(x); print(f'{f} {t:5.0f}s {x:.2f} | {want} | {got}')
        t+=4
    print(f'== {f} match {sum(sc)/len(sc):.2f}')
