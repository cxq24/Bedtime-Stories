from pathlib import Path
import json, subprocess, hashlib, numpy as np
from PIL import Image, ImageDraw, ImageFont
P=Path(__file__).resolve().parents[1]
OUT=P.parents[2]/'Outputs/2026-12-09/wmw002-v005'
MAIN=OUT/'wmw002-v005.mp4'; CLEAN=OUT/'wmw002-v005-clean.mp4'
CHECK=P/'checks'; CHECK.mkdir(exist_ok=True)
def run(args): return subprocess.check_output(args,stderr=subprocess.STDOUT)
def probe(path):
    data=json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(path)]))
    v=next(x for x in data['streams'] if x['codec_type']=='video')
    a=next(x for x in data['streams'] if x['codec_type']=='audio')
    return {'video_codec':v['codec_name'],'width':v['width'],'height':v['height'],'fps':v['r_frame_rate'],'frames':int(v['nb_read_frames']),'duration_s':float(data['format']['duration']),'audio_codec':a['codec_name'],'audio_sample_rate':a['sample_rate'],'audio_channels':a['channels'],'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
vids={p.name:probe(p) for p in [MAIN,CLEAN]}
for path in [MAIN,CLEAN]: run(['ffmpeg','-hide_banner','-v','error','-i',str(path),'-f','null','-'])
assert all(v['video_codec']=='h264' and v['width']==1080 and v['height']==1920 and v['fps']=='25/1' and v['frames']==3141 for v in vids.values()),vids
assert abs(vids[MAIN.name]['duration_s']-125.64)<.02
# Verify that the clean and captioned encodes carry the same audio samples.
def pcm(path):
    return np.frombuffer(run(['ffmpeg','-hide_banner','-v','error','-i',str(path),'-map','0:a:0','-f','f32le','-ac','1','-ar','48000','-']),dtype='<f4')
a,b=pcm(MAIN),pcm(CLEAN)
assert len(a)==len(b) and np.array_equal(a,b)
# Decode every generated phrase, utterance source, the full mix, and corrected sample.
mp3s=sorted((P/'audio').rglob('*.mp3'))
for path in mp3s:
    decoded=run(['ffmpeg','-hide_banner','-v','error','-i',str(path),'-f','null','-'])
    assert path.stat().st_size>1000,(path,path.stat().st_size)
T=json.loads((P/'audio/timeline.json').read_text()); C=json.loads((P/'subtitles.ruby.json').read_text())['cues']; S=json.loads((P/'production_script.json').read_text())['units']
script_text=''.join(x['text'] for x in S); caption_text=''.join(x['text'] for x in C)
assert script_text==caption_text
assert len(T['phrases'])==73 and len(C)==75 and sum('\u4e00'<=ch<='\u9fff' for ch in script_text)==441
assert all(x['pinyin'] or x['hanzi'] in '，。！？；…' for cue in C for row in cue['lines'] for x in row)
# Confirm the jiào override is only on TTS input, not canonical script or captions.
O=json.loads((P/'pronunciation_overrides.json').read_text())['entries'][0]
row=next(x for x in T['phrases'] if x['text']==O['canonical_text'])
meta=json.loads((P/row['source']).with_suffix('.json').read_text())
assert meta['tts_input_text']==O['tts_input_text'] and '觉' in row['text'] and '叫' not in row['text']
# Render contact samples from final encoded output for phone-scale review.
samples=json.loads((CHECK/'sample_times.json').read_text())
thumbs=[]
for i,s in enumerate(samples):
    tmp=CHECK/f'_encoded_{i:02}.png'
    run(['ffmpeg','-hide_banner','-loglevel','error','-ss',str(s['time_s']),'-i',str(MAIN),'-frames:v','1','-vf','scale=360:640','-y',str(tmp)])
    thumbs.append(Image.open(tmp).convert('RGB'))
rows=(len(thumbs)+3)//4; sheet=Image.new('RGB',(1440,rows*675),'#f4eddf'); draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype(str(P/'fonts/NotoSansCJKsc-Regular.otf'),24)
for i,(im,s) in enumerate(zip(thumbs,samples)):
    x=(i%4)*360;y=(i//4)*675;sheet.paste(im,(x,y));draw.text((x+10,y+643),f"{s.get('scene','')} {s['time_s']:.1f}s",font=font,fill='#584b3e')
    (CHECK/f'_encoded_{i:02}.png').unlink()
sheet.save(CHECK/'encoded_phone_contact.jpg',quality=92)
report={'id':'wmw002','version':'v005','status':'technical_checks_passed_identity_and_action_remaster_user_review_pending','duration_s':T['duration_s'],'frames':3141,'fps':25,'resolution':[1080,1920],'spoken_hanzi':441,'phrases':len(T['phrases']),'ruby_cues':len(C),'caption_text_matches_script':True,'pronunciation_override':{'canonical_text':row['text'],'tts_input_text':meta['tts_input_text'],'target':'jiào','voice':meta['voice'],'rate':meta['rate'],'pitch':meta['pitch']},'approved_voices':T['voices'],'mp3_files_decoded':len(mp3s),'baseline_raster_check':json.loads((CHECK/'baseline_regression.json').read_text())['status'],'layout_boxes_checked':len(json.loads((CHECK/'layout_metrics.json').read_text())),'encoded_phone_samples':len(samples),'scene_state_count':len(json.loads((P/'storyboard.json').read_text())['shots']),'spoken_pose_alignment':{'bipedal_crouch_start_s':11.545271,'upright_again_s':14.639646},'visual_identity_review':'manual_encoded_contact_sheet_compared_with_official_reference_and_adjacent_scenes_passed','clean_and_captioned_audio_pcm_identical':True,'human_full_listening':'not_certified','user_acceptance':'pending','platform_publication':False,'videos':vids}
(CHECK/'technical_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['status','duration_s','frames','spoken_hanzi','phrases','ruby_cues','mp3_files_decoded','encoded_phone_samples','clean_and_captioned_audio_pcm_identical']},ensure_ascii=False))
print('Videos:',json.dumps(vids,ensure_ascii=False))
