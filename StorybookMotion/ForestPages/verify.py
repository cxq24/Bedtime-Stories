"""Run after render. Review montage files in tmp/, and only then commit a review cut."""
from build import *
import hashlib
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def audio(p):
    return hashlib.sha256(sp.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a','-c','copy','-f','adts','-'])).hexdigest()
checks={};sounds=set()
for fn in ['phone.mp4','video.mp4','clean.mp4']:
    path=folder/fn
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
    v,a=data['streams']
    assert [v['codec_name'],a['codec_name'],a['sample_rate'],v['pix_fmt'],v['avg_frame_rate']]==['h264','aac','48000','yuv420p','25/1']
    assert int(v['nb_frames'])==nframes and abs(float(a['duration'])-nframes/25)<.025
    assert [v['width'],v['height']]==([540,960] if fn=='phone.mp4' else [1080,1920])
    assert path.stat().st_size<100*1024**2
    sounds.add(audio(path))
    sp.run(['ffmpeg','-xerror','-v','error','-threads','2','-i',str(path),'-f','null','-'],check=True)
    checks[fn]=dict(sha256=digest(path),bytes=path.stat().st_size,width=v['width'],height=v['height'],frames=nframes,seconds=nframes/25)
    print(name,fn,'decoded',flush=True)
assert len(sounds)==1
def small(a):return cv.resize(a,(135,240),interpolation=cv.INTER_AREA)
def montage(l,n,cols=7):
    while len(l)%cols:l.append(np.zeros_like(l[0]))
    cv.imwrite(f'tmp/{n}{ep}.jpg',np.vstack([np.hstack(l[i:i+cols]) for i in range(0,len(l),cols)]))
def mids():
    for c in cues:
        if c['text']:yield (c['start']+c['end'])//2,c
def thumbs():
    vid=cv.VideoCapture(str(folder/'phone.mp4'))
    m=dict(mids());cards=[];overview=[];plate=[];stills=[]
    check={a+(end-a)//2 for a,end in turns}
    picks=set([0,10,22,37,43,48,53,59,65,70,73,85,140,180])
    misses=[]
    last=-1
    for n in range(nframes):
        assert vid.grab()
        f=n-lead
        if n not in picks and f not in m and f not in check and f!=duration-72:continue
        a=vid.retrieve()[1]
        if n in picks:overview.append(small(a))
        if f in check:plate.append(small(a))
        if f in m:
            c=m[f]
            p=page_at(f)
            if p!=last:stills.append(small(a));last=p
            if c['speaker_id']!='narrator':
                cards.append(small(a))
                if not np.any(cv.absdiff(small(a),small(b.page(c['page'])))[:160]>70):misses.append(c['text'])
            elif not any(lo<=f<=hi for lo,hi in turns) and f<=duration-60:
                if np.mean(cv.absdiff(small(a),small(b.page(p)))[:160]>46)>.018:misses.append(c['text'])
    vid.release()
    montage(overview,'intro');montage(cards,'speech');montage(plate,'curl');montage(stills,'still')
    print(name,'dialogue samples',len(speech),'review',misses,flush=True)
    return misses
miss=thumbs()
def save(n,data):(folder/n).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
save('checks.json',dict(videos=checks,sourceAudio=str(voice.relative_to(R)),sourceSHA256=digest(voice),sameAudio=True,mp4AudioSHA256=sounds.pop(),decoded=True,spotCheckFlags=miss,fullListening=False,deviceTest=False))
save('timeline.json',dict(title=title,original= str(P.relative_to(R)),fps=25,voiceDelayFrames=lead,bookOpensBy=71,pages=[dict(page=i+1,source=str(files[i].relative_to(R)),start=at+lead if i else 0,turnBefore=[x+lead for x in turns[i-1]] if i else None) for i,(at,s) in enumerate(pages)],dialogue=[dict(id=c['id'],page=c['page']+1,start=c['start']+lead,end=c['end']+lead,head=anchor(c),speaker=c['speaker_id'],text=c['text'],ruby=[t['pinyin'] for t in c['tokens']]) for c in speech]))
