"""python publish.py <episode>: checks the finished files (video, short, and short2/short3 if episode.json has them), sends them to the songs3d-video branch, and pushes publish.json to main,
which starts the "Upload 3D songs" workflow. Needs build/video.mp4, build/short.mp4, build/thumbnail.jpg and titles in episode.json."""
import sys,os,json,subprocess,hashlib,shutil,tempfile
E=os.path.abspath(sys.argv[1]); O=E+'/build'; ROOT=os.path.dirname(os.path.dirname(E)); day=os.path.basename(E); c=json.load(open(E+'/episode.json'))
sh=lambda *a,cwd=ROOT:subprocess.run(a,cwd=cwd,check=True)
def probe(f):
    r=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f])); v=[s for s in r['streams'] if s['codec_type']=='video'][0]; assert any(s['codec_type']=='audio' for s in r['streams']),f+' has no sound'
    return v['width'],v['height'],float(r['format']['duration'])
w,h,d=probe(O+'/video.mp4'); assert (w,h)==(1920,1080) and 75<=d<=240,(w,h,d)
KINDS=['video']+[k for k in ('short','short2','short3') if k in c]; assert 'short' in c,'episode.json needs a short'
for k in KINDS[1:]: w,h,d=probe(f'{O}/{k}.mp4'); assert (w,h)==(1080,1920) and 15<=d<=59,(k,w,h,d)
assert len({c[k]['title'] for k in KINDS})==len(KINDS),'every title must be different'
for k in KINDS: assert c[k]['title'] and len(c[k]['title'])<=95 and c[k]['description'] and c[k]['tags'],k
pub={k:{**{x:c[k][x] for x in ('title','description','tags')},'sha256':hashlib.sha256(open(f'{O}/{k}.mp4','rb').read()).hexdigest()} for k in KINDS}
t=tempfile.mkdtemp(); url=subprocess.check_output(['git','remote','get-url','origin'],cwd=ROOT,text=True).strip()
for f in [k+'.mp4' for k in KINDS]+['thumbnail.jpg']:  # GitHub takes files up to 100 MB: bigger ones go in parts
    x=open(f'{O}/{f}','rb').read(); n=80*10**6
    if len(x)<=n: open(f'{t}/{f}','wb').write(x)
    else:
        for i in range(0,len(x),n): open(f'{t}/{f}.part{i//n}','wb').write(x[i:i+n])
sh('git','init','-q','-b','songs3d-video',cwd=t); sh('git','add','.',cwd=t); sh('git','-c','user.name=songs3d','-c','user.email=songs3d@users.noreply.github.com','commit','-qm','Files for '+day,cwd=t); sh('git','config','http.postBuffer','524288000',cwd=t); sh('git','push','-qf',url,'songs3d-video',cwd=t); shutil.rmtree(t)
json.dump(pub,open(E+'/publish.json','w'),indent=2,ensure_ascii=False); sh('git','add',E); sh('git','commit','-qm','3D song '+day+': '+c['video']['title'])
for _ in range(3):
    if subprocess.run(['git','push','-q','origin','HEAD:main'],cwd=ROOT).returncode==0: print('pushed; the upload workflow starts now'); break
    sh('git','pull','-q','--rebase','origin','main')
else: raise SystemExit('push failed')
