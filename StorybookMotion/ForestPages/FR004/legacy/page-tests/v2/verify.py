"""Compare speech/blank pages against the final compressed masters, plus audio identity."""
from render import *
import hashlib
import json

def audio_digest(path):
    data=sp.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c:a','copy','-f','adts','-'])
    return hashlib.sha256(data).hexdigest()

def verify(path,original):
    assert audio_digest(path)==original
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(path)]))['streams']
    v,a=streams
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and a['codec_name']=='aac'
    assert int(v['nb_frames'])==STOP+OFFSET and v['avg_frame_rate']=='25/1'
    assert abs(float(v['duration'])-float(a['duration']))<.01
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
    print(path.name,v['width'],v['height'],v['duration'],'audio same',flush=True)

def inspect_frames(path):
    # A card would create a large difference from a blank illustration in the upper half.
    picks={(c['start']+c['end'])//2:c['speaker_id']!='narrator' for c in CUES}
    picks.update({b:False for _,b in TURNS})
    vid=cv.VideoCapture(str(path))
    counts={True:0,False:0}
    def upper(im):
        return cv.resize(cv.cvtColor(im,cv.COLOR_BGR2GRAY),(270,480),interpolation=cv.INTER_AREA)[21:194,24:-24]
    for f in range(-OFFSET,STOP):
        assert vid.grab()
        if f not in picks: continue
        i=sum(f>=hi for lo,hi in TURNS)
        u=upper(vid.retrieve()[1])
        expected=base.page(i)
        if i<len(TURNS) and TURNS[i][0]<f<TURNS[i][1]:
            a,b=TURNS[i]
            t=(f-a)/(b-a)
            expected=base.turn(bend(expected,t),base.page(i+1),t)
        diff=cv.absdiff(u,upper(expected))
        changed=np.count_nonzero(diff>29)/diff.size
        assert changed>.045 if picks[f] else changed<.02,(f,picks[f],changed)
        counts[picks[f]]+=1
    print('Dialogue and clean samples:',counts,flush=True)
    vid.release()

if __name__=='__main__':
    orig=audio_digest(HERE.parent/'FR004-turn.mp4')
    print(orig)
    for path in [HERE/'FR004-paper.mp4',HERE/'FR004-paper-phone.mp4']:
        verify(path,orig)
        inspect_frames(path)
