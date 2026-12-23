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
h,m=map(int,S['publish_at_ist'].split(':')); y,mo,da=map(int,E.name[:10].split('-')); at=dt.datetime(y,mo,da,h,m,tzinfo=IST); later=at>now+dt.timedelta(minutes=10)
yt=_client()
for k in ('video','short'):
    if k in done: continue
    f=Path('files')/f'{k}.mp4'; parts=sorted(Path('files').glob(f'{k}.mp4.part*'))
    if parts: f.write_bytes(b''.join(q.read_bytes() for q in parts))
    assert hashlib.sha256(f.read_bytes()).hexdigest()==pub[k]['sha256'],f'{k}: file does not match publish.json'
    title=pub[k]['title']; old=[v for v in recent_uploads(yt) if v['title']==title]
    if old: vid=old[0]['id']; print('already on the channel',vid)
    else:
        desc=pub[k]['description']+(f"\n\n\U0001F3AC Watch the full song: {done['video']['url']}" if k=='short' and 'video' in done else '')
        st={'privacyStatus':'private' if later else 'public','selfDeclaredMadeForKids':S['made_for_kids'],'containsSyntheticMedia':False}
        if later: st['publishAt']=at.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        req=yt.videos().insert(part='snippet,status',body={'snippet':{'title':title,'description':desc[:4900],'tags':pub[k]['tags'][:15],'categoryId':S['category_id'],'defaultLanguage':S['language'],'defaultAudioLanguage':S['language']},'status':st},media_body=MediaFileUpload(str(f),mimetype='video/mp4',chunksize=8*1024*1024,resumable=True)); r=None
        while r is None: _,r=req.next_chunk(num_retries=6)
        vid=r['id']; print('status',r['status'])
        if k=='video' and Path('files/thumbnail.jpg').exists():
            try: yt.thumbnails().set(videoId=vid,media_body=MediaFileUpload('files/thumbnail.jpg',mimetype='image/jpeg')).execute()
            except HttpError as e: print('::warning::thumbnail not set',str(e)[:200])
    done[k]={'video_id':vid,'url':f'https://youtu.be/{vid}','title':title,'public_at':at.isoformat() if later else 'on upload','uploaded_at':now.isoformat(timespec='seconds')}; rec.write_text(json.dumps(done,indent=2,ensure_ascii=False)); print(f"::notice title={k}::{done[k]['url']} public: {done[k]['public_at']}")
