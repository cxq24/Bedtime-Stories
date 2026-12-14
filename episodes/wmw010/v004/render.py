"""WMW010-specific camera, clue-leaf movement, canopy breeze and encoded layers."""
from pathlib import Path
import json,sys,subprocess as sp,math,argparse
import cv2 as cv,numpy as np
from PIL import Image,ImageOps
P=Path(__file__).resolve().parent;R=P.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from motion import camera,ease
from rigs import Rig
RIG=Rig()
cv.setNumThreads(1)
W,H,FPS=1080,1920,25
SH=json.loads((P/'staging.json').read_text());TL=json.loads((P/'audio/timeline.json').read_text());DURATION=TL['duration_s']
CUES=json.loads((P/'subtitles.ruby.json').read_text())['cues']
WORK=R/'work/wmw010-v004';LAYERS=WORK/'layers'
BG={}
def load(id):
 if id not in BG:
  file='D_background' if id=='D' else id
  BG[id]=np.array(ImageOps.fit(Image.open(P/f'images/{file}.png').convert('RGB'),(W,H),method=Image.Resampling.LANCZOS))
 return BG[id]
leaf=Image.open(P/'images/leaf.png').convert('RGBA')
leaf=leaf.crop(leaf.getbbox());leaf.thumbnail((100,142),Image.Resampling.LANCZOS)

def alpha(frame,pic,x,y):
 arr=np.array(pic);h,w=arr.shape[:2];x=round(x-w/2);y=round(y-h/2)
 x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(H,y+h)
 if x1<=x0 or y1<=y0:return
 a=arr[y0-y:y1-y,x0-x:x1-x,3:4].astype(np.float32)/255
 region=frame[y0:y1,x0:x1]
 region[:]=np.uint8(region*(1-a)+arr[y0-y:y1-y,x0-x:x1-x,:3]*a)

def draw(idx,t):
 row=SH[idx];end=SH[idx+1][0] if idx+1<len(SH) else DURATION
 z,dx,dy=camera(row,end,t)
 mat=np.array([[z,0,3*dx],[0,z,3*dy]])
 scene=RIG.scene(row[1],load(row[1]),t)
 frame=cv.warpAffine(scene,mat,(W,H),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
 # Wind affects only the upper foliage, away from faces, baskets and lettering.
 top=frame[:390];m=np.float32([[1,0,2.1*math.sin(t*.72)],[0,1,1.2*math.sin(t*.53)]])
 shifted=cv.warpAffine(top,m,(W,390),borderMode=cv.BORDER_REFLECT_101)
 edge=np.repeat(np.clip((390-np.arange(390,dtype=np.float32))/100,0,1)[:,None],W,axis=1)*.75
 top[:]=cv.blendLinear(top,shifted,1-edge,edge)
 if row[1]=='D':
  # One clue leaf, only during its real spoken action. No decorative extra leaves.
  q=min(1,max(0,(t-47.88)/(50.72-47.88)))
  x=260+62*math.sin(q*math.pi)-170*ease((q-.67)/.33)
  y=385+202*q**.95
  sprite=leaf.rotate(-18+34*math.sin(q*math.pi*2),resample=Image.Resampling.BICUBIC,expand=True)
  alpha(frame,sprite,3*(z*x+dx),3*(z*y+dy))
 return frame

def frame_at(t):
 idx=max(i for i,r in enumerate(SH) if r[0]<=t)
 frame=draw(idx,t)
 # Four frames for each change. Do not overlay old dialogue pointers.
 if idx and t<SH[idx][0]+.16:
  old=draw(idx-1,SH[idx][0]-.04);a=ease((t-SH[idx][0]+.04)/.20)
  cv.addWeighted(frame,a,old,1-a,0,frame)
 if t>DURATION-1.35:
  cv.convertScaleAbs(frame,dst=frame,alpha=1-.96*ease((t-DURATION+1.35)/1.35))
 return frame

def layer_events():
 events={0:'empty.png',round(DURATION*25):'empty.png'}
 for i,c in enumerate(CUES):
  if c['dots'] and (not i or CUES[i-1]['unit_id']!=c['unit_id']):
   for j in range(1,4):events[max(CUES[i-1]['end'] if i else 0,c['start']-8+2*j)]=f'{i}_intro{j}.png'
  events[c['start']]=f'{i}.png';events[c['end']]='empty.png'
 return sorted(events.items())

def encoder(path,w,h):
 return sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','25','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=sp.PIPE)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--sample',action='store_true');args=ap.parse_args()
 start,end=(28.4,59.2) if args.sample else (0,DURATION)
 label='sample' if args.sample else 'full';w,h=(540,960) if args.sample else (W,H)
 clean=encoder(WORK/(label+'_clean_silent.mp4'),w,h);burn=encoder(WORK/(label+'_silent.mp4'),w,h)
 ev=layer_events();ei=0;current=None;overlay=None
 for f in range(round(start*25),round(end*25)):
  t=f/25;frame=frame_at(t)
  clean.stdin.write(memoryview(cv.resize(frame,(w,h),interpolation=cv.INTER_AREA) if args.sample else frame))
  while ei+1<len(ev) and ev[ei+1][0]<=f:ei+=1
  if current!=ev[ei][1]:
   current=ev[ei][1];overlay=np.array(Image.open(LAYERS/current).convert('RGBA'));a=overlay[:,:,3].astype(np.float32)/255;rgb=np.ascontiguousarray(overlay[:,:,:3])
  frame=cv.blendLinear(frame,rgb,1-a,a)
  burn.stdin.write(memoryview(cv.resize(frame,(w,h),interpolation=cv.INTER_AREA) if args.sample else frame))
  if f%250==0:print(label,round(t,2),'/',end,flush=True)
 clean.stdin.close();burn.stdin.close()
 if clean.wait() or burn.wait():raise RuntimeError('encoder failed')
 audio=WORK/(label+'.m4a')
 sp.run(['ffmpeg','-v','error','-y','-ss',str(start),'-t',str(end-start),'-i',str(P/'audio/dialogue.flac'),'-c:a','aac','-b:a','160k',str(audio)],check=True)
 for suffix in ('','_clean'):
  sp.run(['ffmpeg','-v','error','-y','-i',str(WORK/(label+suffix+'_silent.mp4')),'-i',str(audio),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',str(WORK/(label+suffix+'.mp4'))],check=True)
 print('DONE',label,flush=True)
if __name__=='__main__':main()
