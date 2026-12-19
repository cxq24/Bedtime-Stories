"""仅用于复现 FR002–005 v001。新制作从 workbench/README.md 和 local/picturebook/ 进入。"""
from pathlib import Path
import argparse, json, math, re, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pypinyin import lazy_pinyin, Style

ROOT=Path(__file__).resolve().parents[3]
DATA=json.loads((ROOT/'docs/story-development/forest-residents/结构化JSON/series_v001.json').read_text(encoding='utf-8'))
FPS=25; W=1080; H=1920; XFADE=.16
FONT_ZH=ROOT/'local/fonts/NotoSansCJKsc-Regular.otf'
FONT_PY=ROOT/'local/fonts/NotoSans-Regular.ttf'

def han(ch): return bool(re.match(r'[\u4e00-\u9fff]',ch))
def visible(s): return ''.join(c for c in s if han(c))
def ass_time(t):
    cs=max(0,round(t*100)); h=cs//360000; m=cs//6000%60; s=cs//100%60; c=cs%100
    return f'{h}:{m:02}:{s:02}.{c:02}'
def stamp(t):
    ms=max(0,round(t*1000)); return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def bgr(rgb): return f'&H00{rgb[2]:02X}{rgb[1]:02X}{rgb[0]:02X}&'
def escape_ass(s): return s.replace('\\','\\\\').replace('{','\\{').replace('}','\\}')

def pinyin_tokens(text):
    p=lazy_pinyin(text,style=Style.TONE,errors=lambda z:list(z))
    out=[]
    for i,ch in enumerate(text):
        if han(ch):
            py=p[i] if i<len(p) else ''
            if ch=='不':
                nxt=next((p[k] for k in range(i+1,min(len(p),i+5)) if p[k]),'')
                py='bú' if nxt[:1] in 'àèìòùǜ' else 'bù'
            if ch=='一':
                nxt=next((p[k] for k in range(i+1,min(len(p),i+5)) if p[k]),'')
                py='yī' if (i>0 and text[i-1]=='第') else ('yí' if nxt[:1] in 'àèìòùǜ' else 'yì')
            out.append({'hanzi':ch,'pinyin':py,'review_status':'automatic_pending_human_audio_review'})
        else: out.append({'hanzi':ch,'pinyin':'','review_status':'punctuation'})
    return out

def dot_poly(cx,cy,r):
    pts=[]
    for i in range(12):
        a=2*math.pi*i/12
        pts.append((round(cx+r*math.cos(a)),round(cy+r*math.sin(a))))
    return 'm '+' '.join((str(x) if i==0 else 'l '+str(x))+' '+str(y) for i,(x,y) in enumerate(pts))+' c'

