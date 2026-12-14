"""Use recorded takes unless the approved pronunciation input changed."""
from pathlib import Path
import asyncio, os, sys, subprocess as sp, numpy as np, edge_tts
from edge_tts import communicate
P=Path(__file__).resolve().parent
R=P.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,digest
A=P/'audio'
A.mkdir(exist_ok=True)
if os.getenv('SSL_CERT_FILE'):
    communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
SR=48000
def ff(args,buf=None):
    return sp.run(['ffmpeg','-loglevel','error','-y',*map(str,args)],input=buf,stdout=sp.PIPE,check=True).stdout

async def take(row,u):
    dst=A/(row['id']+'.mp3')
    data=dst.with_suffix('.json')
    v=u['voice']
    if dst.exists() and data.exists() and read(data)['tts']==row['tts'] and read(data)['voice']==v and read(data)['hash']==digest(dst):
        return dst,read(data)['boundaries']
    for n in range(10):
        try:
            com=edge_tts.Communicate(row['tts'],voice=v['id'],pitch=v['pitch'],volume=v['volume'],rate=v['rate'],boundary='WordBoundary',proxy=os.getenv('HTTPS_PROXY') or os.getenv('https_proxy'))
            parts=[];b=[]
            async for msg in com.stream():
                if msg['type']=='audio':parts.append(msg['data'])
                if msg['type']=='WordBoundary':b.append(msg)
            if not b or not parts:raise ValueError('missing timing or audio')
            dst.write_bytes(b''.join(parts))
            write(data,dict(tts=row['tts'],voice=v,boundaries=b,hash=digest(dst)))
            return dst,b
        except Exception as e:
            print(n,type(e).__name__,flush=True)
            if n==9:raise
            await asyncio.sleep(1+n*.3)

async def main():
    rows=read(P/'reading.json')
    validate(read(P/'script.snapshot.json'),rows)
    src=P.parent/'v001'
    tl=read(src/'audio/timeline.json')
    wav=np.frombuffer(ff(['-i',src/'audio/dialogue.wav','-f','f32le','-']),'<f4').copy()
    for i,(row,u) in enumerate(zip(rows,tl['units'],strict=True)):
        assert row['source']==u['source_text'] and row['id']==u['unit_id'] and row['speaker']==u['speaker']
        original=src/u['source_mp3']
        u['display']=row['display']
        if row['tts']!=u['text']:
            assert row['overrides']
            dst,b=await take(row,u)
            t=np.frombuffer(ff(['-i',dst,'-ar',SR,'-f','f32le','-']),'<f4').copy()
            ix=np.flatnonzero(abs(t)>max(.0025,abs(t).max()*.008))
            lo=max(0,int(ix[0]) - int(.08*SR))
            t=t[lo:ix[-1]+int(.14*SR)]
            t*=min(.1/np.sqrt(np.mean(t[abs(t)>.03*abs(t).max()]**2)),.7/abs(t).max())
            a=round(u['start_s']*SR)
            end=a+len(t)
            stop=round((tl['units'][i+1]['start_s'] if i+1<len(rows) else tl['duration_s'])*SR)
            if end>stop-.11*SR:raise ValueError(('take too long',i,end/SR,stop/SR))
            wav[a:stop]=0
            wav[a:end]=t
            u.update(text=row['tts'],end_s=end/SR,trim_start_s=lo/SR,boundaries=b,pause_after_s=(stop-end)/SR)
            original=dst
            print(row['id'],row['tts'],u['end_s'],flush=True)
        u['source_mp3']=str(original.relative_to(R))
        u['hash']=digest(original)
    ff(['-f','f32le','-ar',SR,'-ac',1,'-i','-','-c:a','flac',A/'dialogue.flac'],wav.tobytes())
    tl.update(reading_sha256=digest(P/'reading.json'),mix_sha256=digest(A/'dialogue.flac'),tail_s=tl['duration_s']-tl['units'][-1]['end_s'],spoken_duration_s=tl['units'][-1]['end_s']-.9)
    write(A/'timeline.json',tl)
asyncio.run(main())
