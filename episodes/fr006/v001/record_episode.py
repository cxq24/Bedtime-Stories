"""Record only after user has explicitly authorized sending FR006 dialogue to Edge TTS."""
from pathlib import Path
import argparse, asyncio, ssl, os, sys, subprocess as sp, math
import numpy as np
import edge_tts
import edge_tts.communicate as com
D=Path(__file__).resolve().parent;R=D.parents[2];A=D/'audio'; TAKES=A/'takes'; SR=48000
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,digest,han
P=argparse.ArgumentParser()
P.add_argument('--approved-edge-tts',action='store_true')
P.add_argument('--preflight',action='store_true')
args=P.parse_args()
if not args.approved_edge_tts:raise SystemExit('No external recording requested: explicit Edge TTS approval is required.')
com.SSL_CTX=ssl.create_default_context(cafile=os.getenv('SSL_CERT_FILE') or '/etc/ssl/certs/ca-certificates.crt')
TAKES.mkdir(parents=True,exist_ok=True)
def ff(args,buf=None):return sp.run(['ffmpeg','-hide_banner','-v','error','-y',*map(str,args)],input=buf,stdout=sp.PIPE,check=True).stdout
sem=asyncio.Semaphore(3)
async def record(row,voice):
 dst=TAKES/(row['id']+'.mp3');info=dst.with_suffix('.json')
 if dst.is_file() and info.is_file():
  met=read(info)
  if met['tts']==row['tts'] and met['voice']==voice and digest(dst)==met['hash']:return dst,met['boundaries']
 async with sem:
  for attempt in range(3):
   try:
    q=edge_tts.Communicate(row['tts'],voice=voice['id'],rate=voice['rate'],pitch=voice['pitch'],volume=voice['volume'],boundary='WordBoundary',
     proxy=os.getenv('HTTPS_PROXY') or os.getenv('https_proxy'),connect_timeout=15,receive_timeout=30)
    pcm=[];bound=[]
    async for x in q.stream():
     if x['type']=='audio':pcm.append(x['data'])
     if x['type']=='WordBoundary':bound.append(x)
    if not pcm or not bound:raise ValueError('no voice or timing')
    hit=''.join(x['text'] for x in bound)
    if list(filter(han,hit))!=list(filter(han,row['tts'])):raise ValueError(('TTS boundary text does not match input',row['id'],hit))
    dst.write_bytes(b''.join(pcm));write(info,dict(tts=row['tts'],voice=voice,boundaries=bound,hash=digest(dst)))
    print(row['id'],voice['id'],'recorded',flush=True);return dst,bound
   except Exception as e:
    print(row['id'],type(e).__name__,str(e)[:190],flush=True)
    if attempt==2:raise
    await asyncio.sleep(attempt+1)
def wood_double():
 count=round(.192*SR); t=np.arange(count)/SR
 # Tiny dry wooden friction effect, not a bird recording: recurring exact pair.
 env=np.sin(np.pi*np.minimum(1,t/.192))**2
 phase=2*np.pi*(2070*t-420*t**2/.192)
 tone=.017*env*(np.sin(phase)+.21*np.sin(phase*1.38+.9))
 silence=np.zeros(round(.14*SR))
 return np.concatenate((tone,silence,tone*.83)).astype('<f4')
async def main():
 shots=read(D/'script.snapshot.json');rows=read(D/'reading.json');validate(shots,rows)
 roles={'小工蜂':'young_worker_bee','蜂姐姐':'bee_sister','旁白':'narrator'}
 cfg={x['id']:{k:x['voice'][k] for k in ('id','rate','pitch','volume')} for x in read(D/'voice_cast.json')}
 ix=[0,2,4] if args.preflight else range(len(rows))
 if args.preflight:
  for i in ix:
   z=rows[i]
   p,_=await record(z,cfg[roles[z['speaker']]])
   ss=ff(['-i',p,'-ac',1,'-ar',SR,'-f','f32le','-']); assert len(ss)>SR//8
  print('Three locked voice responses contain audio and exact transcript boundaries, not certification of spoken pronunciation.')
  return
 serial=await asyncio.gather(*(record(r,cfg[roles[r['speaker']]]) for r in rows))
 intro=np.zeros(round(1.05*SR),dtype='<f4')
 buf=[intro];pos=len(intro);units=[];effects=[]
 for i,(r,(src,bound)) in enumerate(zip(rows,serial,strict=True)):
  role=roles[r['speaker']];pcm=np.frombuffer(ff(['-i',src,'-ac',1,'-ar',SR,'-f','f32le','-']),'<f4').copy()
  inds=np.flatnonzero(np.abs(pcm)>max(.0025,np.abs(pcm).max()*.008))
  lo=max(0,int(inds[0])-round(.075*SR));hi=min(len(pcm),int(inds[-1])+round(.135*SR))
  wave=pcm[lo:hi];p=wave[np.abs(wave)>np.abs(wave).max()*.03]
  wave*=min(.09/np.sqrt(np.mean(p**2)),.66/np.abs(wave).max())
  start=pos/SR;pos+=len(wave);end=pos/SR;buf.append(wave)
  nxt=roles[rows[i+1]['speaker']] if i+1<len(rows) else None
  p0=(.33 if role==nxt else .56)
  if i in {2,6,11,14,17,18}:p0+=.13
  pause_samples=0
  if nxt:
   gap=np.zeros(round(p0*SR),dtype='<f4')
   if i in (4,16,20):
    a=np.zeros(round(.20*SR),dtype='<f4');s=wood_double()
    effects.append(dict(id='wood_pair_01',after=r['id'],start_s=end+len(a)/SR,end_s=end+(len(a)+len(s))/SR))
    gap=np.concatenate((a,s,gap))
   pause_samples=len(gap);pos+=pause_samples;buf.append(gap)
  units.append(dict(unit_id=r['id'],speaker=r['speaker'],speaker_id=role,source_text=r['source'],display=r['display'],text=r['tts'],
    voice=cfg[role],start_s=start,end_s=end,trim_start_s=lo/SR,boundaries=bound,source_mp3=str(src.relative_to(R)),hash=digest(src),pause_after_s=pause_samples/SR))
 length=math.ceil((pos/SR+8.04)*25)/25;buf.append(np.zeros(round(length*SR)-pos,dtype='<f4'))
 raw=np.concatenate(buf).astype('<f4').tobytes()
 ff(['-f','f32le','-ar',SR,'-ac',1,'-i','-','-c:a','flac',A/'dialogue.flac'],raw)
 ff(['-i',A/'dialogue.flac','-ac',1,'-ar',SR,'-c:a','aac','-b:a','160k','-movflags','+faststart',A/'dialogue-aac.m4a'])
 ff(['-f','f32le','-ar',SR,'-ac',1,'-i','-',A/'wood-pair-01.wav'],wood_double().tobytes())
 write(A/'timeline.json',dict(source_path='docs/story-development/forest-residents/结构化JSON/series_v001.json',duration_s=length,fps=25,
    sample_rate=SR,reading_sha256=digest(D/'reading.json'),mix_sha256=digest(A/'dialogue.flac'),tail_s=length-units[-1]['end_s'],units=units,effects=effects))
 print('Full timeline',length,'seconds',len(units),'units; exact voices and transcript boundaries; waiting auditory review.')

asyncio.run(main())
