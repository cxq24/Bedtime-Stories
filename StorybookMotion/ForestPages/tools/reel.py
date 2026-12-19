"""Run after rendering all four editions. Keep the first full spoken line of each."""
from pathlib import Path
import subprocess as sp
import os
os.chdir(Path(__file__).resolve().parents[1])
inputs, filters = [], []
streams = ''
for i,frames in enumerate([159,172,169,171]):
    duration=frames/25
    inputs += ['-threads','2','-t',str(duration),'-i',f'FR00{i+1}/initial-v1/video.mp4']
    filters += [f'[{i}:v]trim=end_frame={frames},setpts=PTS-STARTPTS[v{i}]',
                f'[{i}:a]atrim=duration={duration},asetpts=PTS-STARTPTS,afade=t=out:st={duration-.08:.2f}:d=0.08[a{i}]']
    streams += f'[v{i}][a{i}]'
filters.append(streams+'concat=n=4:v=1:a=1[v][a]')
sp.run(['ffmpeg','-y','-v','error',*inputs,'-filter_complex',';'.join(filters),'-map','[v]','-map','[a]','-r','25','-c:v','libx264','-preset','veryfast','-threads','3','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','144k','-movflags','+faststart','openings.mp4'],check=True)
sp.run('ffmpeg -v error -xerror -threads 3 -i openings.mp4 -f null -'.split(),check=True)
