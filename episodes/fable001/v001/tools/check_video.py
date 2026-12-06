from pathlib import Path
import json,subprocess,hashlib,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont

repo=Path(__file__).resolve().parents[4];p=repo/'episodes/fable001/v001';out=repo/'Outputs/2026-12-06/fable001-v001'
plan=json.loads((p/'storyboard.json').read_text());expected=plan['total_duration_s']
results={}
for name in ['fable001.mp4','fable001_clean.mp4']:
    f=out/name
    d=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]))
    v=next(x for x in d['streams'] if x['codec_type']=='video');a=next(x for x in d['streams'] if x['codec_type']=='audio')
    assert (v['width'],v['height'],v['r_frame_rate'],v['codec_name'])==(1080,1920,'25/1','h264')
    assert a['sample_rate']=='48000' and a['codec_name']=='aac'
    assert int(v['nb_frames'])==round(expected*25)
    assert abs(float(d['format']['duration'])-expected)<.08
    subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','null','-'],check=True)
    results[name]={'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'duration_s':float(d['format']['duration']),'frames':int(v['nb_frames']),'resolution':[1080,1920],'full_decode':'passed'}
cues=json.loads((p/'subtitles.ruby.json').read_text());units=json.loads((p/'narration-units.json').read_text())
assert ''.join(c['text'] for c in cues)==''.join(u['text'] for u in units)
assert all(c['end_s']>c['start_s']>=0 for c in cues)
assert all(a['end_s']<=b['start_s']+.00001 for a,b in zip(cues,cues[1:]))
hanzi=lambda s:sum('\u4e00'<=c<='\u9fff' for c in s)
assert sum(hanzi(c['text']) for c in cues)==294
assert all(t['pinyin'] for c in cues for t in c['tokens'] if hanzi(t['hanzi']))
assert len({hashlib.sha256((p/'images'/f'shot_{i:02}.png').read_bytes()).hexdigest() for i in range(15)})==15
with wave.open(str(p/'mix.wav'),'rb') as f:
    samples=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
assert np.max(np.abs(samples.astype(np.int32)))<32767
results['audio']={'peak_pcm':int(np.max(np.abs(samples.astype(np.int32)))),'clipping':False,'normal_speed':'synthesized_baseline_rate_0_no_time_stretch','emotional_style_api':False,'full_listen':'not_certified'}
results['subtitles']={'cues':len(cues),'hanzi':294,'coverage':1,'text_match':'passed','timings':'passed','contextual_pinyin_review':'passed','audio_pronunciation_listen':'not_certified'}
results['visual']={'unique_images':15,'contact_sheet':'reviewed','continuity':'passed_after_shot06_contact_fix','phone_review':'pending'}
font=ImageFont.truetype(str(repo/'local/fonts/NotoSansCJKsc-Regular.otf'),15)
sheet=Image.new('RGB',(5*360,2*667),'#FFF4DC');draw=ImageDraw.Draw(sheet)
for j,i in enumerate([0,6,12,19,25,31,37,43,49,55]):
    c=cues[i];t=(c['start_s']+c['end_s'])/2;dest=p/'checks'/f'phone_{j:02}.png'
    subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',str(out/'fable001.mp4'),'-vf','scale=360:640','-frames:v','1','-y',str(dest)],check=True)
    x=(j%5)*360;y=(j//5)*667;sheet.paste(Image.open(dest),(x,y+27));draw.text((x+4,y+3),f'{t:.2f}s {c["text"]}',font=font,fill='#182232')
sheet.save(p/'checks/final-phone-contact.jpg')
im=Image.open(out/'cover.png');im.thumbnail((360,640));im.save(p/'checks/cover-phone.png')
(p/'checks/technical-report.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print(json.dumps(results,ensure_ascii=False,indent=2))
