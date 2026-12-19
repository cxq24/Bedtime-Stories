"""FR001. Real word cues, fixed fore-edge, story-specific running head."""
import os,sys,math,bisect,subprocess as sp
from pathlib import Path
from functools import lru_cache
from types import SimpleNamespace
import numpy as np, cv2 as cv
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'tools'))
args=sys.argv[1:]; sys.argv=['build.py','1']
import build as m, curl
from build import b, font, cues, units, lead, duration, turns, speech
os.chdir(HERE); temp=HERE.parents[1]/'tmp'
# The binding, top block and dividing rule never move. The sheet underneath curls.
Y=216; A=224; bottom=1776
# Units are indexed from 1. / is a line break, | a new cue at a real word.
phrases={
3:'一只小松鼠站在面前，/怀里抱着一捆干草，|蓬松的尾巴上挂着两片落叶。',
4:'上午，团团刚把东西/搬进新树洞。|他出门找些干草铺床，|回来时，/却认不出自己的家了。',
8:'他把干草放在脚边，/掰着爪子数。',
17:'皮皮看看自己的脚，/又看看头顶交错的树枝。',
22:'从这里望过去，/一丛蕨叶挡着一丛蕨叶，|树根绕来绕去。|他刚才在树枝间经过的小路，|到了地上，/竟然一点也不像了。',
23:'他把草捆往树根旁放稳，/爬上一根低枝。',
28:'皮皮转过身，/朝池塘的方向走了几步。',
29:'一根枯枝从岸边伸出去，/弯弯的枝头搭在水面上。',
31:'团团沿着树枝挪过去，/探头望了望。',
35:'这回，池塘到了左边。|两片宽叶子后面，/露出一根弯弯的小树枝。',
38:'他轻轻跳过去，拨开叶子。',
39:'树洞里，浅蓝色的小毯子/卷在一边。|上午放好的三颗榛子，/还整整齐齐地靠着洞壁。',
40:'团团把头伸进去，又退出来，/长长地松了一口气。',
46:'皮皮忍不住笑了，/团团也笑起来。',
48:'皮皮从地上走，/绕过扁石头，|再沿着露出地面的/粗树根往前。',
49:'团团从低枝上走，/经过分叉的树杈，|再转向那根能看见池塘的弯枝。',
50:'到了放干草的地方，/团团跳下来，重新抱起草捆。',
53:'原来，那块扁石头/藏在蕨叶后面。|原来，快到家时，/有根树根会把小路分成两边。',
54:'回到树下，/团团把干草搬进洞里，|一点点铺平，再展开小毯子。',
57:'团团从门口探出脑袋，/手里捏着一颗榛子。',
59:'皮皮赶紧举起篮子。|榛子落进去，轻轻响了一声。',
62:'团团看看门外那根弯树枝，/又往下面的小路看了看。',
65:'团团回头望了一眼，/伸爪摸摸柔软的干草。',
68:'过了一小会儿，/门口又露出半张脸。'}
def frame(t):return round(25*t)
events=[]
for n,u in enumerate(units,1):
    if u['speaker_id']!='narrator':continue
    text=phrases.get(n,u['text'])
    assert text.replace('/','').replace('|','')==u['text'],n
    pos=0; indices={}
    for w in u['boundaries']:
        indices[pos]=frame(u['start_s']-u['trim_start_s']+w['offset']/1.e7);pos+=len(w['text'])
    pos=0
    for block in text.split('|'):
        start=indices[pos] if pos else frame(u['start_s'])
        if events and start-events[-1][1]<=10: events[-1][1]=start
        if pos:events[-1][1]=start
        end=frame(u['end_s'])+4
        events.append([start,end,block,n])
        pos+=len(m.flatten(block))
    assert sum(len(z['text']) for z in u['boundaries'])==pos
