"""Runs in GitHub Actions: uploads the newest songs3d/<date> that has publish.json and is not finished. Files are in ./files."""
import sys,json,hashlib,datetime as dt
from pathlib import Path
R=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(R))
from kidsvideo.upload import _client,recent_uploads
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
S=json.loads((R/'songs3d/settings.json').read_text()); IST=dt.timezone(dt.timedelta(hours=5,minutes=30)); now=dt.datetime.now(IST)
if not S['upload']: print('::notice::songs3d uploads are off (songs3d/settings.json)'); sys.exit()
eps=sorted(p.parent for p in (R/'songs3d').glob('20*/publish.json'))
if not eps: sys.exit('nothing to upload')
E=eps[-1]; pub=json.loads((E/'publish.json').read_text()); rec=E/'upload.json'; done=json.loads(rec.read_text()) if rec.exists() else {}
y,mo,da=map(int,E.name[:10].split('-'))
def when(k):
    v=S.get('publish_at_ist_by_kind',{}).get(k,S['publish_at_ist']); nxt=v.startswith('next day '); h,mi=map(int,v.split()[-1].split(':')); return dt.datetime(y,mo,da,h,mi,tzinfo=IST)+dt.timedelta(days=int(nxt))
SUB=S.get('subscribe_line','')
yt=_client()
for k in ('video','short','short2','short3'):
    if k not in pub or k in done: continue
    at=when(k); later=at>now+dt.timedelta(minutes=10)
    f=Path('files')/f'{k}.mp4'; parts=sorted(Path('files').glob(f'{k}.mp4.part*'))
    if parts: f.write_bytes(b''.join(q.read_bytes() for q in parts))
    assert hashlib.sha256(f.read_bytes()).hexdigest()==pub[k]['sha256'],f'{k}: file does not match publish.json'
    title=pub[k]['title']; old=[v for v in recent_uploads(yt) if v['title']==title]
    if old: vid=old[0]['id']; print('already on the channel',vid)
    else:
        desc=pub[k]['description']+(f'\n\n{SUB}' if SUB else '')+(f"\n\n\U0001F3AC Watch the full song: {done['video']['url']}" if k!='video' and 'video' in done else '')
        st={'privacyStatus':'private' if later else 'public','selfDeclaredMadeForKids':S['made_for_kids'],'containsSyntheticMedia':False}
        if later: st['publishAt']=at.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        req=yt.videos().insert(part='snippet,status',body={'snippet':{'title':title,'description':desc[:4900],'tags':pub[k]['tags'][:15],'categoryId':S['category_id'],'defaultLanguage':S['language'],'defaultAudioLanguage':S['language']},'status':st},media_body=MediaFileUpload(str(f),mimetype='video/mp4',chunksize=8*1024*1024,resumable=True)); r=None
        while r is None: _,r=req.next_chunk(num_retries=6)
        vid=r['id']; print('status',r['status'])
        if k=='video' and Path('files/thumbnail.jpg').exists():
            try: yt.thumbnails().set(videoId=vid,media_body=MediaFileUpload('files/thumbnail.jpg',mimetype='image/jpeg')).execute()
            except HttpError as e: print('::warning::thumbnail not set',str(e)[:200])
    done[k]={'video_id':vid,'url':f'https://youtu.be/{vid}','title':title,'public_at':at.isoformat() if later else 'on upload','uploaded_at':now.isoformat(timespec='seconds')}; rec.write_text(json.dumps(done,indent=2,ensure_ascii=False)); print(f"::notice title={k}::{done[k]['url']} public: {done[k]['public_at']}")
# daily numbers for every 3D song, kept in songs3d/stats.json so the next song can learn from them
try:
    ids={}
    for p in sorted((R/'songs3d').glob('20*/upload.json')):
        for k,v in json.loads(p.read_text()).items(): ids[v['video_id']]={'day':p.parent.name,'kind':k,'title':v['title']}
    f=R/'songs3d/stats.json'; st=json.loads(f.read_text()) if f.exists() else {'channel':{},'videos':{}}; today=now.date().isoformat(); L=list(ids)
    c=yt.channels().list(part='statistics',mine=True).execute()['items'][0]['statistics']; st['channel'][today]={'subscribers':int(c.get('subscriberCount',0)),'views':int(c.get('viewCount',0))}
    for i in range(0,len(L),50):
        for v in yt.videos().list(part='statistics',id=','.join(L[i:i+50])).execute()['items']:
            e=st['videos'].setdefault(v['id'],{**ids[v['id']],'views':{}}); e['views'][today]=int(v['statistics'].get('viewCount',0)); e['likes']=int(v['statistics'].get('likeCount',0))
    f.write_text(json.dumps(st,indent=1,ensure_ascii=False)); print('channel',st['channel'][today])
except Exception as e: print('::warning::stats not saved',str(e)[:200])
