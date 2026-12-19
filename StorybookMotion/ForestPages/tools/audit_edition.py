"""Run python audit_edition.py N after encoding a single fixed-header episode."""
from edition import *
import hashlib,shutil
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def audio(fn):return hashlib.sha256(sp.check_output(['ffmpeg','-v','error','-i',str(fn),'-map','0:a','-c:a','copy','-f','adts','-'])).hexdigest()
def verify():
    base=audio(HERE.parent/'initial-v1'/'video.mp4') if ep<5 else audio(HERE/'video.mp4')
    if ep<5:
        original=json.loads((HERE.parent/'initial-v1'/'timeline.json').read_text())
        assert turns==[tuple(k-lead for k in p['turnBefore']) for p in original['pages'][1:]]
    data=dict(episode=m.name,title=m.title,fps=25,voiceOffset=lead,frames=duration+lead,
        headerHeight=Y,aperture=[56,A,1024,bottom],
        narration=[dict(unit=units[n-1]['unit_id'],start=s+lead,end=e+lead,lines=block.split('/')) for s,e,block,n in events],
        pages=[dict(page=p+1,source=str(file.relative_to(m.R)),scaledSize=viewport(p)[:2],cropOrigin=viewport(p)[2:],turnIn=[a+lead for a in turns[p-1]] if p else None) for p,file in enumerate(m.files)],
        dialogue=[dict(unit=c['unit_id'],speaker=c['speaker_id'],page=c['page']+1,start=c['start']+lead,end=c['end']+lead,tip=project(c['page'],*position(c)[2:4]),lines=[''.join(t['hanzi'] for t in r) for r in rows(idx[id(c)])],ruby=[t['pinyin'] for t in c['tokens']]) for c in speech])
    if ep>=6:
        for row,beat in zip(data['pages'],m.beats,strict=True):
            row.update(action=beat[2],artKey=beat[0],sourceCrop=m.raw_crop(beat[0]))
        data.update(opening=m.hook,firstFullPage=71,sourceAudioSHA256=digest(m.voice),
                    originalUnits=len(units),originalFrames=duration)
    result={'audioSHA256':base,'audioSource':str((m.voice if ep>=5 else HERE.parent/'initial-v1'/'video.mp4').relative_to(m.R)),
            'audioCopied':ep<5,'introFrames':71,'episode':m.name,'originalTurns':ep<5,'videos':{}}
    assert all(not state(f)[0] for c in speech for f in range(c['start'],c['end']))
    assert all(m.cue_at((c['start']+c['end'])//2,c['page']) is c for c in speech)
    assert all(''.join(''.join(x['hanzi'] for x in r) for r in rows(idx[id(c)]))==c['text'] for c in speech)
    assert ''.join(x[2].replace('/','') for x in events)==''.join(plain(u) for u in units if u['speaker_id']=='narrator')
    assert all(0<=p['cropOrigin'][0]<=p['scaledSize'][0]-968 and 0<=p['cropOrigin'][1]<=p['scaledSize'][1]-1552 for p in data['pages'])
    print('timeline',ep,len(data['pages']),len(events),len(speech),flush=True)
    for name in ['phone','video']:
        path=HERE/(name+'.mp4')
        v,a=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(path)]))['streams']
        assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['avg_frame_rate']=='25/1'
        assert v['width']==(540 if name=='phone' else 1080) and v['height']==(960 if name=='phone' else 1920)
        assert int(v['nb_frames'])==duration+lead and abs(float(a['duration'])-(duration+lead)/25)<.025
        assert a['codec_name']=='aac' and audio(path)==base and a['sample_rate']=='48000'
        assert path.stat().st_size<100*1024**2
        sp.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(path),'-f','null','-'],check=True)
        result['videos'][name]=dict(file=path.name,bytes=path.stat().st_size,sha256=digest(path),frames=int(v['nb_frames']),decoded=True)
        print(ep,name,'decoded',flush=True)
    video=cv.VideoCapture(str(HERE/'phone.mp4'))
    picks={lead+(s+e)//2 for s,e,q,n in events}
    picks.update(lead+(c['start']+c['end'])//2 for c in speech)
    picks.update(lead+round(s+(e-s)*k) for s,e in turns for k in (0,.28,.53,.75,1))
    mids=sorted(lead+((s+e)//2) for s,e in zip([20]+[t[1] for t in turns],[t[0] for t in turns]+[duration-60]))
    picks.update(mids)
    samples=[];show=set([0,12,29,40,51,63,71,85,105,lead+events[0][0]+7,lead+duration-90,lead+duration-30])
    show.update(lead+(s+z)//2 for s,z in turns[:2]);show.update(mids)
    show.update(lead+(c['start']+c['end'])//2 for c in speech)
    frames=[];error=[]
    for n in range(duration+lead):
        assert video.grab()
        if n not in picks and n not in show:continue
        a=video.retrieve()[1];f=n-lead
        if n in show: frames.append(cv.resize(a,(108,192),interpolation=3))
        if n in picks:
            h=cv.resize(mode(f),(540,108),interpolation=3)
            err=cv.absdiff(h,a[:108]).mean();error.append(float(err))
            assert err<10,(n,err)
    video.release()
    while len(frames)%8:frames.append(np.zeros_like(frames[0]))
    cv.imwrite(str(temp/f'final{ep}.jpg'),np.vstack([np.hstack(frames[j:j+8]) for j in range(0,len(frames),8)]))
    result.update(headerSamples=len(error),maxHeaderMeanAbsDifference=round(max(error),3),fullListening=False,deviceTest=False)
    (HERE/'checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    (HERE/'timeline.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print('verified',ep,len(error),max(error),flush=True)
if __name__=='__main__':verify()
