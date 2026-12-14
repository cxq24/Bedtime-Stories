"""Build review materials and decode both entire encoded videos."""
import sys,subprocess as sp,numpy as np
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent
R=P.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import digest,read,write
from gate import verify
D=R/'Outputs/2026-12-14/fr002-v003'
result=dict(review=verify(P),files={},listening='pending',dictionary='pending')
cues=read(P/'subtitles.ruby.json')['cues']
layers=Path(sys.argv[1])
mids={(c['start']+c['end'])//2:i for i,c in enumerate(cues)}
contact=Image.new('RGB',(360*4,640*4))
album=Image.new('RGB',(180*10,320*10))
picks=[1,2.8,6.2,12.2,34.45,42,48.7,56.2,77.8,93.9,98.3,104.7,111,130.8,150.1,153.5]
for suffix in ('','_clean'):
    video=D/('FR002_v003'+suffix+'.mp4')
    meta=__import__('json').loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_frames,channels,sample_rate','-of','json',video]))['streams']
    v,a=meta
    assert (v['width'],v['height'],v['r_frame_rate'],v['codec_name'],a['codec_name'],a['sample_rate'])==(1080,1920,'25/1','h264','aac','48000')
    assert abs(float(v['duration'])-float(a['duration']))<.04
    result['files'][video.name]=dict(sha256=digest(video),streams=meta)
    sp.run(['ffmpeg','-v','error','-xerror','-i',video,'-map','0:a','-f','null','-'],check=True)
    pipe=sp.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',video,'-an','-vf','scale=360:640:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
    errors=[]
    for n in range(int(v['nb_frames'])):
        img=Image.frombytes('RGB',(360,640),pipe.stdout.read(360*640*3))
        if suffix:continue
        if n in mids:
            i=mids[n]
            album.paste(img.resize((180,320)),(i%10*180,i//10*320))
            expected=np.array(Image.open(layers/f'{i}.png').resize((360,390)))
            pixels=expected[:,:,3]>225
            dev=np.abs(np.array(img)[:390].astype(float)-expected[:,:,:3])
            errors.append(round(dev[pixels].mean(),2))
        for j,t in enumerate(picks):
            if n==round(t*25):contact.paste(img,(j%4*360,j//4*640))
    assert not pipe.stdout.read() and pipe.wait()==0
    if not suffix:
        print('encoded overlay',len(errors),max(errors),flush=True)
        assert len(errors)==len(cues) and max(errors)<14
        result.update(encoded_card_count=len(errors),overlay_mean_absolute_errors=errors)
        contact.save(D/'phone.jpg',quality=94)
        album.save(P/'checks/all-cards.jpg',quality=91)
write(P/'checks/technical.json',result)
