"""FR003 v002: timed, renderable screen-space ruby captions (1080 coords)."""
from bisect import bisect_right
from pathlib import Path
import math
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'local/picturebook'))
from reading import read, write, validate, digest, han

FPS = 25
# Vertical bar separates cards; slash separates rows within a card. Never split words.
MARKUP = """看见没有？|我一开口，/他们全让路了！
他落在/树桩上，|胸脯挺得/高高的。|小路旁，|栗栗正把/篮子往|草地里挪。
我是想让你/先过去。|你叫得太急，/我以为你有事。
那也是/我的声音响。
皮皮正在/树荫下挑豆子。|他刚想请/小乌鸦|帮忙看看，|有颗豆子|滚到/哪儿去了，|小乌鸦已经/飞向|另一个树桩。
还有更响的呢！
那里倒扣着/一只空木桶，|是灰灰洗过、/放着晾干的。|小乌鸦用嘴/啄了啄，|咚，/声音闷闷的。
他又啄一下。|咚！栗栗/往这边看，|皮皮也/竖起耳朵。
听，/这一下才——
他使劲/敲下去。|木桶一歪，|从树桩边/滚下来，|咚咚咚，/沿着小坡|一路响。
小乌鸦/没料到，|扑棱一下/飞上高枝。|皮皮赶紧/扶住筛子，|栗栗的篮子|却被桶/碰倒了，|几颗豆子/钻进草缝。
木桶在平地/停住。|四周忽然/安静下来。
你刚才/也飞走了。
我……/它忽然跑过来。
我们刚才/也没准备好。
小乌鸦/落下来，|看看/翻着的篮子。
豆子少了吗？
还不知道。|草里有几颗。
小乌鸦/跳上矮枝，|从上面找。|他看见一颗|藏在/卷叶下面，|又看见一颗/落在石缝边。|皮皮和栗栗/顺着他指的/地方，|把豆子/一颗颗捡回来。
灰灰听见/动静，|过来/扶起木桶。
谁敲的？
我敲的。|我本来想让/他们听听|我的本领。
桶底的本领/也不小。|下次试声音，/先把桶放稳，|再问问/旁边的人。
小乌鸦/用翅膀|扶住桶边，|帮灰灰/把它推回平地。
等大家/重新坐好，|栗栗递给他/一只空小碟。
你眼睛好，|刚才找得/很快。|帮我们把/挑好的豆子|放这里？
小乌鸦/接住碟子，|收好翅膀。|这回，/他没有急着|叫大家看自己。
过了一会儿，|皮皮听见/一声很轻的|啄响。
这颗也滚了。|我捡到了。""".replace('顺着他指的/地方','顺着他指的|地方').replace('皮皮听见/一声很轻的|啄响','皮皮听见|一声很轻的/啄响').splitlines()

PALETTES = {
    'narrator': ('#fff9eafa','#cbab78','#47372f','#6e5841'),
    'young_crow': ('#f3effafa','#8b819e','#3e344d','#5a4b76'),
    'pipi': ('#effaf4fa','#729285','#263f39','#416f61'),
    'lili': ('#fff7eafa','#b37d4b','#493127','#85512d'),
    'huihui': ('#fff1e6fa','#b97161','#512d2b','#914f49'),
}

