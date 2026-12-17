"""Decode every frame. Compare subtitle regions to the clean version across all cues."""
from paint import *
import hashlib
R=D/'review'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def scan(file,extract):
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,codec_type,width,height,pix_fmt,nb_frames,duration,r_frame_rate','-of','json',str(file)]))['streams']
 video,audio=info
 assert audio['codec_name']=='aac' and abs(float(audio['duration'])-168.36)<.025
 assert video['codec_name']=='h264' and video['nb_frames']=='4209' and video['r_frame_rate']=='25/1' and video['pix_fmt']=='yuv420p'
 assert video['width']==(540 if 'phone' in file.name else 1080)
 assert b'moov' in file.open('rb').read(4096)
 cmd=['ffmpeg','-v','error','-xerror','-threads','3','-i',str(file),'-filter_threads','1','-map','0:a','-f','null','-','-map','0:v']
 if extract:
  arr=np.frombuffer(sp.check_output(cmd+['-vf','scale=90:160:flags=area,format=gray','-f','rawvideo','-']),dtype=np.uint8).reshape(4209,160,90)
  np.save(R/(file.stem+'.npy'),arr)
 else:sp.run(cmd+['-f','null','-'],check=True)
 print(file,info,flush=True)
 return {'streams':info,'sha256':digest(file),'bytes':file.stat().st_size}
def check():
 for a in json.loads((A/'manifest.json').read_text())['files']:assert digest(D/a['file'])==a['sha256']
 out={}
 for k in ('art','phone','read'):
  p=D/'films'/('FR004-'+k+'.mp4')
  out[k]=scan(p,k!='read')
 x=np.load(R/'FR004-art.npy',mmap_mode='r');y=np.load(R/'FR004-phone.npy',mmap_mode='r')
 scores=[]
 for i,c in enumerate(cuts):
  p=np.asarray(Image.open(R/f'cards/{i}.png').getchannel('A').resize((90,160)))
  mask=p>180
  q=53+(c['end']+c['start'])//2
  scores.append(float(np.abs(x[q][mask].astype(float)-y[q][mask]).mean()))
 print('reading cards',len(scores),'smallest average difference',min(scores))
 assert len(scores)==93 and min(scores)>8
 out['checks']={'duration':168.36,'story_frame_offset':53,'verified_source_files':len(json.loads((A/'manifest.json').read_text())['files']),'decoded_frames_per_copy':4209,'sampled_cards':len(scores)}
 (D/'films'/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':check()
