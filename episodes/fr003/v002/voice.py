"""Carry forward verified-identical FR003 v001 Edge TTS takes and real word timing.

Use the existing 48 kHz PCM dialogue rather than transcoding old MP3 into another
lossy codec. Match all 29 takes back to the authority and pad silence to a frame.
Repeat: PYTHONPATH=../deps python3 episodes/fr003/v002/voice.py
"""
from pathlib import Path
import sys,subprocess as sp,math
P=Path(__file__).resolve().parent
R=P.parents[2]
A=P/'audio'; A.mkdir(exist_ok=True)
OLD=P.parent/'v001'
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,digest,han
rows=read(P/'reading.json');ep=read(P/'script.snapshot.json')
validate(ep,rows)
cast={c['id']:c['voice'] for c in read(P/'voice_cast.json')}
old=read(OLD/'audio/timeline.json')
fields=('id','rate','pitch','volume')
notes={
  'u001':'急着炫耀，先抛出问句', 'u009':'故意拉长，话被落桶动作截断', 'u014':'停顿后为自己辩解',
  'u021':'简短平和地问', 'u022':'开始承担责任', 'u026':'真心感谢，不用说教腔',
  'u029':'小声带一点开心，不突然提高音量',
}
for u,r in zip(old['units'],rows,strict=True):
 assert (u['unit_id'],u['speaker'],u['source_text'],u['text'])==(r['id'],r['speaker'],r['source'],r['tts']), u['unit_id']
 assert all(u['voice'][k]==cast[u['speaker_id']][k] for k in fields),u['unit_id']
 assert ''.join(filter(han,''.join(b['text'] for b in u['boundaries'])))==''.join(filter(han,r['tts'])),u['unit_id']
 fp=OLD/u['source_mp3']
 u.update(source_mp3=str(fp.relative_to(R)),hash=digest(fp),display=r['display'],asset_provenance='FR003 v001 原始 Edge-TTS take；复用非新合成',performance_intent=notes.get(r['id'].split('_')[-1],'自然说述，依画面情节和实测停顿留白'))
raw=OLD/'audio/dialogue.wav'
probe=sp.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=duration_ts,sample_rate,channels','-of','csv=p=0',raw],text=True)
sr,channels,samples=map(int,probe.strip().split(','))
assert sr==48000 and channels==1 and samples>0,probe
frames=math.ceil(samples*25/sr); target=frames*(sr//25)
sp.run(['ffmpeg','-v','error','-y','-i',raw,'-map','0:a:0','-af',f'apad=whole_len={target}','-c:a','flac',A/'dialogue.flac'],check=True)
old.update(duration_s=target/sr,reading_sha256=digest(P/'reading.json'),mix_sha256=digest(A/'dialogue.flac'),tail_s=target/sr-old['units'][-1]['end_s'],source_dialogue=str(raw.relative_to(R)),source_dialogue_sha256=digest(raw),generation='核对统一角色库与稿源后，复用 v001 Edge-TTS 原声和实测词边界；无损 FLAC 转封装并仅补齐末尾静音，无替字、无重新配音。逐句实际核听待完成。')
write(A/'timeline.json',old)
print(f'{len(rows)} units, {target/sr:.2f}s, {frames} frames')

