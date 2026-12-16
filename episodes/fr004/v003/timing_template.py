"""FR004 v002: timed, renderable screen-space ruby captions (1080 coords)."""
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
MARKUP = """皮皮，/我头顶这一撮，|歪不歪？
皮皮抬起头，|小啄木鸟却/已经转过去，|对着一片/积水看倒影。
我还没看见呢。
等一下，/我再理理。
米米抱着/小本子|坐在树根旁。|她想给窗帘/添几个|树叶图样，|正请皮皮/帮忙找|不同形状的/落叶。
我也能找。|我飞一圈/就回来！
他刚飞出去，|又在水洼旁/停下。|倒影里，|新羽毛被风/吹开一点，|他仔细理好，|才衔起脚边/一片红叶。
送完一片，|他又找一片。|等第三片/送回来，|米米面前的/叶子|已经排成/一小行。
都是漂亮的/红色。|和我头上/差不多。
颜色是好看，|可它们/长得太像了。|我想找几种/不同的形状。
小啄木鸟/低头看。|三片叶子/都是尖尖的，|边上各伸出/几个小角，|果然很像。
你刚才/说过吗？
说过。/你那时候|在看水里。
小啄木鸟望了/一眼水洼，|没有急着/再飞。
那你再告诉我/一次吧。|这次我听。
米米把一片/叶子|压在本子上，|顺着边缘/轻轻画。
这种已经有了。|我还想找/圆一点的，|或者细长的。|不用都红。
皮皮拨开/脚边的落叶，|小啄木鸟也/沿着矮枝|慢慢找。|一片大叶子/边缘卷着，|看起来窄窄的；|等皮皮摊开，|却是宽宽的。
差点被它骗了。
小啄木鸟/发现，|原来树叶/不只是|颜色不同，|有的边缘平，|有的带着小齿，|还有一片|只剩半边，/露出细细的|叶脉。
等他们回来，|米米选好/几片叶子，|在本子上|画出不同轮廓。|小啄木鸟/坐在旁边，|终于看出/自己刚才|送来的三片，|也有细小的/不同。
回去时，/他们又经过|水洼。
现在要照照吗？
要。/我想看看，|刚才有没有/粘上草。
他低头理了理/羽毛，|抬头时，|忽然看见/一片细长的|黄叶，/正从面前|慢慢落下。
米米还没有/这个样子的！
他等叶子/落到地上，|轻轻衔起来。|这一次，|没有再去找/第二片红色的。""".splitlines()

PALETTES = {
    'narrator': ('#fff9eafa','#cbab78','#47372f','#6e5841'),
    'young_woodpecker': ('#fff0e8fa','#b97161','#512d2b','#914f49'),
    'pipi': ('#effaf4fa','#729285','#263f39','#416f61'),
    'mimi': ('#f3effafa','#8b819e','#3e344d','#5a4b76'),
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
