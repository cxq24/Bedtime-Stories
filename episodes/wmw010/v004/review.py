"""Checks the actual encoded files, every caption card, and the shared soundtrack."""
from pathlib import Path
import subprocess as sp,json,hashlib,sys
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;R=P.parents[2];D=R/'Outputs/2026-12-15/wmw010-v004'
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,digest
from gate import verify
from render import frame_at,LAYERS

def ff(args):return sp.check_output(['ffmpeg','-v','error',*map(str,args)])
def check():
 consistency=verify(P);tl=read(P/'audio/timeline.json');cues=read(P/'subtitles.ruby.json')['cues'];report={}
 files=['WMW010_v004.mp4','WMW010_v004_clean.mp4','watch.mp4']
 for name in files:
  f=D/name;probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]));v=next(x for x in probe['streams'] if x['codec_type']=='video');a=next(x for x in probe['streams'] if x['codec_type']=='audio')
  assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['r_frame_rate']=='25/1'
  assert [v['width'],v['height']]==([540,960] if name=='watch.mp4' else [1080,1920])
  assert a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==1
  assert int(v['nb_frames'])==round(tl['duration_s']*25)
  assert abs(float(v['duration'])-tl['duration_s'])<.041
  sp.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(f),'-f','null','-'],check=True)
  audiohash=hashlib.sha256(ff(['-i',f,'-map','0:a','-c:a','copy','-f','adts','-'])).hexdigest()
  report[name]=dict(sha256=digest(f),bytes=f.stat().st_size,width=v['width'],height=v['height'],fps=25,frames=int(v['nb_frames']),video_duration=float(v['duration']),audio_duration=float(a['duration']),audio_adts_sha256=audiohash,full_decode=True)
 assert len({report[x]['audio_adts_sha256'] for x in files})==1,'audio differs between variants'
 frames=[(c['start']+c['end'])//2 for c in cues]
 filt='+'.join('eq(n,'+str(f)+')' for f in frames)
 raw=ff(['-i',D/files[0],'-vf',f"select='{filt}',scale=360:640:flags=area",'-fps_mode','vfr','-f','rawvideo','-pix_fmt','rgb24','-'])
 decoded=np.frombuffer(raw,dtype=np.uint8).reshape(-1,640,360,3);assert len(decoded)==len(cues)
 errors=[];sheets=[]
 for i,(c,f,actual) in enumerate(zip(cues,frames,decoded,strict=True)):
  base=frame_at(f/25);layer=np.array(Image.open(LAYERS/f'{i}.png').convert('RGBA'));a=layer[:,:,3].astype(np.float32)/255
  expected=cv.blendLinear(base,np.ascontiguousarray(layer[:,:,:3]),1-a,a);expected=cv.resize(expected,(360,640),interpolation=cv.INTER_AREA)
  diff=np.mean(np.abs(actual.astype(np.float32)-expected.astype(np.float32)))
  assert diff<7,(c['id'],float(diff));errors.append(dict(id=c['id'],frame=f,time=f/25,mean_absolute_pixel_error=round(float(diff),4)))
  page=i//20
  if len(sheets)<=page:sheets.append(Image.new('RGB',(1440,3300),'#fff9ea'))
  x=i%4*360;y=i%20//4*660;sheets[page].paste(Image.fromarray(actual),(x,y+20));ImageDraw.Draw(sheets[page]).text((x+5,y+3),f'{i+1:02} {f/25:.2f}s',fill='#443629')
 for i,im in enumerate(sheets,1):im.save(P/f'checks/all-cards-{i}.jpg',quality=92)
 chosen=[0,5,10,18,20,27,33,44,48,60,69,75];phone=Image.new('RGB',(1440,1980),'white')
 for j,i in enumerate(chosen):x=j%4*360;y=j//4*660;phone.paste(Image.fromarray(decoded[i]),(x,y+20));ImageDraw.Draw(phone).text((x+4,y+3),f'{frames[i]/25:.2f}s',fill='black')
 phone.save(D/'phone.jpg',quality=92)
 # AAC is perceptually encoded, so compare decoded samples to the source FLAC.
 original=np.frombuffer(ff(['-i',P/'audio/dialogue.flac','-f','f32le','-']),'<f4')
 actual=np.frombuffer(ff(['-i',D/files[0],'-vn','-f','f32le','-']),'<f4');n=min(len(original),len(actual));corr=float(np.corrcoef(original[:n:8],actual[:n:8])[0,1]);assert corr>.98,corr
 result=dict(consistency=consistency,files=report,caption_cards=len(cues),caption_comparisons=errors,maximum_card_mean_error=max(x['mean_absolute_pixel_error'] for x in errors),same_encoded_soundtrack=True,audio_source_zero_offset_correlation=corr,tail_s=tl['tail_s'],human_listening='pending',dictionary_edition_and_sense_verification='pending',user_acceptance='pending',platform_publication='not_authorized_not_published')
 write(P/'checks/technical.json',result);write(D/'technical.json',result);print('VERIFIED',len(cues),'cards',corr,flush=True)
 return result
if __name__=='__main__':check()
