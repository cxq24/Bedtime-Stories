from pathlib import Path
import json,re,math,hashlib,subprocess,functools,argparse
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
from pypinyin import lazy_pinyin,Style

P=Path(__file__).resolve().parents[1];W,H=1080,1920;FPS=25
FALLBACK=Path('/workspace/Bedtime-Stories/episodes/fable001/v001/fonts')
CJK=FALLBACK/'NotoSansCJKsc-Regular.otf';LATIN=FALLBACK/'NotoSans-Regular.ttf'
if not CJK.exists():CJK=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
if not LATIN.exists():LATIN=Path('/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf')
FC=ImageFont.truetype(str(CJK),76);FP=ImageFont.truetype(str(LATIN),48)
FL=ImageFont.truetype(str(CJK),32);FPL=ImageFont.truetype(str(LATIN),20)
TIMELINE=json.loads((P/'audio/timeline.json').read_text())
UNITS=TIMELINE['units']
DURATION=TIMELINE['duration_s'];B_AT=UNITS[5]['start_s'];C_AT=UNITS[7]['start_s']
COLORS={'narrator':('#fff9f0','#ad8f75'),'pipi':('#fafff7','#7d9a79'),'young_fox':('#fffaf3','#bb8c61'),'redwing_mother':('#fffdf3','#a4946c'),'lili':('#f9fff6','#809779')}
LABELS={'narrator':'皮皮妈妈','pipi':'皮皮','young_fox':'小狐狸','redwing_mother':'鸟妈妈','lili':'栗栗'}
LABEL_PY={'narrator':['pí','pí','mā','ma'],'pipi':['pí','pí'],'young_fox':['xiǎo','hú','li'],'redwing_mother':['niǎo','mā','ma'],'lili':['lì','lì']}
# Explicitly reviewed pinyin, including context, particles and 一/不 sandhi.
PY=[
 'niǎo dàn néng ná ma',
 'wǒ zhǐ ná yì kē yòu bù quán ná zǒu',
 'pí pí gāng zǒu dào lú wěi biān jiù tīng jiàn le zhè jù huà',
 'nǐ ná tā zuò shén me',
 'fàng zài chuáng tóu ya nǐ kàn shàng miàn hái yǒu xiǎo huā wén',
 'qǐng bié pèng nà shì wǒ de dàn',
 'qīng qīng ná yě bù néng ná huí jiā',
 'lì lì yě zǒu le guò lái',
 'xiàn zài shì dàn yǐ hòu huì yǒu xiǎo niǎo cóng lǐ miàn chū lái']
GROUPS=[
 [['鸟蛋能拿吗？']],
 [['我只拿一颗，'],['又不全拿走。']],
 [['皮皮刚走到','芦苇边，'],['就听见了这句话。']],
 [['你拿它做什么？']],
 [['放在床头呀。'],['你看，上面还有','小花纹。']],
 [['请别碰，','那是我的蛋。']],
 [['轻轻拿，','也不能拿回家。']],
 [['栗栗也走了过来。']],
 [['现在是蛋，'],['以后会有小鸟','从里面出来。']]
]
def hanzi(s):return ''.join(re.findall('[\u4e00-\u9fff]',s))
def ff(*args):return subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error',*map(str,args)])
def trim_start(path):
 raw=np.frombuffer(ff('-i',path,'-ac',1,'-ar',48000,'-f','f32le','-'),dtype='<f4')
 peak=float(np.max(np.abs(raw)));ids=np.flatnonzero(np.abs(raw)>max(.0025,peak*.008))
 return max(0,int(ids[0])-5280)/48000
def make_cues():
 cues=[]
 for i,u in enumerate(UNITS):
  assert ''.join(''.join(g) for g in GROUPS[i])==u['text'],i
  chars=hanzi(u['text']);py=PY[i].split();assert len(chars)==len(py),(i,len(chars),len(py))
  meta=json.loads((P/u['source']).with_suffix('.json').read_text());trim=trim_start(P/u['source'])
  pos=0;starts={}
  for b in meta['boundaries']:
   if b['type']!='WordBoundary':continue
   word=hanzi(b['text'])
   for j,ch in enumerate(word):starts[pos+j]=u['start_s']+b['offset']/1e7-trim+(b['duration']/1e7)*j/max(1,len(word))
   pos+=len(word)
  assert pos==len(chars),(i,pos,len(chars))
  offset=0;word_offset=0
  for j,lines in enumerate(GROUPS[i]):
   text=''.join(lines);n=len(hanzi(text));next_offset=word_offset+n
   start=u['start_s'] if j==0 else starts[word_offset]
   end=(starts[next_offset] if j+1<len(GROUPS[i]) else min((UNITS[i+1]['start_s']-.08 if i+1<len(UNITS) else DURATION-.45),u['end_s']+.15))
   tokens=[];k=word_offset;line_tokens=[]
   for line in lines:
    row=[]
    for ch in line:
     token={'hanzi':ch,'pinyin':py[k] if re.match('[\u4e00-\u9fff]',ch) else '', 'review_status':'context_manually_reviewed'}
     if token['pinyin']:k+=1
     row.append(token);tokens.append(token)
    line_tokens.append(row)
   cue={'id':f'u{i+1:02}_c{j+1:02}','unit':i+1,'speaker_id':u['speaker_id'],'speaker':u['speaker'],'text':text,'start_s':round(max(0,start-.03),4),'end_s':round(end,4),'lines':line_tokens,'tokens':tokens,'alignment':'edge_word_boundaries_corrected_for_source_trim'}
   cues.append(cue);word_offset=next_offset;offset+=len(text)
  assert word_offset==len(chars)
 for a,b in zip(cues,cues[1:]):
  if a['end_s']>b['start_s']:a['end_s']=b['start_s']
 assert ''.join(c['text'] for c in cues)==''.join(u['text'] for u in UNITS)
 return cues