assert all(r[1]-r[0]>=26 for r in events)
assert all(z[0]>=r[1] for r,z in zip(events,events[1:]))
origin=b.page
@lru_cache(None)
def paper():
    im=origin(0)[:Y].copy()
    im[49:,49:1031]=b.stock()[49:Y,49:1031]
    for y,t in [(Y-7,1),(Y-2,3)]:cv.line(im,(39,y),(1041,y),b.GOLD,t,cv.LINE_AA)
    return im

@lru_cache(None)
def twig():
    # Draw at 4x resolution. Brown ink, hazel leaves with pale central veins and nuts.
    s=4
    im=Image.new('RGBA',(184*s,144*s));d=ImageDraw.Draw(im)
    def pts(seq):return [(round(x*s),round(y*s)) for x,y in seq]
    def stroke(seq,c,w=1):d.line(pts(seq),fill='#'+c,width=round(s*w),joint='curve')
    def curve(a,h,b):
        return [tuple((1-t)**2*np.array(a)+2*t*(1-t)*np.array(h)+t*t*np.array(b)) for t in np.linspace(0,1,25)]
    def polygon(seq,c):d.polygon(pts(seq),fill='#'+c)
    def leaf(a,b,w,col,light):
        x,y=a;v=np.subtract(b,a);n=np.array([-v[1],v[0]])/np.linalg.norm(v)
        L=a+.42*v+n*w;R=a+.39*v-n*w*.72
        mid=curve(a,a+.45*v+n*w*.19,b)
        polygon(curve(a,L,b)+curve(b,R,a),col);polygon(curve(a,L,b)+mid[::-1],light)
        stroke(mid,'ddd091',1.05)
        for j in [.24,.42,.57]:
            for k in [-1,1]:stroke([mid[round(j*24)],a+v*(j+.12)+n*w*k*.32],'d9c67d',.65)
    stroke(curve((8,113),(60,95),(158,30)),'805333',3)
    stroke(curve((38,102),(42,61),(30,30)),'926440',1.8)
    stroke(curve((78,78),(105,55),(105,17)),'875934',1.8)
    stroke(curve((91,72),(110,91),(154,85)),'93603b',2)
    for a,z,w,c,l in [((113,56),(171,15),23,'647140','92924c'),((114,55),(174,50),17,'ae672b','d3a340'),((102,48),(88,6),16,'5d703b','8e9141'),((118,83),(172,71),17,'596934','7f873d'),((110,82),(155,109),16,'847b3f','b2a252'),((43,79),(64,22),20,'576c3a','758c47'),((41,73),(5,37),17,'b16930','ce9146'),((55,95),(29,130),14,'777537','a49e4c'),((80,79),(70,43),13,'979339','bab456')]:leaf(a,z,w,c,l)
    for sx,sy,angle in [(88,107,.33),(56,116,-.28)]:
        def pt(x,y):return (sx+x*math.cos(angle)-y*math.sin(angle),sy+y*math.cos(angle)+x*math.sin(angle))
        stroke([pt(0,-29),pt(-2,-12)],'674126',2)
        polygon([pt(x,y) for x,y in curve((-13,-8),(-15,10),(0,19))+curve((0,19),(16,9),(13,-8))],'9c4b28')
        polygon([pt(x,y) for x,y in curve((-11,-8),(-14,8),(0,17))+curve((0,17),(8,4),(6,-8))],'c07633')
        stroke([pt(-8,0),pt(-7,5),pt(-4,9)],'ecc277',2)
        polygon([pt(x,y) for x,y in curve((-15,-5),(0,-24),(15,-5))+curve((15,-5),(0,4),(-15,-5))],'71442a')
        for k in range(-2,3):stroke([pt(4*k,-7),pt(4*k+1,-6)],'d99851',1.7)
    return im.resize((184,144),Image.Resampling.LANCZOS)
