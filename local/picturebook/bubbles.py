"""One timed ruby stream for layout, SRT and the rendered overlay."""
import math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw, ImageFilter
from reading import read,write,validate,digest,han
from motion import camera,FPS
W,H=1080,1170
def timed(rows,timeline,phrasing):
    cues=[]
    for row,u,markup in zip(rows,timeline['units'],phrasing,strict=True):
        if (row['id'],row['tts'],row['display'])!=(u['unit_id'],u['text'],markup.replace('/','').replace('|','')):
            raise ValueError(row['id'])
        stamps=[];heard=''
        for b in u['boundaries']:
            chars=''.join(filter(han,b['text']))
            t=u['start_s']-u['trim_start_s']+b['offset']/1e7
            stamps.extend(t+b['duration']/1e7*i/len(chars) for i in range(len(chars)))
            heard+=chars
        if heard!=''.join(filter(han,row['tts'])):raise ValueError((heard,row['tts']))
        k=j=0;group=[]
        for part in markup.split('|'):
            lines=[]
            start=max(u['start_s']-.045,stamps[k]-.065)
            for line in part.split('/'):
                tokens=[]
                for ch in line:
                    tokens.append(dict(hanzi=ch,pinyin=row['pinyin'][j],index=j))
                    k+=int(han(ch));j+=1
                lines.append(tokens)
            group.append(dict(unit_id=row['id'],id=f"{row['id']}_{len(group)+1}",speaker_id=u['speaker_id'],
                              text=part.replace('/',''),start=round(start*FPS),lines=lines))
        for i,c in enumerate(group):
            c['end']=group[i+1]['start'] if i+1<len(group) else round((u['end_s']+.07)*FPS)
            cues.append(c)
    for a,b in zip(cues,cues[1:]):a['end']=min(a['end'],b['start'])
    for c in cues:
        if c['end']-c['start']<5:raise ValueError(c)
        c['start_s']=c['start']/FPS;c['end_s']=c['end']/FPS
    return cues

