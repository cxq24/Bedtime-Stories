"""Generate FR003’s 29 complete utterances with the unchanged library cast."""
from pathlib import Path
import asyncio, os, sys, subprocess as sp, math, ssl
import numpy as np,edge_tts
import edge_tts.communicate as communicate
P=Path(__file__).resolve().parent;R=P.parents[2];SR=48000
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,digest,han
A=P/'audio';A.mkdir(exist_ok=True)
TAKES=A/'takes';TAKES.mkdir(exist_ok=True)
ROLE={'旁白':'narrator','小乌鸦':'young_crow','栗栗':'lili','皮皮':'pipi','灰灰':'huihui'}
communicate.SSL_CTX=ssl.create_default_context(cafile=os.getenv('SSL_CERT_FILE') or '/etc/ssl/certs/ca-certificates.crt')
def ff(args,buf=None):return sp.run(['ffmpeg','-v','error','-y',*map(str,args)],input=buf,stdout=sp.PIPE,check=True).stdout
SEM=asyncio.Semaphore(5)
async def take(row,voice):
 dst=TAKES/(row['id']+'.mp3');meta=dst.with_suffix('.json')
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
    if n==3:
     if row['speaker']!='灰灰':raise
     # Preserve the locked multilingual voice rather than substitute a speaker.
     old_audio=P.parent/'v001'/'audio'
     oldtake=next((old_audio/'phrases').glob("*_"+row['id']+".json"))
     d=read(oldtake)
     if d['tts_text']!=row['tts'] or any(d['voice'][k]!=voice[k] for k in voice):raise
     print('prior locked take retained',row['id'],flush=True)
     return oldtake.with_suffix('.mp3'),d['boundaries']
    await asyncio.sleep(1+n)
async def main():
 rows=read(P/'reading.json');src=read(P/'script.snapshot.json');validate(src,rows)
 cast={c['id']:{k:c['voice'][k] for k in ('id','rate','pitch','volume')} for c in read(P/'voice_cast.json')}
 results=await asyncio.gather(*(take(r,cast[ROLE[u['speaker']]]) for r,u in zip(rows,src['utterances'],strict=True)))
 chunks=[np.zeros(round(.92*SR),dtype='<f4')];cursor=len(chunks[0]);units=[]
 for i,(r,u,(dst,bound)) in enumerate(zip(rows,src['utterances'],results,strict=True)):
  assert ''.join(filter(han,''.join(b['text'] for b in bound)))==''.join(filter(han,r['tts'])), (r['id'],bound)
  raw=np.frombuffer(ff(['-i',dst,'-ac',1,'-ar',SR,'-f','f32le','-']),'<f4').copy()
  ix=np.flatnonzero(abs(raw)>max(.0025,abs(raw).max()*.008));lo=max(0,int(ix[0]) - round(.08*SR));hi=min(len(raw),int(ix[-1])+round(.14*SR))
  raw=raw[lo:hi];active=raw[abs(raw)>abs(raw).max()*.03]
  raw*=min(.10/np.sqrt(np.mean(active**2)),.70/abs(raw).max())
  start=cursor/SR;chunks.append(raw);cursor+=len(raw);end=cursor/SR
  nxt=ROLE[src['utterances'][i+1]['speaker']] if i+1<len(rows) else None
  pause=.36 if nxt==ROLE[u['speaker']] else .62
  if i in (9,10,12,14,15,19):pause+=.24
  units.append(dict(unit_id=r['id'],speaker=r['speaker'],speaker_id=ROLE[u['speaker']],source_text=r['source'],display=r['display'],text=r['tts'],voice=cast[ROLE[u['speaker']]],start_s=start,end_s=end,trim_start_s=lo/SR,boundaries=bound,source_mp3=str(dst.relative_to(R)),hash=digest(dst),pause_after_s=pause,performance='旁白温暖；小乌鸦由炫耀、慌张转为主动帮忙，末句轻声。表演实际效果待听审。'))
  if nxt is not None:chunks.append(np.zeros(round(pause*SR),dtype='<f4'));cursor+=len(chunks[-1])
 duration=math.ceil((cursor/SR+8.04)*25)/25;chunks.append(np.zeros(round(duration*SR)-cursor,dtype='<f4'))
 mix=np.concatenate(chunks);ff(['-f','f32le','-ar',SR,'-ac',1,'-i','-','-c:a','flac',A/'dialogue.new.flac'],mix.astype('<f4').tobytes())
 write(A/'timeline.new.json',dict(source_path='docs/story-development/forest-residents/结构化JSON/series_v001.json',duration_s=duration,fps=25,sample_rate=SR,reading_sha256=digest(P/'reading.json'),mix_sha256=digest(A/'dialogue.new.flac'),tail_s=duration-units[-1]['end_s'],units=units))
 (A/'dialogue.new.flac').replace(A/'dialogue.flac')
 (A/'timeline.new.json').replace(A/'timeline.json')
 print('MIX',duration,'seconds',flush=True)
asyncio.run(main())