def build_subtitles(ep,tl,root):
    role_id={v['speaker']:v['speaker_id'] for v in tl['units']}
    colors={
      '旁白':((255,249,240),(143,117,97),(75,73,66)),
      '猫头鹰爸爸':((255,249,236),(158,125,88),(70,65,54)),
      '猫头鹰妈妈':((248,252,244),(119,145,115),(64,72,62)),
      '圆圆':((247,250,255),(112,139,168),(55,65,75)),
      '小乌鸦':((245,248,255),(94,112,133),(48,55,65)),
      '栗栗':((255,249,236),(164,129,86),(65,62,50)),
      '皮皮':((248,252,244),(119,145,115),(55,67,55)),
      '灰灰':((247,250,255),(112,139,168),(55,65,75)),
      '小啄木鸟':((255,249,236),(164,104,77),(65,57,48)),
      '米米':((248,252,244),(119,145,115),(55,67,55)),
      '小棕蛾':((255,249,236),(164,129,86),(65,62,50)),
      '小夜蛾':((247,250,255),(112,139,168),(55,65,75))}
    sides={
      'FR002':{'猫头鹰爸爸':'left','猫头鹰妈妈':'right','圆圆':'right'},
      'FR003':{'小乌鸦':'left','栗栗':'right','皮皮':'left','灰灰':'right'},
      'FR004':{'小啄木鸟':'right','皮皮':'left','米米':'right'},
      'FR005':{'小棕蛾':'left','小夜蛾':'right','栗栗':'right','皮皮':'left'}}[ep['id']]
    fh=ImageFont.truetype(str(FONT_ZH),76); fp=ImageFont.truetype(str(FONT_PY),48)
    cues=[]; events=[]
    for u in tl['units']:
        toks=pinyin_tokens(u['text']); hs=[i for i,t in enumerate(toks) if t['pinyin']]
        chars=visible(u['text']); times=[]
        for b in u.get('boundaries',[]):
            if b.get('type')!='WordBoundary': continue
            word=visible(b.get('text','')); n=len(word)
            if not n: continue
            st=u['start_s']+b['offset']/1e7-u['trim_start_s']; dur=b['duration']/1e7
            times.extend(st+dur*k/n for k in range(n))
        if len(times)!=len(chars):
            span=max(.01,u['end_s']-u['start_s']); times=[u['start_s']+span*i/max(1,len(chars)) for i in range(len(chars))]
        char_time={}; hix=0
        for i,t in enumerate(toks):
            if t['pinyin']:
                char_time[i]=times[hix] if hix<len(times) else u['start_s']; hix+=1
            else: char_time[i]=times[max(0,hix-1)] if hix else u['start_s']
        pos=0; part=1
        while pos<len(toks):
            end=pos; count=0
            while end<len(toks):
                end+=1
                if toks[end-1]['pinyin']: count+=1
                if count>=7: break
            if count==0: break
            # Keep any immediately following punctuation with this phrase.
            while end<len(toks) and not toks[end]['pinyin']: end+=1
            chunk=toks[pos:end]
            first=next(i for i in range(pos,end) if toks[i]['pinyin'])
            nxt=next((i for i in range(end,len(toks)) if toks[i]['pinyin']),None)
            st=max(u['start_s']-.02,char_time[first]-.08)
            en=char_time[nxt]-.04 if nxt is not None else u['end_s']+.12
            en=max(st+.40,en)
            if st>=u['end_s']: st=max(u['start_s'],u['end_s']-.25)
            if en>u['end_s']+.16: en=u['end_s']+.16
            cue={'id':f"{u['unit_id']}_p{part}",'unit_id':u['unit_id'],'speaker':u['speaker'],'speaker_id':u['speaker_id'],'tokens':chunk,'text':''.join(x['hanzi'] for x in chunk),'start_s':round(st,4),'end_s':round(en,4)}
            cues.append(cue); pos=end; part+=1
    cues.sort(key=lambda c:c['start_s'])
    for a,b in zip(cues,cues[1:]):
        if a['end_s']>b['start_s']: a['end_s']=max(a['start_s']+.30,b['start_s']-.015)
    header='''[Script Info]\nTitle: 森林居民\nScriptType: v4.00+\nWrapStyle: 2\nScaledBorderAndShadow: yes\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Noto Sans CJK SC,114,&H00FFFFFF,&H000000FF,&H00182232,&H70000000,0,0,0,0,100,100,0,0,1,2,0,5,0,0,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'''
    for cue in cues:
        start=ass_time(cue['start_s']); end=ass_time(cue['end_s']); speaker=cue['speaker']
        fill,border,ink=colors.get(speaker,colors['旁白'])
        bx,by,bw,bh=70,90,940,205
        fillc=bgr(fill); borderc=bgr(border); inkc=bgr(ink)
        rad=26
        path=(f'm {bx+rad} {by} l {bx+bw-rad} {by} '
              f'b {bx+bw-8} {by} {bx+bw} {by+8} {bx+bw} {by+rad} '
              f'l {bx+bw} {by+bh-rad} b {bx+bw} {by+bh-8} {bx+bw-8} {by+bh} {bx+bw-rad} {by+bh} '
              f'l {bx+rad} {by+bh} b {bx+8} {by+bh} {bx} {by+bh-8} {bx} {by+bh-rad} '
              f'l {bx} {by+rad} b {bx} {by+8} {bx+8} {by} {bx+rad} {by} c')
        events.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{{\\an7\\pos(0,0)\\1c{fillc}\\3c{borderc}\\bord4\\shad0\\p1}}{path}{{\\p0}}")
        side=sides.get(speaker,'left')
        if speaker!='旁白':
            x=bx+180 if side=='left' else bx+bw-180
            dotpath=' '.join(dot_poly(x+(-10 if i==0 else (8 if i==2 else 0)),by+bh+18+i*22,5+i*1.5) for i in range(3))
            events.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{{\\an7\\pos(0,0)\\1c{fillc}\\bord0\\shad0\\p1}}{dotpath}{{\\p0}}")
        char_cells=[]; total=0
        for t in cue['tokens']:
            width=max(96,fp.getlength(t['pinyin'])+18,fh.getlength(t['hanzi'])+18) if t['pinyin'] else max(28,fh.getlength(t['hanzi']))
            char_cells.append((t,width)); total+=width
        cx=(W-total)/2; pinyin_y=by+70; hanzi_y=by+157
        for t,cw in char_cells:
            if t['pinyin']:
                x=round(cx+cw/2)
                events.append(f"Dialogue: 1,{start},{end},Default,,0,0,0,,{{\\an5\\pos({x},{pinyin_y})\\fnNoto Sans\\fs66\\1c&H006E7F70&\\bord0\\shad0}}{escape_ass(t['pinyin'])}")
            if t['hanzi']:
                x=round(cx+cw/2)
                events.append(f"Dialogue: 1,{start},{end},Default,,0,0,0,,{{\\an5\\pos({x},{hanzi_y})\\fnNoto Sans CJK SC\\fs114\\1c{inkc}\\bord0\\shad0}}{escape_ass(t['hanzi'])}")
            cx+=cw
    ass=root/'episode.ass'; ass.write_text(header+'\n'.join(events)+'\n',encoding='utf-8')
    ruby={'canvas':[W,H],'hanzi_target_px':76,'pinyin_target_px':48,'renderer_ass_font_sizes':[114,66],'name_headers':False,'status':'automatic_pinyin_pending_human_polyphone_and_audio_review','cues':cues}
    (root/'subtitles.ruby.json').write_text(json.dumps(ruby,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    srt='\n\n'.join(f"{i+1}\n{stamp(c['start_s'])} --> {stamp(c['end_s'])}\n{c['text']}" for i,c in enumerate(cues))+'\n'
    (root/'subtitles.srt').write_text(srt,encoding='utf-8')
    return cues

def make_cover(imgpath,title,out):
    im=ImageOps.fit(Image.open(imgpath).convert('RGB'),(W,H),method=Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im,'RGBA'); d.rounded_rectangle((64,105,1016,360),radius=36,fill=(255,250,238,230),outline=(143,117,97,230),width=5)
    f=ImageFont.truetype(str(FONT_ZH),92)
    chars=list(title); lines=[''.join(chars[:4]),''.join(chars[4:8])]
    if len(chars)>8: lines=[''.join(chars[:5]),''.join(chars[5:])]
    for i,line in enumerate(lines):
        box=d.textbbox((0,0),line,font=f); d.text(((W-(box[2]-box[0]))/2,127+i*112),line,font=f,fill=(59,66,58,255),stroke_width=1,stroke_fill=(59,66,58,255))
    im.save(out)

def render(epid):
    ep=next(e for e in DATA['episodes'] if e['id']==epid)
    root=ROOT/'episodes'/epid.lower()/'v001'; out=ROOT/'Outputs'/'2026-12-13'/f'{epid.lower()}-v001'; out.mkdir(parents=True,exist_ok=True)
    plan=json.loads((root/'storyboard_plan.json').read_text(encoding='utf-8')); tl=json.loads((root/'audio/timeline.json').read_text(encoding='utf-8'))
    shots=[]
    for sh in plan['shots']:
        u=next(x for x in tl['units'] if x['unit_id']==sh['start_unit'])
        shots.append({**sh,'start_s':0 if sh['id']=='S01' else round(round(u['start_s']*FPS)/FPS,4),'image_path':root/'images'/sh['image']})
    shots.sort(key=lambda s:s['start_s'])
    if any(not s['image_path'].exists() for s in shots):
        missing=[s['image_path'].name for s in shots if not s['image_path'].exists()]
        raise FileNotFoundError(f'{epid} missing images: {missing}')
    for i,s in enumerate(shots): s['end_s']=shots[i+1]['start_s'] if i+1<len(shots) else tl['duration_s']
    cues=build_subtitles(ep,tl,root)
    board={'status':'render_candidate_pending_contact_sheet_and_human_review','duration_s':tl['duration_s'],'fps':FPS,'shots':[{k:v for k,v in s.items() if k!='image_path'} for s in shots]}
    (root/'storyboard.json').write_text(json.dumps(board,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # Encode each still into a CFR segment first; the current FFmpeg build's xfade rejects PNG streams.
    segroot=Path('/tmp')/f'forest-render-{epid.lower()}-v001'; segroot.mkdir(parents=True,exist_ok=True)
    durations=[]
    for i,s in enumerate(shots):
        dur=s['end_s']-s['start_s']+(XFADE if i>0 else 0)
        durations.append(dur)
        seg=segroot/f'{s["id"]}.mp4'
        if not seg.exists() or seg.stat().st_mtime < s['image_path'].stat().st_mtime:
            segargs=['ffmpeg','-hide_banner','-loglevel','error','-y','-loop','1','-framerate',str(FPS),'-t',f'{dur:.4f}','-i',str(s['image_path']),'-vf',f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,format=yuv420p','-r',str(FPS),'-c:v','libx264','-preset','ultrafast','-tune','stillimage','-crf','20','-pix_fmt','yuv420p','-an',str(seg)]
            subprocess.run(segargs,check=True)
    args=['ffmpeg','-hide_banner','-loglevel','error','-y']
    for i,s in enumerate(shots): args+=['-i',str(segroot/f'{s["id"]}.mp4')]
    audio_idx=len(shots); args+=['-i',str(root/'audio/dialogue.wav')]
    fc=[]
    for i in range(len(shots)):
        fc.append(f'[{i}:v]null[v{i}]')
    if len(shots)==1: vtag='v0'
    else:
        prev='v0'; elapsed=durations[0]
        for i in range(1,len(shots)):
            offset=shots[i]['start_s']-XFADE
            name=f'x{i}'
            fc.append(f'[{prev}][v{i}]xfade=transition=fade:duration={XFADE}:offset={offset:.4f}[{name}]')
            prev=name
        vtag=prev
    fc.append(f'[{vtag}]subtitles=filename={root / "episode.ass"}:fontsdir={root / "fonts"}[vout]')
    graph=';'.join(fc)
    args+=['-filter_complex',graph,'-map','[vout]','-map',f'{audio_idx}:a','-t',f'{tl["duration_s"]:.4f}','-r',str(FPS),'-c:v','libx264','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart',str(out/f'{epid}_v001.mp4')]
    subprocess.run(args,check=True)
    clean_args=args.copy(); clean_args[-1]=str(out/f'{epid}_v001_clean.mp4')
    # Rebuild the filter graph without the ASS subtitles for the clean master.
    clean_fc=[x for x in fc if not x.startswith(f'[{vtag}]subtitles=')]
    clean_fc.append(f'[{vtag}]null[vout]')
    ix=clean_args.index(graph); clean_args[ix]=';'.join(clean_fc)
    subprocess.run(clean_args,check=True)
    make_cover(shots[0]['image_path'],ep['title'],out/'cover.png')
    shutil.copy2(root/'audio/dialogue.mp3',out/'dialogue.mp3')
    pub_title=ep['title']
    copy_templates={
      'FR002':('我很喜欢爸爸那句“它们可没长腿”。守巢不是坐着就好，他试过以后才知道，真正的交接是有人回来接住那份惦记。你会怎么和家人安排轮换休息？','#森林居民 #亲子故事 #猫头鹰 #轮流照顾'),
      'FR003':('我喜欢小乌鸦后来帮大家找豆子的部分：他不再急着证明自己声音大，而是把眼睛用在真正有用的地方。你觉得他还发现了什么本领？','#森林居民 #亲子故事 #小乌鸦 #一起帮忙'),
      'FR004':('三片红叶都很好看，却没有回答米米想找不同形状的需要。我喜欢小啄木鸟愿意停下来再听一次的转折。你会先注意颜色还是轮廓？','#森林居民 #亲子故事 #观察力 #树叶'),
      'FR005':('小夜蛾没有要求别人把触角变直，只清楚说出自己想站在哪里。我喜欢两只蛾后来各挪一点、一起看见花的结尾。你会怎样开口商量位置？','#森林居民 #亲子故事 #尊重边界 #森林小动物')}
    body,tags=copy_templates[epid]
    platform='抖音、B站、微信视频号' if False else None
    publish=f"# {ep['title']}｜发布文案\n\n"+''.join(f"## {site}\n\n**标题：**{pub_title}\n\n{body}\n\n{tags}\n\n" for site in ['抖音','B站','微信视频号'])
    (out/'发布文案.md').write_text(publish,encoding='utf-8')
    report={'episode':epid,'title':ep['title'],'duration_s':tl['duration_s'],'spoken_units':len(tl['units']),'subtitle_cues':len(cues),'scene_count':len(shots),'resolution':[W,H],'fps':FPS,'video_status':'rendered_candidate','voice_status':'new_character_audition_defaults_pending_user_review','pronunciation_review':'human_listening_and_polyphone_check_pending','continuity_status':'anchor_plan_present_contact_sheet_review_pending','platform_publication':'not_authorized_not_published'}
    (root/'checks/technical_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (out/'README.md').write_text(f"# {epid} v001\n\n{ep['title']}。完整绘本视频候选版，供用户听看与校对。\n\n- 带气泡/拼音：`{epid}_v001.mp4`\n- 无气泡母版：`{epid}_v001_clean.mp4`\n- 封面：`cover.png`\n- 工程：`episodes/{epid.lower()}/v001/`\n- 时长：{tl['duration_s']:.3f} 秒；{len(shots)}镜；{len(tl['units'])}句。\n- 新角色声线按统一角色库默认试听方案合成，待用户听审；自动拼音待逐句人工核校；用户验收待完成。\n- 尚未发布。\n",encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('episode',choices=['FR002','FR003','FR004','FR005']); render(parser.parse_args().episode)