CUES=make_cues()
(P/'subtitles.ruby.json').write_text(json.dumps({'canvas':[W,H],'hanzi_px':76,'pinyin_px':48,'style':'light speech bubbles and named narration panel','cues':CUES},ensure_ascii=False,indent=2)+'\n')
def srt_time(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
(P/'subtitles.srt').write_text('\n\n'.join(f"{i+1}\n{srt_time(c['start_s'])} --> {srt_time(c['end_s'])}\n{c['speaker'].split('／')[0]}：{c['text']}" for i,c in enumerate(CUES))+'\n')
BASE={k:ImageOps.fit(Image.open(P/f'images/scene_{k}.png').convert('RGB'),(W,H),method=Image.Resampling.LANCZOS) for k in 'ABC'}
THOUGHT=Image.open(P/'images/thought_bedside.png').convert('RGB')
BOXES={};TEXT_BOUNDS=[]
def ink(draw,text,cx,top,font,color):
 b=draw.textbbox((0,0),text,font=font);x=cx-(b[2]-b[0])/2-b[0];y=top-b[1]
 draw.text((x,y),text,font=font,fill=color)
 return [round(x+b[0],2),round(top,2),round(x+b[2],2),round(top+b[3]-b[1],2)]
def cellwidth(token):
 return max(96,FP.getlength(token['pinyin'])+16,FC.getlength(token['hanzi'])+16) if token['pinyin'] else max(30,FC.getlength(token['hanzi']))
def rubyrow(draw,tokens,centerx,top,color):
 widths=[cellwidth(t) for t in tokens];width=sum(widths);x=centerx-width/2
 if width>850:raise RuntimeError('Ruby row too wide: '+str(width))
 boxes=[]
 for t,w in zip(tokens,widths):
  if t['pinyin']:boxes.append(ink(draw,t['pinyin'],x+w/2,top,FP,'#76826e'))
  boxes.append(ink(draw,t['hanzi'],x+w/2,top+60,FC,color));x+=w
 return boxes,width
def draw_label(draw,name,pys,x,y,color):
 widths=[max(36,FPL.getlength(p)+5) for p in pys];pos=x
 for ch,py,w in zip(name,pys,widths):
  ink(draw,py,pos+w/2,y,FPL,color);ink(draw,ch,pos+w/2,y+23,FL,color);pos+=w
def bezier(a,b,c,n=30):
 return [((1-t)**2*a[0]+2*(1-t)*t*b[0]+t*t*c[0],(1-t)**2*a[1]+2*(1-t)*t*b[1]+t*t*c[1]) for t in [i/n for i in range(n+1)]]
@functools.lru_cache(maxsize=20)
def bubble(index):
 cue=CUES[index];rid=cue['speaker_id'];rows=len(cue['lines']);height=64+rows*158+26
 if rid=='narrator':x,y,w=90,235,900
 else:x,y,w=90,886-height,900
 fill,border=COLORS[rid];layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer)
 if rid!='narrator':
  tips={'pipi':(275,1030),'young_fox':(795,1040),'lili':(485,1100),'redwing_mother':(668,1270)}
  tip=tips[rid]
  if rid=='redwing_mother':
   points=bezier((520,886),(440,1110),tip)+list(reversed(bezier((534,886),(456,1110),tip)))
  else:
   base={'pipi':315,'young_fox':760,'lili':510}[rid];points=[(base-18,886),(base+18,886),tip]
  d.polygon(points,fill=fill);d.line(points+[points[0]],fill=border,width=4)
 d.rounded_rectangle((x,y,x+w,y+height),radius=34,fill=fill,outline=border,width=4)
 draw_label(d,LABELS[rid],LABEL_PY[rid],x+30,y+10,border)
 bounds=[]
 for rowidx,row in enumerate(cue['lines']):
  b,width=rubyrow(d,row,x+w/2,y+73+rowidx*158,'#3e453b');bounds+=b
  assert width<=w-45
 for b in bounds:assert x+10<=b[0]<b[2]<=x+w-10 and y<=b[1]<b[3]<y+height
 BOXES[cue['id']]={'rect':[x,y,x+w,y+height],'text_bounds':bounds,'tail_role':rid if rid!='narrator' else None}
 return layer
