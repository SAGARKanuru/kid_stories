"""python render.py <episode> stills <video|short> t1 t2 ...   -> build/stills.jpg (contact sheet; look at it)
python render.py <episode> video|short                        -> build/video.mp4 (1920x1080) or build/short.mp4 (1080x1920)
Full renders resume where they stopped: run again after a timeout. Two browsers draw at once."""
import sys,os,json,base64,subprocess,glob,time
from concurrent.futures import ProcessPoolExecutor
E=os.path.abspath(sys.argv[1]); H=os.path.dirname(os.path.abspath(__file__)); O=E+'/build'; os.environ.setdefault('CHROMIUM_WEBGL_RENDERER','lavapipe'); FPS=30; SEG=180
def cfg(): return json.load(open(E+'/episode.json'))
def size(kind): return (1920,1080) if kind=='video' else (1080,1920)
def bundle():
    subprocess.run(['npx','esbuild',E+'/scene.js','--bundle','--format=iife','--outfile='+O+'/b.js','--log-level=error'],cwd=H,check=True,env={**os.environ,'NODE_PATH':H+'/node_modules'}); open(O+'/p.html','w').write('<html><body style="margin:0"><script src="b.js"></script></body></html>')
def page(p,kind):
    b=p.chromium.launch(args=['--use-angle=vulkan','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files']); g=b.new_page(); g.on('pageerror',lambda e:print('PAGE ERROR',e,flush=True))
    w,h=size(kind); g.goto(f'file://{O}/p.html?w={w}&h={h}',timeout=180000); g.wait_for_function('window.ready',timeout=90000); g.evaluate('l=>setup(l)',json.load(open(O+'/lyrics.json'))); return b,g
def shot(g,t): return base64.b64decode(g.evaluate('t=>frame(t)',t).split(',')[1])
def seg(a):
    kind,i0,a,b=a; from playwright.sync_api import sync_playwright
    out=f'{O}/{kind}_{a:05d}.mp4'; tmp=f'{O}/tmp_{kind}_{a:05d}.mp4'
    if os.path.exists(out): return
    with sync_playwright() as p:
        br,g=page(p,kind); f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','20','-preset','veryfast','-threads','1',tmp],stdin=subprocess.PIPE)
        for i in range(a,b): f.stdin.write(shot(g,(i0+i)/FPS))
        f.stdin.close(); assert f.wait()==0; os.rename(tmp,out); br.close(); print('done',kind,a,flush=True)
def full(kind):
    c=cfg(); L=json.load(open(O+'/lyrics.json')); dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',O+'/mix.wav'])); t0,d=(0,dur) if kind=='video' else (c['short']['from_bar']*2,c['short']['bars']*2)
    assert kind=='video' or (d<=58 and t0+d<=dur+.01),'the Short must be 58 s or less and inside the song'
    n=round(d*FPS); jobs=[(kind,round(t0*FPS),a,min(n,a+SEG)) for a in range(0,n,SEG)]
    with ProcessPoolExecutor(2) as x: list(x.map(seg,jobs))
    open(f'{O}/{kind}.txt','w').write(''.join(f"file '{kind}_{j[2]:05d}.mp4'\n" for j in jobs)); af=[] if kind=='video' else ['-af',f'afade=t=in:d=0.02,afade=t=out:st={d-.25}:d=0.25']
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{O}/{kind}.txt','-ss',str(t0),'-t',str(d),'-i',O+'/mix.wav','-map','0:v','-map','1:a','-c:v','copy',*af,'-c:a','aac','-b:a','224k','-movflags','+faststart',f'{O}/{kind}.mp4'],check=True); print('READY',f'{O}/{kind}.mp4')
if __name__=='__main__':
    os.makedirs(O,exist_ok=True)
    if sys.argv[2]=='stills':
        bundle(); from playwright.sync_api import sync_playwright
        kind=sys.argv[3]; ts=[float(x) for x in sys.argv[4:]]
        for f in glob.glob(O+'/st_*.jpg'): os.remove(f)
        with sync_playwright() as p:
            b,g=page(p,kind)
            for i,t in enumerate(ts): open(f'{O}/st_{i:02d}.jpg','wb').write(shot(g,t))
            b.close()
        w,c=(640,3) if kind=='video' else (330,6); subprocess.run(['ffmpeg','-v','error','-y','-i',O+'/st_%02d.jpg','-vf',f'scale={w}:-1,tile={c}x{-(-len(ts)//c)}','-frames:v','1',O+'/stills.jpg'],check=True); print(O+'/stills.jpg')
    else:
        if not glob.glob(f'{O}/{sys.argv[2]}_*.mp4'): bundle()
        full(sys.argv[2])
