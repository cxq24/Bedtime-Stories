import asyncio,json,os,hashlib,subprocess,math
from pathlib import Path
import numpy as np
import edge_tts,edge_tts.communicate as communicate

OUT=Path(__file__).resolve().parents[1];SR=48000
def ff(*a):return subprocess.check_output(['ffmpeg','-v','error',*map(str,a)])
async def main():
    if os.environ.get('SSL_CERT_FILE'):communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
    proxy=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    units=json.loads((OUT/'narration-units.json').read_text())
    chunks=[np.zeros(round(.08*SR),dtype=np.float32)];cursor=.08;timeline=[]
    for u in units:
        # Same approved voice; mild prosody changes are synthesized, never time-stretched.
        cfg={'voice':'zh-CN-XiaoxiaoNeural','rate':'+0%','pitch':'-2Hz','volume':'+0%'}
        if u['speaker']=='pipi':cfg.update(rate='+3%',pitch='+9Hz')
        elif u['speaker']=='lili':cfg.update(rate='+0%',pitch='+3Hz')
        if u['id'] in ('u014',):cfg.update(rate='+4%',pitch='+7Hz')
        p=OUT/'audio/source'/f"{u['id']}.mp3";meta=p.with_suffix('.json')
        digest=hashlib.sha256(json.dumps({'text':u['text'],**cfg},ensure_ascii=False,sort_keys=True).encode()).hexdigest()
        if not (p.exists() and meta.exists() and json.loads(meta.read_text()).get('fingerprint')==digest):
            for attempt in range(3):
                try:
                    boundaries=[]
                    with p.open('wb') as f:
                        tts=edge_tts.Communicate(u['text'],**cfg,proxy=proxy,boundary='WordBoundary',connect_timeout=15,receive_timeout=45)
                        async for m in tts.stream():
                            if m['type']=='audio':f.write(m['data'])
                            else:boundaries.append(m)
                    assert p.stat().st_size
                    meta.write_text(json.dumps({'fingerprint':digest,'text':u['text'],'config':cfg,'boundaries':boundaries},ensure_ascii=False,indent=2));break
                except Exception:
                    if attempt==2:raise
                    await asyncio.sleep(attempt+1)
        metadata=json.loads(meta.read_text())
        raw=np.frombuffer(ff('-i',p,'-ac','1','-ar',SR,'-f','f32le','-'),dtype='<f4').copy()
        peak=np.max(np.abs(raw));idx=np.flatnonzero(np.abs(raw)>max(.0025,peak*.008));assert idx.size
        a=max(0,int(idx[0])-round(.075*SR));b=min(len(raw),int(idx[-1])+round(.12*SR));sample=raw[a:b]
        active=sample[np.abs(sample)>np.max(np.abs(sample))*.03];rms=np.sqrt(np.mean(active**2));sample*=min(.115/rms,.75/np.max(np.abs(sample)))
        duration=len(sample)/SR;words=[]
        for m in metadata['boundaries']:
            if m['type']!='WordBoundary':continue
            x=m['offset']/1e7-a/SR;y=x+m['duration']/1e7
            words.append({'text':m['text'],'start_s':max(cursor,cursor+x),'end_s':min(cursor+duration,cursor+y)})
        timeline.append({**u,'start_s':cursor,'end_s':cursor+duration,'source':str(p.relative_to(OUT)),'source_trim_start_s':a/SR,'word_boundaries':words,'config':cfg})
        chunks.extend([sample,np.zeros(round(u['pause_after_s']*SR),dtype=np.float32)])
        cursor+=duration+u['pause_after_s'];print(u['id'],u['speaker'],round(duration,2),u['text'],flush=True)
    total=math.ceil(cursor*25)/25;chunks.append(np.zeros(max(0,round((total-cursor)*SR)),dtype=np.float32))
    tmp=OUT/'audio/voice_raw.f32';np.concatenate(chunks).astype('<f4').tofile(tmp)
    ff('-y','-f','f32le','-ar',SR,'-ac','1','-i',tmp,'-af','highpass=f=65,equalizer=f=3200:t=q:w=0.8:g=-2','-c:a','pcm_s16le',OUT/'audio/voice.wav');tmp.unlink()
    (OUT/'voice-timeline.json').write_text(json.dumps({'duration_s':total,'fps':25,'sample_rate':SR,'voice':{'voice':'zh-CN-XiaoxiaoNeural','rate':'normal baseline 0%; dialogue +0 to +4%','emotional_style_api':False},'units':timeline},ensure_ascii=False,indent=2))
    plan=json.loads((OUT/'storyboard.draft.json').read_text())
    for s in plan['shots']:
        us=[u for u in units if u['shot_id']==s['id']]
        s['text']=''.join(u['text'] for u in us)
        s['source_ranges']=[{'unit_id':u['id'],'start_char':0,'end_char':len(u['text'])} for u in us]
    plan.update(cover_title='皮皮小桥让路',cover_title_lines=['皮皮小桥','让路'])
    (OUT/'storyboard.draft.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))
    print('VOICE_COMPLETE',total,flush=True)
asyncio.run(main())
