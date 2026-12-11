import json, re, math, shutil, subprocess, hashlib, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pypinyin import lazy_pinyin, Style

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build_output'
OUT.mkdir(parents=True,exist_ok=True)
for d in ['audio','images','checks','fonts']: (OUT/d).mkdir(exist_ok=True)
TL=json.loads((ROOT/'audio/timeline.json').read_text())
PLAN=json.loads((ROOT/'storyboard_plan.json').read_text())
SRC=json.loads((ROOT/'series_v001.json').read_text())
EP=next(e for e in SRC['episodes'] if e['id']=='FR001')
W,H,FPS=1080,1920,25
CLEAN_MODE='--clean' in sys.argv
VIDEO_NAME='FR001_v001_clean.mp4' if CLEAN_MODE else 'FR001_v001.mp4'
FONTS=ROOT/'fonts'
shutil.copy2(FONTS/'NotoSansCJKsc-Regular.otf',OUT/'fonts/NotoSansCJKsc-Regular.otf')
shutil.copy2(FONTS/'NotoSans-Regular.ttf',OUT/'fonts/NotoSans-Regular.ttf')
FC=ImageFont.truetype(str(OUT/'fonts/NotoSansCJKsc-Regular.otf'),76)
FP=ImageFont.truetype(str(OUT/'fonts/NotoSans-Regular.ttf'),48)

GEN=ROOT/'images'
def img(name):
    return Image.open(GEN/name).convert('RGB')
image_map={f'S{i:02d}':ROOT/'images'/f'S{i:02d}.jpg' for i in range(1,23)}
assert all(p.exists() for p in image_map.values())
shots=[]
for s in PLAN['shots']:
    u=next(u for u in TL['units'] if u['unit_id']==s['start_unit'])
    shots.append({**s,'start_s':0 if s['id']=='S01' else u['start_s'],'path':image_map[s['id']]})
for i,s in enumerate(shots):s['end_s']=shots[i+1]['start_s'] if i+1<len(shots) else TL['duration_s']
images={s['id']:ImageOps.fit(Image.open(s['path']).convert('RGB'),(W,H),method=Image.Resampling.LANCZOS) for s in shots}

def visible_han(s):return ''.join(re.findall(r'[\u4e00-\u9fff]',s))
def pinyin(text):
    pp=lazy_pinyin(text,style=Style.TONE,errors=lambda x:list(x))
    chars=[]
    for i,ch in enumerate(text):
        if re.match(r'[\u4e00-\u9fff]',ch):
            py=pp[i] if i<len(pp) else ''
            if ch in '的得地':py='de'
            if ch=='子' and i and text[i-1] in '叶树草石榛':py='zi'
            if ch=='儿' and i and text[i-1] in '会这':py=''
            if ch in '会这' and text[i+1:i+2]=='儿':py += 'r'
            if ch=='一':
                nxt=next((pp[k] for k in range(i+1,min(len(pp),i+6)) if pp[k]),'')
                py='yī' if i>0 and text[i-1]=='第' else ('yí' if any(a in nxt for a in 'àèìòùǜ') else 'yì')
            if ch=='不':
                nxt=next((pp[k] for k in range(i+1,min(len(pp),i+6)) if pp[k]),'')
                py='bú' if nxt[:1] in 'àèìòùǜ' else 'bù'
            chars.append({'hanzi':ch,'pinyin':py,'review_status':'automatic_context_pending_human_audio_review'})
            if ch=='一':chars[-1]['override_reason']='一按后接音节声调规则自动变调；尚待人工核对音频'
        else:chars.append({'hanzi':ch,'pinyin':'','review_status':'punctuation'})
    return chars
def width(t):return max(96,FP.getlength(t['pinyin'])+16,FC.getlength(t['hanzi'])+16) if t['pinyin'] else max(30,FC.getlength(t['hanzi']))
def wrap(tokens):
    rows=[];row=[]
    for t in tokens:
        if row and sum(width(a) for a in row)+width(t)>850:
            rows.append(row);row=[]
        row.append(t)
    if row:rows.append(row)
    return rows

# Map each word boundary to character-time positions, then show short ruby cards in reading order.
cues=[]
for u in TL['units']:
    ts=pinyin(u['text']); hs=visible_han(u['text']); assert len(hs)==sum(bool(re.match(r'[\u4e00-\u9fff]',t['hanzi'])) for t in ts)
    char_times=[]
    for b in u['boundaries']:
        if b['type']!='WordBoundary':continue
        word=visible_han(b['text']); n=max(1,len(word)); st=u['start_s']+b['offset']/1e7-u['trim_start_s']; dur=b['duration']/1e7
        char_times.extend(st+dur*k/n for k in range(n))
    assert len(char_times)==len(hs),(u['unit_id'],len(char_times),len(hs),u['text'])
    # Attach punctuation to preceding Hanzi and divide into max two lines per visual card.
    han_positions=[];hix=0
    for k,t in enumerate(ts):
        if re.match(r'[\u4e00-\u9fff]',t['hanzi']):
            han_positions.append(char_times[hix]);hix+=1
        else:han_positions.append(char_times[max(0,hix-1)] if hix else u['start_s'])
    start=0;part=1
    while start<len(ts):
        end=start;rows=[];row=[]
        while end<len(ts) and len(rows)<2:
            t=ts[end]
            if row and sum(width(a) for a in row)+width(t)>850:
                rows.append(row);row=[]
                if len(rows)==2:break
            row.append(t);end+=1
        if row and len(rows)<2:rows.append(row)
        flat=[z for r in rows for z in r]
        first_h=next((i for i in range(start,end) if ts[i]['pinyin']),start)
        next_h=next((i for i in range(end,len(ts)) if ts[i]['pinyin']),None)
        st=max(u['start_s']-.02,han_positions[first_h]-.09)
        en=(han_positions[next_h]-.04 if next_h is not None else u['end_s']+.12)
        cues.append({'id':f"{u['unit_id']}_p{part}",'speaker_id':u['speaker_id'],'speaker':u['speaker'],'text':''.join(t['hanzi'] for t in flat),'tokens':flat,'lines':rows,'start_s':round(st,4),'end_s':round(max(st+.45,en),4),'unit_id':u['unit_id']})
        start=end;part+=1
