import os
from pathlib import Path
import hashlib,json,subprocess as sp, numpy as np
from PIL import ImageDraw,ImageFont
import render as r
D=r.D;O=D/'repo-delivery';O.mkdir(exist_ok=True)
source=Path(os.environ['FR009_PRIVATE_MASTER']).resolve()
LIMIT=11900000
def ff(x,**kw):return sp.run(['ffmpeg','-hide_banner','-v','error','-y',*map(str,x)],check=True,**kw)
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def budget(seq,out,bps):
 main=['-f','concat','-safe','0','-i',seq]
 vc=['-vf',f'fps=25,trim=end_frame={r.N},setpts=N/(25*TB),scale=out_color_matrix=bt709,format=yuv420p',
     '-c:v','libx264','-tune','stillimage','-preset','fast','-b:v',f'{bps}k','-threads','3']
 p=O/('pass-'+out.stem)
 ff(main+['-map','0:v:0']+vc+['-an','-pass','1','-passlogfile',p,'-f','null','/dev/null'])
 ff(main+['-i',r.V,'-map','0:v:0','-map','1:a:0']+vc+['-pass','2','-passlogfile',p,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart','-t',str(r.N/25),out])
 assert out.stat().st_size<LIMIT,(out,out.stat().st_size)
def probe(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]))
def audio(z):return sp.check_output(['ffmpeg','-v','error','-i',str(z),'-map','0:a:0','-c:a','copy','-f','adts','pipe:1'])
def verify(out,wh):
 q=probe(out); v,a=q['streams'];assert (v['width'],v['height'])==wh and v['r_frame_rate']=='25/1' and int(v['nb_frames'])==r.N
 assert abs(float(q['format']['duration'])-r.N/25)<.023 and (a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',1)
 assert audio(out)==audio(r.V)
 ff(['-xerror','-threads','3','-i',out,'-f','null','-'])
 return dict(resolution=wh,frames=r.N,bytes=out.stat().st_size,sha256=sha(out),exact_source_AAC=True,full_decode=True)
primary=O/'FR009_v001.mp4';clean=O/'FR009_v001_clean.mp4';watch=O/'watch.mp4'
print('Encoding repository-size full-resolution copy',flush=True)
if not primary.exists(): budget(D/'plates'/'sequence.ffconcat',primary,435)
q={primary.name:verify(primary,(1080,1920))}
pts=[(l+h)//2 for l,h in zip(r.CUT,r.CUT[1:])]
ref=r.frames(source,pts).astype(np.float32);got=r.frames(primary,pts).astype(np.float32)
delta=np.abs(ref-got).mean(axis=(1,2,3))
assert float(max(delta))<9,delta
q[primary.name]['downsampled_shot_mean_abs_pixel_delta_vs_private_master']=list(map(float,delta))
print('Main repository copy verified',q[primary.name],flush=True)
ff(['-i',source,'-vf',f'fps=25,tpad=stop_mode=clone:stop=2,trim=end_frame={r.N},setpts=N/(25*TB),scale=540:960:flags=lanczos','-c:v','libx264','-crf','22','-c:a','copy','-movflags','+faststart',watch])
q[watch.name]=verify(watch,(540,960))
(O/'video-checks.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
print('Mobile preview verified',q[watch.name],flush=True)
if not clean.exists():
 seq,_=r.build(True);budget(seq,clean,415)
q[clean.name]=verify(clean,(1080,1920))
(O/'video-checks.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
print('Clean repository copy verified',q[clean.name],flush=True)
