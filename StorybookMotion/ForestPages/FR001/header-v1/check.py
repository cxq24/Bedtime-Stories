"""Check just this candidate. Source is the previous episode, never the narration-free clean cut."""
from header import *
import hashlib,json
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def audio(fn):
    return hashlib.sha256(sp.check_output(['ffmpeg','-v','error','-i',str(fn),'-map','0:a','-c:a','copy','-f','adts','-'])).hexdigest()
def verify():
    base=audio('../initial-v1/video.mp4')
    result={}
    for name in ['phone','video']:
        path=HERE/(name+'.mp4')
        a,b2=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(path)]))['streams']
        assert a['codec_name']=='h264' and a['pix_fmt']=='yuv420p' and a['avg_frame_rate']=='25/1'
        assert a['width']==(540 if name=='phone' else 1080) and a['height']==(960 if name=='phone' else 1920)
        assert int(a['nb_frames'])==duration+lead and abs(float(b2['duration'])-(duration+lead)/25)<.025
        assert b2['codec_name']=='aac' and audio(path)==base
        assert path.stat().st_size<100*1024**2
        sp.run(['ffmpeg','-v','error','-xerror','-threads','3','-i',str(path),'-f','null','-'],check=True)
        result[name]=dict(file=path.name,bytes=path.stat().st_size,sha256=sha(path),frames=int(a['nb_frames']),decoded=True)
        print(name,'decoded, original audio identical',flush=True)
    assert len(turns)==21 and turns==[(z['turnBefore'][0]-lead,z['turnBefore'][1]-lead) for z in json.load(open('../initial-v1/timeline.json'))['pages'][1:]]
    assert ''.join(e[2].replace('/','') for e in events)==''.join(u['text'] for u in units if u['speaker_id']=='narrator')
    assert ''.join(c['text'] for c in speech)==''.join(u['text'] for u in units if u['speaker_id']!='narrator')
    assert all(state(f)[0]==None for c in speech for f in range(c['start'],c['end']))
    assert all(m.cue_at((c['start']+c['end'])//2,c['page']) is c for c in speech)
    video=cv.VideoCapture('phone.mp4')
    picks={lead+(s+e)//2 for s,e,q,n in events}
    picks.update(lead+(c['start']+c['end'])//2 for c in speech)
    picks.update(lead+round(s+(e-s)*k) for s,e in turns for k in (0,.28,.53,.75,1))
    picks.update(lead+((s+e)//2) for s,e in zip([20]+[t[1] for t in turns],[t[0] for t in turns]+[duration-60]))
    meta=[];watch={n:None for n in [0,35,57,70,71,75,130,178,245,365,375,385,645,680,1140,3470,3618,3622,3639,6150,6260,6670,6840,6874]}
    for n in range(duration+lead):
        assert video.grab()
        if n not in picks and n not in watch:continue
        img=video.retrieve()[1]
        if n in watch:watch[n]=cv.resize(img,(135,240),interpolation=3)
        f=n-lead
        if n in picks:
            h=cv.resize(mode(f),(540,108),interpolation=3)
            err=cv.absdiff(h,img[:108]).mean()
            assert err<9,(f,err)
            meta.append(float(err))
    video.release()
    cv.imwrite(str(temp/'watch.jpg'),np.vstack([np.hstack(list(watch.values())[i:i+6]) for i in range(0,len(watch),6)]))
    result.update(originalAudioSHA256=base,originalTurns=True,aperture=[56,224,1024,1776],headerSamples=len(meta),maxHeaderMeanAbsDifference=round(max(meta),2),frames=duration+lead,fps=25)
    (HERE/'checks.json').write_text(json.dumps(result,indent=2)+'\n')
    data=dict(leadFrames=lead,fps=25,headerEnd=Y,aperture=result['aperture'],title=m.title,story=m.name,
              narration=[dict(unit=n,start=s+lead,end=e+lead,lines=q.split('/')) for s,e,q,n in events],
              pages=[dict(page=i+1,source=str(m.files[i].relative_to(m.R)),topCrop=y,turnIn=[z+lead for z in turns[i-1]] if i else None) for i,y in enumerate(crop)],
              speech=[dict(page=c['page']+1,id=c['unit_id'],start=c['start']+lead,end=c['end']+lead,lines=[''.join(t['hanzi'] for t in row) for row in rows(idx[id(c)])]) for c in speech])
    (HERE/'timeline.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print('sampled',len(meta),'max err',max(meta),len(events),len(speech))
if __name__=='__main__':verify()