for a,b in zip(cues,cues[1:]):
    if a['end_s']>b['start_s']:a['end_s']=max(a['start_s']+.35,b['start_s'])

COLORS={'narrator':('#fff9f0','#ad8f75'),'pipi':('#fafff7','#7d9a79'),'tuantuan':('#fff7eb','#a57e50')}
def ink(d,text,cx,base,font,color):
    bb=font.getbbox(text,anchor='ls');x=cx-(bb[2]-bb[0])/2-bb[0];d.text((x,base),text,font=font,fill=color,anchor='ls')
def draw_bubble(c,scene):
    layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer); rows=c['lines'];height=42+len(rows)*158;x=90;w=900
    is_n=c['speaker_id']=='narrator';y=170 if is_n else 212
    bottom=y+height;fill,border=COLORS.get(c['speaker_id'],COLORS['narrator'])
    if not is_n:
        tip=(380,1120) if c['speaker_id']=='tuantuan' else (730,1120)
        mid=max(x+120,min(x+w-120,tip[0]));points=[(mid-22,bottom),(mid+22,bottom),tip]
        d.polygon(points,fill=fill);d.line(points+[points[0]],fill=border,width=4)
    d.rounded_rectangle((x,y,x+w,bottom),radius=34,fill=fill,outline=border,width=4)
    for ri,row in enumerate(rows):
        widths=[width(t) for t in row];cx=x+w/2-sum(widths)/2;top=y+22+ri*158
        for t,cw in zip(row,widths):
            if t['pinyin']:ink(d,t['pinyin'],cx+cw/2,top+40,FP,'#76826e')
            ink(d,t['hanzi'],cx+cw/2,top+124,FC,'#3e453b');cx+=cw
    return layer
cue_layers=[draw_bubble(c,'') for c in cues]
def si(t):return max(i for i,s in enumerate(shots) if t>=s['start_s'])
def at(t):
    i=si(t);scene=shots[i]['id'];frame=images[scene].convert('RGBA')
    if i and shots[i]['start_s']-.16<=t<shots[i]['start_s']:
        prev=images[shots[i-1]['id']].convert('RGB');frac=(t-(shots[i]['start_s']-.16))/.16
        frame=Image.blend(prev,images[scene],frac).convert('RGBA')
    ci=next((j for j,c in enumerate(cues) if c['start_s']<=t<c['end_s']),None)
    if ci is not None and not CLEAN_MODE:frame=Image.alpha_composite(frame,cue_layers[ci])
    if t>TL['duration_s']-.8:frame=Image.blend(frame.convert('RGB'),Image.new('RGB',(W,H),'#f8efdf'),min(1,(t-TL['duration_s']+.8)/.8))
    return frame.convert('RGB')

# Copy source audio and render one complete vertical master.
shutil.copy2(ROOT/'audio/dialogue.mp3',OUT/'audio/dialogue.mp3')
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(OUT/'audio/dialogue.mp3'),'-map','0:v','-map','1:a','-c:v','libx264','-preset','ultrafast','-crf','26','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a','160k','-af',f"apad=whole_dur={TL['duration_s']},afade=t=out:st={TL['duration_s']-.8}:d=0.8",'-t',str(TL['duration_s']),'-movflags','+faststart',str(OUT/VIDEO_NAME)]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
    total=round(TL['duration_s']*FPS)
    for f in range(total):
        proc.stdin.write(at(f/FPS).tobytes())
        if f%1000==0:print('FRAME',f,'/',total,flush=True)
finally:proc.stdin.close()
assert proc.wait()==0

# SRT and ruby timing; keep all spoken Chinese text exactly as source.
def stamp(t):
    ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
(OUT/'subtitles.ruby.json').write_text(json.dumps({'canvas':[W,H],'hanzi_px':76,'pinyin_px':48,'name_headers':False,'cues':cues},ensure_ascii=False,indent=2)+'\n')
(OUT/'subtitles.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(c["start_s"])} --> {stamp(c["end_s"])}\n{c["text"]}' for i,c in enumerate(cues))+'\n')
for s in shots:
    Image.open(s['path']).convert('RGB').save(OUT/'images'/f"{s['id']}.jpg",quality=93)
board={'status':'rendered_from_measured_tts_timeline','duration_s':TL['duration_s'],'fps':FPS,'shots':[{k:v for k,v in s.items() if k!='path'} for s in shots]}
(OUT/'storyboard.json').write_text(json.dumps(board,ensure_ascii=False,indent=2)+'\n')
(OUT/'script.snapshot.json').write_text(json.dumps(EP,ensure_ascii=False,indent=2)+'\n')
report={'episode':'FR001','title':TL['episode_title'],'source_git_blob_sha':TL['source_git_blob_sha'],'video_seconds':TL['duration_s'],'spoken_units':len(TL['units']),'subtitle_cards':len(cues),'source_hanzi':len(visible_han(''.join(u['text'] for u in TL['units']))),'scene_count':len(shots),'resolution':[W,H],'fps':FPS,'voice_status':TL['voice_cast']['团团']['status'],'pronunciation_review':'human audio listening pending','render_status':'complete_review_candidate'}
(OUT/'checks/technical_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('DONE',report,flush=True)
