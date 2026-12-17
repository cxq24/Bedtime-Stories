from audio_mix import read
from actors import *
import hashlib
def sha(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
 src=json.loads((ROOT/'art/sources.json').read_text())
 for f in src['sources']:
  assert sha(ROOT/f['local'])==f['sha256']
 original=read(A/'orig19.m4a')[:int(56.32*48000)]
 report=[]
 for path in sorted((ROOT/'films').glob('*.mp4')):
  streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
  v,a=streams
  assert v['codec_name']=='h264' and a['codec_name']=='aac'
  assert v['pix_fmt']=='yuv420p' and v['avg_frame_rate']=='25/1'
  assert int(v['nb_frames'])==1465
  assert abs(float(v['duration'])-58.6)<.01 and abs(float(a['duration'])-58.6)<.02
  z=path.read_bytes()
  assert 0<z.index(b'moov')<z.index(b'mdat')
  sp.run(['ffmpeg','-threads','2','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
  test=read(path)[96000:96000+len(original)]
  corr=float(np.corrcoef(test,original)[0,1]);assert corr>.985
  data=dict(file=path.name,resolution=[v['width'],v['height']],frames=1465,duration=58.6,decode=True,faststart=True,sound_correlation=round(corr,6),sha256=sha(path))
  print(data,flush=True);report.append(data)
 (ROOT/'checks.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
