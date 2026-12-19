"""Verify both margin exports against the approved master, at each speech cue and turn."""
from pathlib import Path
import hashlib
import json
import subprocess as sp
import sys
import cv2 as cv
import numpy as np
from fractions import Fraction
from page_margin import D, layout

def audio(file):
    data=sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(file),'-map','0:a','-c:a','copy','-f','adts','-'])
    return hashlib.sha256(data).hexdigest()

def read_samples(path, marks, divisor):
    terms=list(f'eq(n\\,{k})' for k in marks)
    # Keep expression depth below FFmpeg's parser limit for long episodes.
    expr='+'.join('('+'+'.join(terms[i:i+20])+')' for i in range(0,len(terms),20))
    sw,sh=1080//divisor,1920//divisor
    vf=f'select={expr},scale={sw}:{sh}:flags=area'
    data=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','4','-i',str(path),
                          '-filter_threads','2','-vf',vf,'-fps_mode','vfr','-pix_fmt','bgr24','-f','rawvideo','-',
                          '-map','0:a','-f','null','-'])
    return np.frombuffer(data,'uint8').reshape(len(marks),sh,sw,3)

def audit(ep,proof,version='header-v6'):
    cv.setNumThreads(1)
    d=D/f'FR{ep:03}'
    src=d/'header-v1'
    dest=d/version
    left,top,width,height=layout(ep,version)
    bounds=(left,top,width,height)
    assert width*16==height*9 and all(v%2==0 for v in bounds)
    # Preserve the exact paper edges if they fall between quarter-resolution pixels.
    divisor=4 if all(v%4==0 for v in bounds) else 2
    x,y,w,h=(v//divisor for v in bounds)
    scale=Fraction(width,1080)
    header=round(216*scale)
    t=json.loads((src/'timeline.json').read_text())
    checks=json.loads((src/'checks.json').read_text())
    frames=checks.get('videos',checks)['video']['frames']
    nar=t['narration']
    dialogue=t.get('dialogue',t.get('speech'))
    turns=[p['turnIn'] for p in t['pages'][1:]]
    cues=[(s['start']+s['end'])//2 for s in nar+dialogue]
    marks=sorted(set([24,187,frames-5]+cues+[(a+b)//2 for a,b in turns]))
    old=read_samples(src/'phone.mp4',marks,divisor)
    sha=audio(src/'video.mp4')
    # FR005 onward uses the final mix with paper sounds in header-v1.
    if ep <= 4:
        assert sha==audio(d/'initial-v1/video.mp4')
    assert sha==audio(src/'phone.mp4')
    for name in ('video','phone'):
        recorded=checks.get('videos',checks)[name]
        assert hashlib.sha256((src/(name+'.mp4')).read_bytes()).hexdigest()==recorded['sha256']
    result=dict(episode=d.name,sourceMaster='../header-v1/video.mp4',audioSHA256=sha,
                audioCopied=True,narrationSamples=len(nar),dialogueSamples=len(dialogue),
                turnSamples=len(turns),fps=25,frames=frames,videos={},fullListening=False,deviceTest=False)
    for kind,ratio in [('phone',2),('video',1)]:
        file=dest/(kind+'.mp4')
        v,a=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))['streams']
        assert [v['width'],v['height']]==[1080//ratio,1920//ratio]
        assert (v['codec_name'],v['avg_frame_rate'],v['pix_fmt'],int(v['nb_frames']))==('h264','25/1','yuv420p',frames)
        if version in ('header-v5','header-v6'):
            assert v['display_aspect_ratio']=='9:16' and v['sample_aspect_ratio']=='1:1'
        assert a['codec_name']=='aac' and audio(file)==sha and abs(float(a['duration'])-frames/25)<0.08
        assert abs(float(a['start_time'])-float(v['start_time']))<0.04
        data=read_samples(file,marks,divisor)
        assert data[:,:11].std(axis=0).mean()<3 and data[:,-11:].std(axis=0).mean()<3
        assert data[:,:,:6].std(axis=0).mean()<3 and data[:,:,-6:].std(axis=0).mean()<3
        errors=[]; full=[]
        for ref,img in zip(old,data):
            ref=cv.resize(ref,(w,h),interpolation=cv.INTER_AREA)
            diff=cv.absdiff(ref,img[y:y+h,x:x+w])
            errors.append(diff[:round(header/divisor)].mean())
            full.append(diff.mean())
        print(ep,kind,len(marks),round(max(errors),2),round(max(full),2),flush=True)
        assert max(errors)<12 and max(full)<8
        result['videos'][kind]=dict(file=file.name,bytes=file.stat().st_size,frames=frames,
            sha256=hashlib.sha256(file.read_bytes()).hexdigest(),decoded=True,
            maxHeaderMeanError=round(max(errors),3),maxPictureMeanError=round(max(full),3),
            size=[v['width'],v['height']],seconds=float(v['duration']),audioSeconds=float(a['duration']))
    t['masterToOutput']=dict(master=[1080,1920],scale=[scale.numerator,scale.denominator],
        offset=[left,top],pageBounds=[left,top,left+width,top+height],
        headerY=[top,top+header],coordinates='Source geometry is in master pixels. Apply scale then offset. Times are unchanged.')
    for key,record in [('timeline',t),('checks',result)]:
        (dest/(key+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    if proof:
        selection=[24,cues[len(nar)],187,sum(turns[0])//2,cues[len(nar)-1]]
        cv.imwrite(str(proof/f'frames{ep}.jpg'),np.hstack([data[marks.index(i)] for i in selection]))

if __name__=='__main__':
    audit(int(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None,
          sys.argv[3] if len(sys.argv)>3 else 'header-v6')
