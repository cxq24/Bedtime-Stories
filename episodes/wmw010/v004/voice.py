"""Generate this story's 22 complete utterances with the unchanged library cast."""
from pathlib import Path
import asyncio, os, sys, subprocess as sp, math
import numpy as np,edge_tts
from edge_tts import communicate
P=Path(__file__).resolve().parent;R=P.parents[2];SR=48000
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,digest
A=P/'audio';A.mkdir(exist_ok=True)
if os.getenv('SSL_CERT_FILE'):communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
def ff(args,buf=None):return sp.run(['ffmpeg','-v','error','-y',*map(str,args)],input=buf,stdout=sp.PIPE,check=True).stdout
SEM=asyncio.Semaphore(3)
async def take(row,voice):
 dst=A/(row['id']+'.mp3');meta=dst.with_suffix('.json')
 if dst.exists() and meta.exists():
  d=read(meta)
  if d['tts']==row['tts'] and d['voice']==voice and d['hash']==digest(dst):return dst,d['boundaries']
 async with SEM:
  for n in range(4):
   try:
    stream=edge_tts.Communicate(row['tts'],voice=voice['id'],rate=voice['rate'],pitch=voice['pitch'],volume=voice['volume'],boundary='WordBoundary',proxy=os.getenv('HTTPS_PROXY') or os.getenv('https_proxy'),connect_timeout=15,receive_timeout=60)
    data=[];bound=[]
    async for x in stream.stream():
     if x['type']=='audio':data.append(x['data'])
     if x['type']=='WordBoundary':bound.append(x)
    if not data or not bound:raise ValueError('no audio or timing')
    dst.write_bytes(b''.join(data));write(meta,dict(tts=row['tts'],voice=voice,boundaries=bound,hash=digest(dst)))
    print('recorded',row['id'],voice['id'],flush=True);return dst,bound
   except Exception as e:
    print('retry',row['id'],type(e).__name__,str(e)[:150],flush=True)
    if n==3:raise
    await asyncio.sleep(1+n)
async def main():
 rows=read(P/'reading.json');src=read(P/'script.snapshot.json');validate(src,rows)
 cast={c['id']:{k:c['voice'][k] for k in ('id','rate','pitch','volume')} for c in read(P/'voice_cast.json')}
 results=await asyncio.gather(*(take(r,cast[u['speaker_id']]) for r,u in zip(rows,src['utterances'],strict=True)))
 chunks=[np.zeros(round(.92*SR),dtype='<f4')];cursor=len(chunks[0]);units=[]
 for i,(r,u,(dst,bound)) in enumerate(zip(rows,src['utterances'],results,strict=True)):
  raw=np.frombuffer(ff(['-i',dst,'-ac',1,'-ar',SR,'-f','f32le','-']),'<f4').copy()
  ix=np.flatnonzero(abs(raw)>max(.0025,abs(raw).max()*.008));lo=max(0,int(ix[0]) - round(.08*SR));hi=min(len(raw),int(ix[-1])+round(.14*SR))
  raw=raw[lo:hi];active=raw[abs(raw)>abs(raw).max()*.03]
  raw*=min(.10/np.sqrt(np.mean(active**2)),.70/abs(raw).max())
  start=cursor/SR;chunks.append(raw);cursor+=len(raw);end=cursor/SR
  nxt=src['utterances'][i+1]['speaker_id'] if i+1<len(rows) else None
  pause=.36 if nxt==u['speaker_id'] else .62
  if i in (9,10,12,14,15,19):pause+=.24
  units.append(dict(unit_id=r['id'],speaker=r['speaker'],speaker_id=u['speaker_id'],source_text=r['source'],display=r['display'],text=r['tts'],voice=cast[u['speaker_id']],start_s=start,end_s=end,trim_start_s=lo/SR,boundaries=bound,source_mp3=str(dst.relative_to(R)),hash=digest(dst),pause_after_s=pause,performance='旁白温暖；团团由着急转为难过并表达边界；松鸦由回避转为低头认错，不夸张羞辱。'))
  if nxt is not None:chunks.append(np.zeros(round(pause*SR),dtype='<f4'));cursor+=len(chunks[-1])
 duration=math.ceil((cursor/SR+8.04)*25)/25;chunks.append(np.zeros(round(duration*SR)-cursor,dtype='<f4'))
 mix=np.concatenate(chunks);ff(['-f','f32le','-ar',SR,'-ac',1,'-i','-','-c:a','flac',A/'dialogue.flac'],mix.astype('<f4').tobytes())
 write(A/'timeline.json',dict(source_path='docs/story-development/mother-west-wind/结构化JSON/series_v001.json',duration_s=duration,fps=25,sample_rate=SR,reading_sha256=digest(P/'reading.json'),mix_sha256=digest(A/'dialogue.flac'),tail_s=duration-units[-1]['end_s'],units=units))
 print('MIX',duration,'seconds',flush=True)
asyncio.run(main())
