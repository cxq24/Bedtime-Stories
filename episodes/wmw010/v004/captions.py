"""Story-specific phrase cards; shares the approved reference layout implementation."""
import sys,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;R=P.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
import bubbles
from reading import read,write,validate,digest
bubbles.H=1920
MARKUP=[
 '怎么一颗/都没有了？',
 '团团把头/伸进树洞，|又把爪子/探进去，|摸了两遍。\n\n|昨天装满/榛子的|小筐，|空了。\n\n|松鸦落在|旁边的/树枝上。',
 '别急，|我帮你找。|是不是藏到/另一棵树了？',
 '就是这里。|我记得/清清楚楚。',
 '皮皮也来/帮忙。|他们沿着/树根|找了一圈，|没有发现。\n\n|皮皮抬头，|看见/上面的|旧巢边缘|露出一颗/榛子。',
 '那边也有。|可以看看吗？',
 '不用看，|那是我的。',
 '我昨天在/筐底垫了|两片/大叶子。|搬的时候，|可能一起/带走了。',
 '松鸦往/巢边|挪了挪。|一片干叶/从边缘|滑下来，|落在皮皮/脚边。\n\n|团团/捡起来，|看了看。',
 '就是这样的。|但还得/看看里面，|才能知道。',
 '松鸦/低下头，|半天/没说话。',
 '不用看了。|是我拿的。',
 '那你刚才/为什么|还说帮我找？',
 '我怕你知道，|就不理我了。',
 '你看见我/急得都快哭了，|也没告诉我。',
 '松鸦把头|埋低了/一点。',
 '对不起。|我现在就/搬下来。',
 '他一趟/一趟，|把榛子|衔回/小筐。|最后一趟/回来，|嘴里/却空着。',
 '我还吃了/三颗。|我再去找，|补给你。',
 '那三颗要补。|我也想先/自己待一会儿。',
 '好。',
 '傍晚，|团团在/门口|看见三颗/新榛子。|松鸦站在/远一点的|树枝上，|没有像/往常|那样喊他。\n\n|团团/数了数，|把榛子|收进/筐里，|朝他点了/一下头。',
]

def build():
 rows=read(P/'reading.json');tl=read(P/'audio/timeline.json');validate(read(P/'script.snapshot.json'),rows)
 write(P/'phrasing.json',MARKUP)
 # Newlines are source paragraph separators; preserve their original character indices
 # without drawing whitespace glyphs or charging them a layout cell.
 source=(R/'local/picturebook/bubbles.py').read_text()
 start=source.index('def layout(');end=source.index('\ndef srt(',start)
 fn=source[start:end].replace('else 164.68','else '+str(tl['duration_s']))
 fn=fn.replace("return math.ceil(max(94,fp.getlength(tok['pinyin'])+12)) if tok['pinyin'] else 58", "return 0 if tok['hanzi'].isspace() else (math.ceil(max(94,fp.getlength(tok['pinyin'])+12)) if tok['pinyin'] else 58)")
 fn=fn.replace("if not glyph:continue","if not glyph or glyph.isspace():continue")
 fn=fn.replace("'yuanyuan':('#effaf4fa','#729285','#263f39','#416f61')", "'yuanyuan':('#effaf4fa','#729285','#263f39','#416f61'), 'tuantuan':('#fff7eafa','#b37d4b','#493127','#85512d'), 'pipi':('#effaf4fa','#729285','#263f39','#416f61'), 'jay':('#edf5fafa','#7893a4','#30414c','#567384')")
 scope=dict(bubbles.__dict__);scope['H']=1920;exec(fn,scope);layout=scope['layout']
 fonts=R/'episodes/fr002/v001/fonts'
 fs=(ImageFont.truetype(str(fonts/'NotoSansCJKsc-Regular.otf'),76),ImageFont.truetype(str(fonts/'NotoSans-Regular.ttf'),48))
 cues=bubbles.timed(rows,tl,MARKUP);shots=read(P/'staging.json')
 tmp=R/'work/wmw010-v004/layers';tmp.mkdir(parents=True,exist_ok=True)
 blank=Image.new('RGBA',(1080,1920));blank.save(tmp/'empty.png')
 events={0:'empty.png',round(tl['duration_s']*25):'empty.png'}
 errors=[]
 for i,c in enumerate(cues):
  try:img,fill,stroke=layout(c,shots,fs)
  except ValueError as e:
   errors.append(str(e));continue
  if c['speaker_id']=='tuantuan' and shots[c['scene']-1][1] in ('C','D1'):
   for k,dot in enumerate(c['dots']):dot[0]-=(k+1)*18
  intro=bool(c['dots']) and (not i or cues[i-1]['unit_id']!=c['unit_id'])
  for x,y,r in c['dots']:ImageDraw.Draw(img).ellipse((x-r,y-r,x+r,y+r),fill,stroke,3)
  if intro:
   for j in range(1,4):
    frame=blank.copy()
    for x,y,r in c['dots'][:j]:ImageDraw.Draw(frame).ellipse((x-r,y-r,x+r,y+r),fill,stroke,3)
    name=f'{i}_intro{j}.png';frame.save(tmp/name)
    events[max(cues[i-1]['end'] if i else 0,c['start']-8+2*j)]=name
  name=f'{i}.png';img.save(tmp/name);events[c['start']]=name;events[c['end']]='empty.png'
 if errors:raise ValueError(errors)
 concat=['ffconcat version 1.0'];ev=sorted(events.items())
 for (a,f),(b,_) in zip(ev,ev[1:]):concat+=['file '+f,f'duration {(b-a)/25:.4f}']
 concat+=['file empty.png'];(tmp/'list.txt').write_text('\n'.join(concat)+'\n')
 write(P/'subtitles.ruby.json',dict(fps=25,reading_sha256=tl['reading_sha256'],cues=cues))
 (P/'subtitles.srt').write_text(''.join(f"{i+1}\n{bubbles.srt(c['start_s'])} --> {bubbles.srt(c['end_s'])}\n{c['text'].replace(chr(10),'')}\n\n" for i,c in enumerate(cues)).rstrip()+'\n')
 write(P/'checks/layout.json',dict(cards=len(cues),fonts=[dict(path=str(x.relative_to(R)),sha256=digest(x)) for x in [fonts/'NotoSansCJKsc-Regular.otf',fonts/'NotoSans-Regular.ttf']],hanzi_px=76,pinyin_px=48,baseline_shared=True,all_glyph_corners_checked=True,short_cards=[dict(id=c['id'],text=c['text'],start=c['start_s'],duration=c['end_s']-c['start_s']) for c in cues if c['end_s']-c['start_s']<.6]))
 print('CARDS',len(cues),flush=True)
if __name__=='__main__':build()
