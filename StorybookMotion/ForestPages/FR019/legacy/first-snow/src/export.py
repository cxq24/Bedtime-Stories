from film import *
from render import panel
V=ROOT/'review'
V.mkdir(exist_ok=True)
F=ROOT/'films'
F.mkdir(exist_ok=True)
titles=['FirstSnow','FirstSnow-read']
boundary=770
def part(n):
 start,end=[(0,boundary),(boundary,N)][n]
 labels=[(c,panel(c)) for c in json.loads((ROOT/'art/cues.json').read_text())]
 def encoder(s):
  return sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','25','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-maxrate','3200k','-bufsize','5500k','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-color_primaries','bt709','-color_trc','bt709','-g','50',str(V/f'{s}{n}.mp4')],stdin=sp.PIPE)
 clean,read=[encoder(s) for s in titles]
 for j in range(start,end):
  t=(j-50)/25
  im=stage(t)
  clean.stdin.write(im.tobytes())
  for c,p in labels:
   if c['start']<=j<c['end']:
    h,w=p.shape[:2];x=(W-w)//2;y=64
    if 8.08<=t<12.32 or 46.68<=t<50.05:y=H-h-76
    blend(im[y:y+h,x:x+w],p[:,:,2::-1],p[:,:,3])
  read.stdin.write(im.tobytes())
  if not j%100:print(n,j,flush=True)
 for a in (clean,read):
  a.stdin.close()
  if a.wait():raise RuntimeError(n)
def mux():
 from audio_mix import soundtrack
 soundtrack()
 for name in titles:
  L=V/(name+'.txt')
  L.write_text(''.join(f"file '{name}{i}.mp4'\n" for i in range(2)))
  sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(L),'-i',str(V/'sound.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(F/(name+'.mp4'))],check=True)
if __name__=='__main__':
 for op in sys.argv[1:] or ['0','1','mix']:
  if op=='mix':mux()
  else:part(int(op))