def timed(rows, timeline):
    cues = []
    for row, unit, markup in zip(rows,timeline['units'],MARKUP,strict=True):
        # reading.py removes quotation marks but keeps the original punctuation.
        if (row['id'],row['tts'],row['display']) != (unit['unit_id'],unit['text'],markup.replace('/','').replace('|','')):
            raise ValueError((row['id'],row['display'],markup))
        stamps = []
        found = []
        for b in unit['boundaries']:
            chars = list(filter(han,b['text']))
            start = unit['start_s']-unit['trim_start_s']+b['offset']/1e7
            stamps.extend(start+b['duration']/1e7*i/len(chars) for i in range(len(chars)))
            found.extend(chars)
        if found != list(filter(han,row['tts'])):
            raise ValueError(('word boundaries',row['id']))
        index = seen = 0
        group = []
        for part in markup.split('|'):
            start = max(0,round(FPS*max(unit['start_s']-.045,stamps[seen]-.065)))
            lines = []
            for line in part.split('/'):
                lines.append([dict(index=i,hanzi=ch,pinyin=row['pinyin'][i]) for i,ch in enumerate(line,index)])
                index += len(line); seen += sum(map(han,line))
            group.append(dict(id=f"{row['id']}_{len(group)+1}",unit_id=row['id'],
                              speaker_id=unit['speaker_id'],text=part.replace('/',''),start=start,lines=lines))
        for i,c in enumerate(group):
            c['end']=group[i+1]['start'] if i+1<len(group) else min(math.floor(FPS*timeline['duration_s']),round((unit['end_s']+.07)*FPS))
            cues.append(c)
    for a,b in zip(cues,cues[1:]):
        a['end']=min(a['end'],b['start'])
    for c in cues:
        if c['end']<=c['start']:
            raise ValueError(('zero caption duration',c['id']))
        c.update(start_s=c['start']/FPS,end_s=c['end']/FPS)
    return cues