def layout(cue,shots,fonts):
    ft,fp=fonts
    rid=cue['speaker_id'];narr=rid=='narrator'
    mid=(cue['start_s']+cue['end_s'])/2
    i=max(j for j,r in enumerate(shots) if r[0]<=mid)
    sh=shots[i]
    z,dx,dy=camera(sh,shots[i+1][0] if i+1<len(shots) else 164.68,mid)
    coords={key:(round(3*(x*z+dx)),round(3*(y*z+dy))) for key,(x,y) in sh[6].items()}
    def cell(tok):
        return math.ceil(max(94,fp.getlength(tok['pinyin'])+12)) if tok['pinyin'] else 58
    widths=[sum(map(cell,line)) for line in cue['lines']]
    maxw=max(widths)
    rows=len(widths)
    dots=[]
    if narr:
        w=h=560;cx=540;top=28;kind='narration'
        if maxw>w-28:raise ValueError((cue['text'],maxw))
        fill='#fff9eafa';stroke='#cbab78';ink='#47372f';accent='#6e5841'
    else:
        hx,hy=coords[rid]
        short=len(cue['text'].strip('。，？！'))<=3
        kind='reaction' if short else 'speech'
        w=maxw+128 if short else max(490,int(maxw*(1.44 if rows==2 else 1.22))+94)
        h=w if short else (294 if rows==1 else 492)
        if w<=1024:w=min(w,1008)
        if w>1008:raise ValueError((cue['text'],w))
        cx=min(W-36-w//2,max(36+w//2,hx))
        bottom=min(hy-134,min(y for x,y in coords.values())-36+(40 if rid=='yuanyuan' and w<600 else 0))
        top=bottom-h
        if top<30:raise ValueError((cue['text'],top))
        for frac,rad in zip([0,.43,1],[8,13,19]):
            x=hx+(cx-hx)*(.045+.38*frac)
            y0=top+h/2+h/2*math.sqrt(max(0,1-((x-cx)/(w/2))**2))
            y=hy-42+(y0+28-hy+42)*frac
            dots.append([round(x),round(y),rad])
        fill,stroke,ink,accent={
           'owl_father':('#fff7eafa','#b37d4b','#493127','#85512d'),
           'owl_mother':('#fff1e6fa','#b97161','#512d2b','#914f49'),
           'yuanyuan':('#effaf4fa','#729285','#263f39','#416f61')}[rid]
    box=(cx-w//2,top,cx+w//2,top+h)
    img=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(img)
    if narr:
        d.rectangle(box,fill,stroke,5)
        d.rectangle((box[0]+13,top+13,box[2]-13,top+h-13),outline='#dfc59a',width=2)
        for sign in [-1,1]:
            y=top+h//2+sign*216
            d.line((cx-72,y,cx+72,y),fill='#cfa266',width=2)
            d.polygon([(cx,y-10),(cx+10,y),(cx,y+10),(cx-10,y)],fill='#aa783f')
    else:
        d.ellipse(box,fill,stroke,6)
    for ri,line in enumerate(cue['lines']):
        x=cx-widths[ri]/2
        base=top+h/2+(ri-(rows-1)/2)*167
        for tok in line:
            size=cell(tok)
            for glyph,font,y,color in [(tok['pinyin'],fp,base-21,accent),(tok['hanzi'],ft,base+67,ink)]:
                if not glyph:continue
                a,b,c,e=font.getbbox(glyph,anchor='ls')
                gx=round(x+size/2-(a+c)/2)
                bbox=(gx+a,round(y)+b,gx+c,round(y)+e)
                for xx in bbox[::2]:
                    for yy in bbox[1::2]:
                        if not narr and ((xx-cx)/(w/2-9))**2+((yy-top-h/2)/(h/2-9))**2>=1:
                            raise ValueError(('ellipse',cue['text'],glyph,w,h,bbox))
                        if narr and not (box[0]+14<xx<box[2]-14 and top+14<yy<box[3]-14):
                            raise ValueError(('box',cue['text'],glyph,bbox))
                d.text((gx,round(y)),glyph,font=font,fill=color,anchor='ls')
            x+=size
    cue.update(kind=kind,box=box,head=coords.get(rid),dots=dots,scene=i+1)
    return img,fill,stroke

def srt(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def build(p,temp):
    temp.mkdir(exist_ok=True,parents=True)
    fonts=p.parent/'v001/fonts'
    f=(ImageFont.truetype(str(fonts/'NotoSansCJKsc-Regular.otf'),76),ImageFont.truetype(str(fonts/'NotoSans-Regular.ttf'),48))
    rows=read(p/'reading.json')
    validate(read(p/'script.snapshot.json'),rows)
    tl=read(p/'audio/timeline.json')
    if tl['reading_sha256']!=digest(p/'reading.json') or tl['mix_sha256']!=digest(p/'audio/dialogue.flac'):
        raise ValueError('音频或读音表已改，请重建')
    shots=read(p/'staging.json')
    cues=timed(rows,tl,(p/'phrasing.txt').read_text().splitlines())
    blank=Image.new('RGBA',(W,H))
    blank.save(temp/'empty.png')
    timeline={0:'empty.png'}
    for i,c in enumerate(cues):
        image,fill,stroke=layout(c,shots,f)
        intro=c['dots'] and (not i or cues[i-1]['unit_id']!=c['unit_id'])
        for k,(x,y,r) in enumerate(c['dots']):
            ImageDraw.Draw(image).ellipse((x-r,y-r,x+r,y+r),fill,stroke,3)
        if intro:
            for j in range(1,4):
                frame=blank.copy()
                for x,y,r in c['dots'][:j]:
                    ImageDraw.Draw(frame).ellipse((x-r,y-r,x+r,y+r),fill,stroke,3)
                name=f'{i}_intro{j}.png'
                frame.save(temp/name)
                timeline[max(cues[i-1]['end'] if i else 0,c['start']-8+2*j)]=name
        name=f'{i}.png'
        image.save(temp/name)
        timeline[c['start']]=name
        timeline[c['end']]='empty.png'
    events=sorted(timeline.items())
    concat=['ffconcat version 1.0']
    for (start,file),(end,_) in zip(events,events[1:]):
        concat.extend(['file '+file,f'duration {(end-start)/FPS:.4f}'])
    concat.append('file empty.png')
    (temp/'list.txt').write_text('\n'.join(concat)+'\n')
    write(p/'subtitles.ruby.json',dict(fps=FPS,reading_sha256=tl['reading_sha256'],cues=cues))
    (p/'subtitles.srt').write_text(''.join(f"{i+1}\n{srt(c['start_s'])} --> {srt(c['end_s'])}\n{c['text']}\n\n" for i,c in enumerate(cues)).rstrip()+"\n")
    print(len(cues),'cues')
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))

def thought_layer(illustration, size=(630,390)):
    """Cloud-shaped, antialiased picture insert. Composite apart from spoken text."""
    w,h=size
    mask=Image.new('L',(w*2,h*2))
    draw=ImageDraw.Draw(mask)
    draw.ellipse((.18*w,.16*h,1.82*w,1.84*h),fill=255)
    for i in range(12):
        angle=math.pi*i/6
        x=w+.71*w*math.cos(angle)
        y=h+.67*h*math.sin(angle)
        draw.ellipse((x-.28*w,y-.32*h,x+.28*w,y+.32*h),fill=255)
    mask=mask.resize(size,Image.Resampling.LANCZOS)
    layer=Image.new('RGBA',size,'#fff9ed')
    pic=illustration.copy().convert('RGBA')
    pic.thumbnail((round(w*.74),round(h*.71)))
    layer.alpha_composite(pic,((w-pic.width)//2,(h-pic.height)//2))
    layer.putalpha(mask)
    return layer