@functools.lru_cache(maxsize=1)
def thought():
 layer=Image.new('RGBA',(W,H));x,y,w,h=520,60,480,440
 mask=Image.new('L',(w,h));d=ImageDraw.Draw(mask)
 d.rounded_rectangle((32,30,w-30,h-30),radius=80,fill=255)
 for box in [(0,105,145,270),(45,0,220,145),(180,0,360,135),(325,35,480,210),(330,210,480,400),(175,300,375,440),(25,270,210,430)]:d.ellipse(box,fill=255)
 outer=mask.filter(ImageFilter.MaxFilter(9));edge=Image.new('RGBA',(w,h),'#cbb49b');layer.paste(edge,(x,y),outer)
 inside=Image.new('RGBA',(w,h),'#fffaf0');image=ImageOps.fit(THOUGHT,(350,350),method=Image.Resampling.LANCZOS)
 inner_mask=Image.new('L',(350,350));ImageDraw.Draw(inner_mask).rounded_rectangle((0,0,349,349),radius=55,fill=255)
 inside.paste(image,(65,42),inner_mask);layer.paste(inside,(x,y),mask)
 dr=ImageDraw.Draw(layer)
 for cx,cy,r in [(985,560,20),(1000,700,15),(985,835,10),(938,960,7)]:dr.ellipse((cx-r,cy-r,cx+r,cy+r),fill='#fffaf0',outline='#cbb49b',width=3)
 return layer
def scene_at(t):return 'A' if t<B_AT-.16 else 'B' if t<C_AT-.16 else 'C'
def cue_at(t):return next((i for i,c in enumerate(CUES) if c['start_s']<=t<c['end_s']),None)
@functools.lru_cache(maxsize=5)
def still(scene,cue_idx,has_thought):
 frame=BASE[scene].convert('RGBA')
 if has_thought:frame=Image.alpha_composite(frame,thought())
 if cue_idx is not None:frame=Image.alpha_composite(frame,bubble(cue_idx))
 return frame.convert('RGB')
def frame_at(t):
 scene=scene_at(t);idx=cue_at(t);has_thought=UNITS[4]['start_s']<=t<UNITS[4]['end_s']+.1
 result=still(scene,idx,has_thought)
 if B_AT-.16<=t<B_AT or C_AT-.16<=t<C_AT:
  start=B_AT-.16 if t<C_AT-.16 else C_AT-.16;prev='A' if t<C_AT-.16 else 'B';alpha=(t-start)/.16
  bg=Image.blend(BASE[prev],BASE[scene],alpha).convert('RGBA')
  if idx is not None:bg=Image.alpha_composite(bg,bubble(idx))
  result=bg.convert('RGB')
 if t>DURATION-.4:result=Image.blend(result,Image.new('RGB',(W,H),'#f8efdf'),min(1,(t-(DURATION-.4))/.4))
 return result
def previews():
 times=[UNITS[0]['start_s']+.5,UNITS[1]['start_s']+.5,UNITS[2]['start_s']+.8,UNITS[3]['start_s']+.3,UNITS[4]['start_s']+.4,UNITS[4]['start_s']+.7*(UNITS[4]['end_s']-UNITS[4]['start_s']),UNITS[5]['start_s']+.4,UNITS[6]['start_s']+.4,UNITS[7]['start_s']+.4,UNITS[8]['start_s']+.3,UNITS[8]['end_s']-.4]
 sheet=Image.new('RGB',(360*4,675*3),'#f4eddf');d=ImageDraw.Draw(sheet);f=ImageFont.truetype(str(CJK),24)
 for i,t in enumerate(times):
  image=frame_at(t);image.save(P/'checks'/f'frame_{t:04.1f}.jpg',quality=92)
  thumb=image.resize((360,640),Image.Resampling.LANCZOS);x=(i%4)*360;y=(i//4)*675;sheet.paste(thumb,(x,y));d.text((x+12,y+642),f'{t:.1f}s',font=f,fill='#584b3e')
 sheet.save(P/'checks/phone_contact.jpg',quality=92)
 for i in range(len(CUES)):bubble(i)
 (P/'checks/layout_metrics.json').write_text(json.dumps(BOXES,ensure_ascii=False,indent=2)+'\n')
 (P/'checks/font_manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [CJK,LATIN]},ensure_ascii=False,indent=2)+'\n')
def render(out):
 out=Path(out);out.parent.mkdir(parents=True,exist_ok=True)
 command=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(P/'audio/dialogue.mp3'),'-filter_complex',f'[1:a]apad=whole_dur={DURATION},afade=t=out:st={DURATION-.6}:d=0.6[a]','-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a','192k','-t',str(DURATION),'-movflags','+faststart',str(out)]
 process=subprocess.Popen(command,stdin=subprocess.PIPE)
 try:
  for i in range(round(FPS*DURATION)):
   process.stdin.write(frame_at(i/FPS).tobytes())
   if i%125==0:print('FRAME',i,flush=True)
 finally:process.stdin.close()
 if process.wait():raise RuntimeError('ffmpeg rendering failed')
 print('RENDERED',out,flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path);parser.add_argument('--previews-only',action='store_true');args=parser.parse_args()
 previews()
 if not args.previews_only:render(args.output or P/'sample.mp4')
