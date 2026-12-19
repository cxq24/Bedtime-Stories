"""First dialogue and first complete narration unit, at playback speed."""
from pathlib import Path
import os,subprocess as sp
os.chdir(Path(__file__).resolve().parents[1])
ins=[];fx=[];pairs=''
for i,n in enumerate([388,346,319,377]):
    t=n/25
    ins+=['-threads','2','-t',str(t),'-i',f'FR00{i+2}/header-v1/phone.mp4']
    fx.extend([f'[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]',f'[{i}:a]atrim=duration={t},asetpts=PTS-STARTPTS,afade=t=out:st={t-.09:.2f}:d=0.08[a{i}]'])
    pairs+=f'[v{i}][a{i}]'
fx.append(pairs+'concat=n=4:v=1:a=1[v][a]')
sp.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fx),'-map','[v]','-map','[a]','-r','25','-c:v','libx264','-threads','2','-pix_fmt','yuv420p','-preset','veryfast','-crf','17','-c:a','aac','-b:a','144k','-movflags','+faststart','header-openings.mp4'],check=True)
sp.run('ffmpeg -v error -xerror -threads 2 -i header-openings.mp4 -f null -'.split(),check=True)
