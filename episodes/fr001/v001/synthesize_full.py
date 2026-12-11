from pathlib import Path
import asyncio, json, math, os, re, subprocess
import numpy as np
import edge_tts
import edge_tts.communicate as communicate

ROOT = Path(__file__).resolve().parent
SRC = json.loads((ROOT / "series_v001.json").read_text(encoding="utf-8"))
EP = next(e for e in SRC["episodes"] if e["id"] == "FR001")
SR = 48000
PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
if os.environ.get("SSL_CERT_FILE"):
    communicate._SSL_CTX.load_verify_locations(cafile=os.environ["SSL_CERT_FILE"])
VOICES = {
    "旁白": {"voice":"zh-CN-XiaoxiaoNeural","rate":"+0%","pitch":"-2Hz","role_id":"narrator","status":"approved"},
    "皮皮": {"voice":"zh-CN-YunxiaNeural","rate":"+0%","pitch":"+0Hz","role_id":"pipi","status":"approved"},
    "团团": {"voice":"zh-CN-liaoning-XiaobeiNeural","rate":"+0%","pitch":"+0Hz","role_id":"tuantuan","status":"user_approved_preserved"},
}
SEM = asyncio.Semaphore(3)

def strip_quote_marks(text):
    return text.replace("“","").replace("”","").replace("「","").replace("」","")

def ffdecode(path):
    raw = subprocess.check_output([
        "ffmpeg","-hide_banner","-loglevel","error","-i",str(path),
        "-ac","1","-ar",str(SR),"-f","f32le","-"
    ])
    return np.frombuffer(raw,dtype="<f4").copy()

async def synth_one(i,u):
    speaker=u["speaker"];cfg=dict(VOICES[speaker])
    if u.get("delivery_hint")=="小声":
        cfg.update({"rate":"-6%","pitch":"-2Hz","volume":"-5%"})
    text=strip_quote_marks(u["text"])
    out=ROOT/"audio"/"phrases"/f"{i+1:03d}_{u['id']}.mp3"
    meta_path=out.with_suffix(".json")
    async with SEM:
        for attempt in range(4):
            try:
                communicator_instance=edge_tts.Communicate(
                    text,voice=cfg["voice"],rate=cfg["rate"],pitch=cfg["pitch"],volume=cfg["volume"] if "volume" in cfg else "+0%",
                    proxy=PROXY,boundary="WordBoundary",connect_timeout=20,receive_timeout=90
                )
                bounds=[]
                with out.with_suffix(".partial").open("wb") as f:
                    async for m in communicator_instance.stream():
                        if m["type"]=="audio":f.write(m["data"])
                        elif m.get("type")=="WordBoundary":bounds.append(m)
                out.with_suffix(".partial").replace(out)
                wave=ffdecode(out)
                peak=float(np.max(np.abs(wave)))
                active=np.flatnonzero(np.abs(wave)>max(.0025,peak*.008))
                if not len(active):raise RuntimeError(f"empty audio {u['id']}")
                trim_start=max(0,int(active[0])-int(.08*SR))
                trim_end=min(len(wave),int(active[-1])+int(.14*SR))
                wave=wave[trim_start:trim_end]
                active_wave=wave[np.abs(wave)>peak*.03]
                rms=float(np.sqrt(np.mean(active_wave**2)))
                wave*=min(.10/max(.001,rms),.70/max(.001,float(np.max(np.abs(wave)))))
                meta={
                    "utterance_id":u["id"],"speaker":speaker,"speaker_id":cfg["role_id"],
                    "original_text":u["text"],"tts_text":text,"delivery_hint":u.get("delivery_hint"),
                    "voice":cfg["voice"],"rate":cfg["rate"],"pitch":cfg["pitch"],"volume":cfg.get("volume","+0%"),
                    "source_mp3":str(out.relative_to(ROOT)),"trim_start_s":trim_start/SR,
                    "boundaries":bounds
                }
                meta_path.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
                print(f"OK {i+1:02}/{len(EP['utterances'])} {u['id']} {len(wave)/SR:.2f}s",flush=True)
                return i,wave,meta
            except Exception:
                if attempt==3:raise
                await asyncio.sleep(1+attempt)

def write_wav(path,data):
    subprocess.run([
        "ffmpeg","-hide_banner","-loglevel","error","-y","-f","f32le","-ar",str(SR),"-ac","1",
        "-i","pipe:0","-c:a","pcm_s24le",str(path)
    ],input=data.astype("<f4").tobytes(),check=True)

async def main():
    (ROOT/"audio"/"phrases").mkdir(parents=True,exist_ok=True)
    results=await asyncio.gather(*(synth_one(i,u) for i,u in enumerate(EP["utterances"])))
    results.sort(key=lambda r:r[0])
    chunks=[np.zeros(round(.9*SR),dtype=np.float32)]
    cursor=.9;units=[];all_text=""
    for i,wave,meta in results:
        u=EP["utterances"][i]
        start=cursor;end=start+len(wave)/SR
        pause=.58 if i+1<len(EP["utterances"]) and EP["utterances"][i+1]["speaker"]!=u["speaker"] else .32
        if u.get("delivery_hint")=="小声":pause=.45
        units.append({
            "unit_id":u["id"],"speaker_id":meta["speaker_id"],"speaker":u["speaker"],
            "source_text":u["text"],"text":meta["tts_text"],"delivery_hint":u.get("delivery_hint"),
            "start_s":round(start,6),"end_s":round(end,6),"pause_after_s":pause,
            "source_mp3":meta["source_mp3"],"voice":meta["voice"],"rate":meta["rate"],
            "pitch":meta["pitch"],"trim_start_s":meta["trim_start_s"],"boundaries":meta["boundaries"]
        })
        chunks.extend([wave,np.zeros(round(pause*SR),dtype=np.float32)])
        cursor=end+pause
        all_text+=meta["tts_text"]
    tail=8.0
    chunks.append(np.zeros(round(tail*SR),dtype=np.float32))
    mix=np.concatenate(chunks)
    write_wav(ROOT/"audio"/"dialogue.wav",mix)
    duration=len(mix)/SR
    timeline={
        "status":"full_script_voice_generated_for_user_review","series":"森林居民",
        "episode_id":"FR001","episode_title":EP["title"],"source_path":"docs/story-development/forest-residents/结构化JSON/series_v001.json",
        "source_git_blob_sha":"5a14b16ee60f1824453b3cf72f5f6c3875a528e3",
        "sample_rate":SR,"channels":1,"fps":25,"duration_s":round(duration,4),
        "spoken_duration_s":round(cursor-.9,4),"tail_s":tail,"word_alignment":"Edge TTS WordBoundary offsets adjusted by trim_start_s",
        "voice_cast":VOICES,"units":units
    }
    (ROOT/"audio"/"timeline.json").write_text(json.dumps(timeline,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    subprocess.run([
        "ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(ROOT/"audio"/"dialogue.wav"),
        "-c:a","libmp3lame","-b:a","192k",str(ROOT/"audio"/"dialogue.mp3")
    ],check=True)
    print(f"COMPLETE {len(units)} utterances, {len(all_text)} spoken chars, {duration:.2f}s",flush=True)

asyncio.run(main())