def srt(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def anchor(look, frame, speaker):
    x,y = look(frame/FPS,speaker)
    # Bounded to keep the speech marker visible at frame edges.
    return (min(1060,max(20,round(x))),min(1890,round(y)))

def center(cx,w):
    return min(1064-w//2,max(16+w//2,cx))//2*2

def speech_geometry(head,w,h):
    hx,hy=head
    cx=center(hx,w)
    top=min(150,max(16,hy-h-142))//2*2
    # Aim dots up from the top of the head toward the body of the ellipse.
    # Calculate the actual lower boundary at the endpoint, including x offset.
    tx=hx+(cx-hx)*.62
    ey=top+h/2+h/2*math.sqrt(max(0,1-((tx-cx)/(w/2))**2))
    near=hy-24
    far=ey+27
    if near-far<70:
        raise ValueError(('head too high for speech bubble',head,w,h,near,far))
    dots=[(round(hx+(tx-hx)*f),round(near+(far-near)*f),r)
          for f,r in zip((0,.43,1),(8,13,19))]
    return (cx-w//2,top,cx+w//2,top+h),dots

def draw_card(cue,fonts):
    ft,fp=fonts
    rid=cue['speaker_id']
    fill,stroke,ink,accent=PALETTES[rid]
    narrator=rid=='narrator'
    def cell(t):
        if t['pinyin']:
            return math.ceil(max(84,fp.getlength(t['pinyin'])+10))
        return 45 if t['hanzi'] not in '…—' else 57
    widths=[sum(map(cell,line)) for line in cue['lines']]
    rows=len(widths)
    short=not narrator and rows==1 and sum(map(han,cue['text']))<=3
    h=680 if narrator else (428 if short else (286 if rows==1 else 440))
    if narrator:
        w=h
    elif short:
        w=h
    else:
        w=(min(1044,max(494,math.ceil(max(widths)*(1.43 if rows==2 else 1.24))+110))+1)//2*2
    im=Image.new('RGBA',(w+4,h+4))
    d=ImageDraw.Draw(im)
    bounds=(1,1,w+1,h+1)
    if narrator:
        d.rectangle(bounds,fill,stroke,5)
        d.rectangle((13,13,w-11,h-11),outline='#dfc59a',width=2)
        for y in (65,h-65):
            d.line((w//2-72,y,w//2+72,y),fill='#cfa266',width=2)
            d.polygon([(w//2,y-9),(w//2+9,y),(w//2,y+9),(w//2-9,y)],fill='#aa783f')
    else:
        d.ellipse(bounds,fill,stroke,6)
    for i,line in enumerate(cue['lines']):
        x=1+(w-widths[i])/2
        base=1+h/2+(i-(rows-1)/2)*126
        for item in line:
            size=cell(item)
            for text,font,y,color in [(item['pinyin'],fp,base-16,accent),(item['hanzi'],ft,base+53,ink)]:
                if not text: continue
                l,t,r,b=font.getbbox(text,anchor='ls')
                gx=round(x+size/2-(l+r)/2)
                yy=round(y)
                for u in (gx+l,gx+r):
                    for v in (yy+t,yy+b):
                        inside=(14<u<w-12 and 14<v<h-12) if narrator else (
                            ((u-1-w/2)/(w/2-7))**2+((v-1-h/2)/(h/2-7))**2<1)
                        if not inside:
                            raise ValueError(('glyph outside bubble',cue['id'],cue['text'],text,(u,v),w,h))
                d.text((gx,yy),text,font=font,fill=color,anchor='ls')
            x+=size
    cue['kind']='narration' if narrator else ('reaction' if short else 'speech')
    return im.resize((im.width//2,im.height//2),Image.Resampling.LANCZOS),w,h

class Captions:
    def __init__(self,cues,images,look):
        self.cues=cues
        self.images=images
        self.look=look
        self.starts=[cue['start'] for cue in cues]
        self.dot_cache={}
        for speaker,(fill,stroke,*_) in PALETTES.items():
            for r in (8,13,19):
                side=2*r+6
                im=Image.new('RGBA',(side,side))
                ImageDraw.Draw(im).ellipse((3,3,3+2*r,3+2*r),fill,stroke,3)
                self.dot_cache[(speaker,r)]=im.resize((side//2,side//2),Image.Resampling.LANCZOS)

    def patches(self,frame_i):
        i=bisect_right(self.starts,frame_i)-1
        visible=i>=0 and frame_i<self.cues[i]['end']
        if visible:
            k=3
        else:
            i+=1
            if i>=len(self.cues) or self.cues[i]['start']-frame_i>6:
                return
            next_=self.cues[i]
            if i and self.cues[i-1]['unit_id']==next_['unit_id']:
                return
            k=1+(6-(next_['start']-frame_i))//2
        cue=self.cues[i]
        im,w,h=self.images[i]
        speaker=cue['speaker_id']
        if speaker=='narrator':
            if visible:
                yield im,((1080-w)//4,14)
            return
        # Before a cut the new speaker may not have entered yet; omit its intro.
        try:
            head=anchor(self.look,frame_i,speaker)
        except (KeyError,ValueError,TypeError):
            if not visible: return
            raise
        box,dots=speech_geometry(head,w,h)
        if visible:
            yield im,(box[0]//2,box[1]//2)
        for x,y,r in dots[:k]:
            dot=self.dot_cache[(speaker,r)]
            yield dot,(x//2-dot.width//2,y//2-dot.height//2)

    def overlay(self,frame_i):
        patches=list(self.patches(frame_i))
        if not patches:return None
        out=Image.new('RGBA',(540,960))
        for im,xy in patches:
            out.alpha_composite(im,xy)
        return out

def build(P,anchor_func):
    P=Path(P)
    fonts_dir=P.parent/'v001/fonts'
    fonts=(ImageFont.truetype(str(fonts_dir/'NotoSansCJKsc-Regular.otf'),76),
           ImageFont.truetype(str(fonts_dir/'NotoSans-Regular.ttf'),48))
    rows=read(P/'reading.json')
    validate(read(P/'script.snapshot.json'),rows)
    timeline=read(P/'audio/timeline.json')
    if timeline['reading_sha256']!=digest(P/'reading.json') or timeline['mix_sha256']!=digest(P/'audio/dialogue.flac'):
        raise ValueError('请从对应读音文件重建音轨和真实词边界')
    cues=timed(rows,timeline)
    images=[draw_card(c,fonts) for c in cues]
    for c,(_,w,h) in zip(cues,images,strict=True):
        if c['speaker_id']=='narrator':
            c.update(box=((1080-w)//2,28,(1080+w)//2,28+h),head=None,dots=[])
        else:
            mid=(c['start']+c['end'])//2
            head=anchor(anchor_func,mid,c['speaker_id'])
            box,dots=speech_geometry(head,w,h)
            c.update(box=box,head=head,dots=dots)
    write(P/'subtitles.ruby.json',dict(fps=FPS,reading_sha256=timeline['reading_sha256'],cues=cues))
    (P/'subtitles.srt').write_text(''.join(f"{i+1}\n{srt(c['start_s'])} --> {srt(c['end_s'])}\n{c['text']}\n\n" for i,c in enumerate(cues)).rstrip()+"\n")
    (P/'phrasing.txt').write_text('\n'.join(MARKUP)+'\n')
    return Captions(cues,images,anchor_func)
