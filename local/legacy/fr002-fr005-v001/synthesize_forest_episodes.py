"""仅用于复现 FR002–005 v001。新制作从 workbench/README.md 和 local/picturebook/ 进入。"""
from pathlib import Path
import asyncio, json, os, re, subprocess
import numpy as np
import edge_tts
import edge_tts.communicate as communicate

ROOT = Path(__file__).resolve().parents[3]
REPO = ROOT
DATA = json.loads((REPO/'docs/story-development/forest-residents/结构化JSON/series_v001.json').read_text(encoding='utf-8'))
MANIFEST = json.loads((REPO/'03_素材与参数/角色库/manifest.json').read_text(encoding='utf-8'))
ROLES = {r['name']:r for r in MANIFEST['characters']}
ROLES_BY_ID = {r['id']:r for r in MANIFEST['characters']}
ROLES['旁白'] = ROLES_BY_ID['narrator']
SR = 48000
PROXY = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
if os.environ.get('SSL_CERT_FILE'):
    communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
SEM = asyncio.Semaphore(3)

def tts_text(text):
    return text.replace('“','').replace('”','').replace('「','').replace('」','')

def decode(path):
    raw=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(path),'-ac','1','-ar',str(SR),'-f','f32le','-'])
    return np.frombuffer(raw,dtype='<f4').copy()

def trim_normalize(wave):
    peak=float(np.max(np.abs(wave)))
    active=np.flatnonzero(np.abs(wave)>max(.0025,peak*.008))
    if not len(active): raise RuntimeError('empty TTS audio')
    lo=max(0,int(active[0]) - int(.08*SR)); hi=min(len(wave),int(active[-1])+int(.14*SR))
    wave=wave[lo:hi]
    rms=float(np.sqrt(np.mean(wave[np.abs(wave)>peak*.03]**2)))
    wave*=min(.10/max(.001,rms),.70/max(.001,float(np.max(np.abs(wave)))))
    return wave,lo/SR

async def synth_one(root, ep, i, u):
    role=ROLES[u['speaker']]
    cfg=role['voice']
    text=tts_text(u['text'])
    out=root/'audio'/'phrases'/f"{i+1:03d}_{u['id']}.mp3"
    meta_path=out.with_suffix('.json')
    async with SEM:
        if out.exists() and meta_path.exists():
            meta=json.loads(meta_path.read_text(encoding='utf-8'))
            wave,_=trim_normalize(decode(out))
            return i,wave,meta
        for attempt in range(8):
            try:
                c=edge_tts.Communicate(text,voice=cfg['id'],rate=cfg.get('rate','+0%'),pitch=cfg.get('pitch','+0Hz'),volume=cfg.get('volume','+0%'),proxy=PROXY,boundary='WordBoundary',connect_timeout=20,receive_timeout=90)
                bounds=[]
                with out.with_suffix('.partial').open('wb') as f:
                    async for m in c.stream():
                        if m['type']=='audio': f.write(m['data'])
                        elif m.get('type')=='WordBoundary': bounds.append(m)
                out.with_suffix('.partial').replace(out)
                wave,trim_start=trim_normalize(decode(out))
                ident=role.get('identity') or {}; ref=ident.get('reference') or {}
                meta={'utterance_id':u['id'],'speaker':u['speaker'],'role_id':role['id'],'source_text':u['text'],'tts_text':text,'voice':cfg,'image_identity':ref.get('path'),'source_mp3':str(out.relative_to(root)),'trim_start_s':trim_start,'boundaries':bounds,'review_status':'generated_candidate_human_listening_pending'}
                meta_path.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
                print(f"{ep['id']} {i+1:02}/{len(ep['utterances'])} {u['id']} {len(wave)/SR:.2f}s",flush=True)
                return i,wave,meta
            except Exception as exc:
                if attempt==7: raise
                print(f"RETRY {ep['id']} {u['id']} attempt={attempt+1}: {type(exc).__name__}",flush=True)
                await asyncio.sleep(min(2+attempt*2,12))

def write_wav(path, data):
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','pcm_s24le',str(path)],input=data.astype('<f4').tobytes(),check=True)

async def synth_episode(ep):
    root=REPO/'episodes'/ep['id'].lower()/'v001'
    (root/'audio/phrases').mkdir(parents=True,exist_ok=True)
    results=await asyncio.gather(*(synth_one(root,ep,i,u) for i,u in enumerate(ep['utterances'])))
    results.sort(key=lambda x:x[0])
    cursor=.9; chunks=[np.zeros(round(.9*SR),dtype=np.float32)]; units=[]
    for i,w,meta in results:
        u=ep['utterances'][i]; start=cursor; end=start+len(w)/SR
        next_speaker=ep['utterances'][i+1]['speaker'] if i+1<len(ep['utterances']) else None
        pause=.58 if next_speaker and next_speaker!=u['speaker'] else .32
        units.append({'unit_id':u['id'],'speaker':u['speaker'],'speaker_id':meta['role_id'],'source_text':u['text'],'text':meta['tts_text'],'start_s':round(start,6),'end_s':round(end,6),'pause_after_s':pause,'source_mp3':meta['source_mp3'],'voice':meta['voice'],'trim_start_s':meta['trim_start_s'],'boundaries':meta['boundaries']})
        chunks.extend([w,np.zeros(round(pause*SR),dtype=np.float32)])
        cursor=end+pause
    tail=8.0; chunks.append(np.zeros(round(tail*SR),dtype=np.float32)); mix=np.concatenate(chunks)
    wav=root/'audio/dialogue.wav'; write_wav(wav,mix)
    mp3=root/'audio/dialogue.mp3'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(wav),'-c:a','libmp3lame','-b:a','192k',str(mp3)],check=True)
    voices={u['speaker']:ROLES[u['speaker']]['voice'] for u in ep['utterances']}
    timeline={'status':'render_candidate_human_listening_pending','series':'森林居民','episode_id':ep['id'],'episode_title':ep['title'],'source_path':'docs/story-development/forest-residents/结构化JSON/series_v001.json','sample_rate':SR,'channels':1,'fps':25,'duration_s':round(len(mix)/SR,4),'spoken_duration_s':round(cursor-.9,4),'tail_s':tail,'word_alignment':'Edge TTS WordBoundary offsets adjusted by trim_start_s','voice_cast':voices,'units':units}
    (root/'audio/timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f"COMPLETE {ep['id']} {len(units)} units {len(mix)/SR:.2f}s",flush=True)

async def main():
    for ep in DATA['episodes']:
        if ep['id'] in {'FR002','FR003','FR004','FR005'}:
            await synth_episode(ep)

asyncio.run(main())
