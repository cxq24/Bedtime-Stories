"""Master without typography, 25 fps. Frame 0 corresponds to f=-53."""
from motion import *
import time
from concurrent.futures import ThreadPoolExecutor
def render():
 (D/'review').mkdir(exist_ok=True)
 (D/'films').mkdir(exist_ok=True)
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr24','-video_size','1080x1920','-framerate','25','-i','-','-filter_threads','1','-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','3','-preset','veryfast','-g','75','-crf','16','-maxrate','3980k','-bufsize','7100k','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(D/'review/clean.mp4')]
 proc=sp.Popen(cmd,stdin=sp.PIPE)
 start=time.monotonic()
 with ThreadPoolExecutor(2) as pool:
  for a in range(-53,4156,12):
   frames=pool.map(scene,range(a,min(a+12,4156)))
   for frame in frames:proc.stdin.write(frame)
   if (a+53)%240==0:print(a+53,round(time.monotonic()-start,1),flush=True)
 proc.stdin.close()
 if proc.wait():raise RuntimeError('encode failed')
if __name__=='__main__':render()