@lru_cache(None)
def head(block=None):
    im=Image.fromarray(paper()[:,:,::-1]);d=ImageDraw.Draw(im)
    def center(txt,y,ft,ink):
        box=d.textbbox((0,0),txt,font=ft)
        x=540-(box[0]+box[2])/2
        if txt[-1] in '，。？':x+=ft.size*.16
        assert x+box[0]>=103 and x+box[2]<=977,(block,box)
        d.text((round(x),round(y-(box[1]+box[3])/2)),txt,font=ft,fill=ink)
    if not block:
        center('森 林 居 民   ·   01',82,font(35,True),'#796237')
        center(m.title,153,font(67,True),'#693722')
        for x in [310,770]:
            d.line((x-74,82,x+74,82),fill='#b98d49',width=2)
            d.polygon([(x-7,82),(x,75),(x+7,82),(x,89)],fill='#a76c31')
        spr=twig();x=73
    else:
        rows=block.split('/')
        for r,z in enumerate(rows):
            center(z,128+(r-(len(rows)-1)/2)*73,font(min(63,864//len(z)),True),'#47291c')
        small=max(map(len,rows))>=12
        spr=twig().resize((46,36) if small else (94,74),Image.Resampling.LANCZOS);x=55 if small else 73
    for k in range(2):
        piece=spr if k==0 else spr.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        im.paste(piece,(x if k==0 else 1080-x-piece.width,128-piece.height//2),piece)
    return np.asarray(im)[:,:,::-1].copy()
# Each painting fills the same 968 x 1552 aperture, undistorted. Crop only outer foliage.
crop=[10,70,5,82,60,37,0,0,0,0,0,58,86,78,64,37,0,58,68,0,0,0]
@lru_cache(None)
def page(p):
    base=origin(p).copy()
    base[:Y]=head()
    base[Y:bottom,50:1030]=b.stock()[Y:bottom,50:1030]
    art=cv.resize(m.source(p),(968,1720),interpolation=cv.INTER_LANCZOS4)
    base[A:bottom,56:1024]=art[crop[p]:crop[p]+bottom-A]
    cv.rectangle(base,(55,A-1),(1024,bottom),(121,166,190),2,cv.LINE_AA)
    return base
b.page=page
# Use original curl field on the independent lower sheet. No title or caption on the back.
back=b.reverse()[Y:].copy()
cv.line(back,(34,7),(1046,7),b.GOLD,3)
curl.H=1920-Y
@lru_cache(None)
def grid():return np.meshgrid(np.arange(1080,dtype='f'),np.arange(curl.H,dtype='f'))
curl.b=SimpleNamespace(grid=grid,smooth=b.smooth,reverse=lambda:back)
def project(p,x,y):return (56+round(x*968/136),A+round(y*1720/242)-crop[p])
# Positions in the 136x242 painting proof. Body centres, then a point just off the head.
# Dots can point sideways or up when the speaker sits high in the tree.
where={
    0:(66, 29, 34, 73),
    9:(74, 28, 94, 62),
    10:(81, 28, 94, 62),
    11:(54, 29, 39, 70),
    13:(64, 54, 34, 105),
    14:(62, 54, 34, 105),
    15:(55, 56, 34, 105),
    16:(100, 68, 103, 109),
    17:(53, 61, 42, 116),
    18:(53, 61, 42, 116),
    20:(76, 61, 102, 109),
    21:(64, 49, 42, 94),
    22:(55, 49, 42, 94),
    23:(94, 54, 95, 95),
    24:(46, 58, 42, 94),
    27:(88, 49, 95, 95),
    28:(28, 33, 61, 46),
    29:(34, 121, 85, 115),
    38:(37, 149, 41, 106),
    39:(94, 24, 110, 58),
    40:(73, 26, 55, 63),
    41:(71, 26, 55, 63),
    46:(105, 35, 61, 78),
    48:(50, 38, 32, 79),
    49:(67, 38, 32, 79),
    55:(83, 57, 82, 96),
    62:(66, 117, 80, 79),
    63:(95, 66, 94, 94),
    66:(55, 53, 37, 95),
    75:(39, 142, 44, 99),
    76:(39, 142, 44, 99),
    87:(36, 35, 76, 51),
    90:(45, 32, 78, 52),
    91:(40, 42, 34, 85),
    94:(31, 44, 77, 55),
    96:(40, 43, 34, 85),
    99:(73, 169, 33, 107),
    103:(73, 169, 33, 107),
}
breaks={0: 6, 9: 6, 13: 9, 14: 7, 17: 3, 18: 5, 20: 8, 21: 9, 22: 5, 27: 3, 29: 3, 40: 4, 41: 9, 46: 4, 49: 11, 66: 5, 75: 6, 76: 4, 91: 5, 94: 4, 96: 3, 99: 10, 103: 3}
# Split a high-branch question and the tree-hole reply on measured word boundaries.
def divide(i,n,at,token):
    u=units[n-1];w=next(w for w in u['boundaries'] if w['text']==token)
    cut=frame(u['start_s']-u['trim_start_s']+w['offset']/1.e7)
    c=cues[i];assert c['start']<cut<c['end']
    z=dict(c);z.update(start=cut,text=c['text'][at:],tokens=c['tokens'][at:])
    c.update(end=cut,text=c['text'][:at],tokens=c['tokens'][:at])
    assert z['text'].startswith(token)
    assert ''.join(x['hanzi'] for x in z['tokens'])==z['text']
    where[len(cues)]=where[i]
    breaks[len(cues)]=3 if i==38 else 4
    cues.append(z);speech.insert(speech.index(c)+1,z)
divide(38,25,5,'门口')
divide(94,63,7,'明天')
def rows(i):
    tok=cues[i]['tokens']
    cut=breaks.get(i)

    return [tok[:cut],tok[cut:]] if cut else [tok]
@lru_cache(None)
def printed(i):
    c=cues[i]; p=c['page']; im=page(p).copy()
    x,y,hx,hy=where[i]
    cx,cy=project(p,x,y);tx,ty=project(p,hx,hy)
    ls=rows(i)
    py=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',41)
    ws=[[42 if not z['pinyin'] else max(80,math.ceil(py.getlength(z['pinyin']))+9) for z in row] for row in ls]
    w=min({28:314,29:428,38:502,46:408,75:490,76:476,91:465,94:390,105:404,104:460,96:437,90:442,87:271}.get(i,850),max(252,76+max(map(sum,ws))))
    h=46+128*len(ls)
    cx=int(np.clip(cx,92+w/2,988-w/2));cy=int(np.clip(cy,A+28+h/2,1748-h/2))
    l=cx-w//2; t=cy-h//2
    bg,stroke=('#f4f4ff','#615377') if c['speaker_id']=='pipi' else ('#fff2d6','#92462a')
    layer=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(layer)
    d.rounded_rectangle((l,t,l+w,t+h),56,fill=bg,outline=stroke,width=3)
    bx,by=np.clip(tx,l+50,l+w-50),np.clip(ty,t+44,t+h-44)
    if abs(ty-cy)-h/2>abs(tx-cx)-w/2:by=t+h if ty>cy else t
    else: bx=l+w if tx>cx else l
    dist=math.dist((bx,by),(tx,ty))
    if dist<77 or dist>368:print('route',i,round(dist))
    for j,f in enumerate([.20,.54,.90]):
        rr=[15,11,7][j];xx=round(bx+(tx-bx)*f);yy=round(by+(ty-by)*f)
        d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=bg,outline=stroke,width=2)
    for j,row in enumerate(ls):
        advance=np.array(ws[j],float);advance*=min(1,(w-66)/advance.sum())
        xx=cx-advance.sum()/2; yy=cy+round(128*(j-(len(ls)-1)/2))
        for z,step in zip(row,advance):
            mx=round(xx+step/2)
            for word,ft,base,color in [(z['pinyin'],py,yy-16,stroke),(z['hanzi'],font(65),yy+56,'#39291f')]:
                if not word:continue
                while word not in '，。！？、…—' and ft.getlength(word)>step-3:ft=ft.font_variant(size=ft.size-1)
                box=d.textbbox((mx,base),word,font=ft,anchor='ms')
                assert l+4<=box[0] and box[2]<=l+w-4 and t+4<=box[1] and box[3]<=t+h-4,(i,box)
                d.text((mx,base),word,font=ft,anchor='ms',fill=color,stroke_width=int(ft.size>49))
            xx+=step
    a,y,x2,y2=layer.getbbox();a-=20;y-=20;x2+=20;y2+=25
    tile=layer.crop((a,y,x2,y2))
    shade=Image.new('RGBA',tile.size,(48,32,13,0))
    shade.putalpha(tile.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v:v*.29));shade.alpha_composite(tile)
    arr=np.asarray(shade);b.blend(im[y:y2,a:x2],arr[:,:,:3][:,:,::-1],arr[:,:,3])
    return im
def proof():
    cards=[]
    for c in speech:
        i=cues.index(c)
        art=cv.resize(printed(i),(171,304),interpolation=3)
        cv.putText(art,str(i),(8,293),0,.54,(0,0,172),2)
        cards.append(art)
        print(i,'/'.join(''.join(t['hanzi'] for t in r) for r in rows(i)))
    for j in (0,20):
        lst=cards[j:j+20]
        while len(lst)<20:lst.append(lst[-1])
        cv.imwrite(str(temp/f'hcard{j}.jpg'),np.vstack([np.hstack(lst[x:x+5]) for x in range(0,20,5)]))
if 'proof' in args:proof()

def state(f):
    # A short crossfade only when changing modes. No title flashes between narrator lines.
    for s,e,block,n in events:
        if s<=f<e:return block,1.
    for s,e,block,n in events:
        if s-5<f<s:return block,b.smooth(s-5,s,f)
        if e<=f<e+4:return block,1-b.smooth(e-1,e+4,f)
    return None,0.
def mode(f):
    txt,mix=state(f)
    if txt is None:return head()
    if mix==1:return head(txt)
    return cv.addWeighted(head(),1-mix,head(txt),mix,0)
idx={id(c):j for j,c in enumerate(cues)}
def lower(f,p):
    c=m.cue_at(f,p)
    return (printed(idx[id(c)]) if c else page(p))[Y:]
def key(f):
    if f<20 or f>=duration-60:return f
    p=bisect.bisect_right([end for _,end in turns],f)
    if p<len(turns) and f>turns[p][0]:return f
    return p,id(m.cue_at(f,p)),state(f)
def picture(f):
    if f<20:return m.opening(f,False)
    p=bisect.bisect_right([end for _,end in turns],f)
    if f>=duration-60:return cv.convertScaleAbs(page(p),alpha=1-.94*b.smooth(duration-60,duration-1,f))
    img=lower(f,p)
    if p<len(turns) and f>turns[p][0]:
        start,end=turns[p];k=round((f-start)*26/(end-start))
        img=curl.curl(img,lower(f,p+1),k)
    return np.vstack([mode(f),img])
def render():
    # Copy the exact AAC stream (intro, voice, foley, tail) from the first release.
    def writer(name,size,quality,rate):
        return sp.Popen(['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','yuv420p','-s',size,'-r','25','-i','-','-i','../initial-v1/video.mp4','-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','3' if name=='video' else '1','-preset','veryfast','-crf',str(quality),'-maxrate',str(rate)+'k','-bufsize',str(rate*2)+'k','-g','250','-colorspace','smpte170m','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart',str(HERE/(name+'.mp4'))],stdin=sp.PIPE)
    full=writer('video','1080x1920',18,2490);small=writer('phone','540x960',21,920)
    f=-lead
    while f<duration:
        k=key(f);z=f+1
        while z<duration and key(z)==k:z+=1
        pic=picture(f)
        a=cv.cvtColor(pic,cv.COLOR_BGR2YUV_I420)
        p=cv.cvtColor(cv.resize(pic,(540,960),interpolation=3),cv.COLOR_BGR2YUV_I420)
        for _ in range(z-f):full.stdin.write(a);small.stdin.write(p)
        if (f+lead)//300!=(z+lead)//300:print(z+lead,flush=True)
        f=z
    full.stdin.close();small.stdin.close()
    assert full.wait()==0 and small.wait()==0
    print('done',f+lead)
if 'render' in args:render()
