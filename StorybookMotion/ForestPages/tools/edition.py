"""Render a fixed-header edition of FR002–010. Use a separate Python process per episode."""
import os,sys,math,bisect,json,re,subprocess as sp
from pathlib import Path
from functools import lru_cache
from types import SimpleNamespace
import numpy as np, cv2 as cv
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ep=int(sys.argv[1]); assert 2<=ep<=10
args=sys.argv[2:];sys.argv=sys.argv[:2]
D=Path(__file__).resolve().parents[1]
os.chdir(D)
if ep>=6:
    import woodland as m
elif ep==5:
    import moth as m
else:
    import build as m
import curl
from paint import font
from layouts import positions,divide,crops
if ep>=6:
    crops[ep]=m.crops
    positions[ep]=m.positions
b=m.b; lead=m.lead;duration=m.duration;turns=m.turns
HERE=D/m.name/'header-v1';HERE.mkdir(exist_ok=True,parents=True)
temp=D/'tmp';temp.mkdir(exist_ok=True)
units=json.loads((m.P/'audio/timeline.json').read_text())['units']
Y=216; A=224; bottom=1776
def frame(t):return round(25*t)
def clean(s):return re.sub(r'[^一-鿿a-zA-Z0-9]','',s)
def plain(u):return u.get('display',u['text'])
def time_at(u,pos):
    if pos==0:return frame(u['start_s'])
    v=0
    for word in u['boundaries']:
        if pos==v:return frame(u['start_s']-u['trim_start_s']+word['offset']/1e7)
        v+=len(word['text'])
    raise ValueError((u['unit_id'],pos))
def wrap(u):
    # Choose clauses at original punctuation. Each card has at most two lines.
    txt=plain(u);parts=re.findall(r'[^，。；！？、]+[，。；！？、]*',txt)
    for k in ['已经在巢里挪了三回。','一根细枝拨平。','一根根活动了一遍。','不同形状的落叶。','已经排成一小行。','栗栗门前的大叶子上。','今晚开放的小白花。']:
        parts=[piece for a in parts for piece in ([a[:-len(k)],k] if a.endswith(k) and len(a)>14 else [a])]
    if ep>=6:parts=m.break_clauses(parts)
    assert ''.join(parts)==txt
    @lru_cache(None)
    def opt(i):
        if i==len(parts):return 0,[]
        choices=[]
        for j in range(i+1,len(parts)+1):
            first=''.join(parts[i:j])
            if len(first)>14:break
            for k in range(j,len(parts)+1):
                second=''.join(parts[j:k]);length=len(second)
                if length>14:break
                a=len(first)+length
                if a>24:break
                cost,rest=opt(k)
                score=cost+8+max(0,7-a)*4+max(0,a-19)*2
                if second:score+=.55*abs(length-len(first))+1
                if k<len(parts) and parts[k-1][-1] not in '。！？；':score+=3
                if any('。' in r[:-1] for r in (first,second)):score+=6
                choices.append((score,[first+('/'+second if second else '')]+rest))
        return min(choices,default=(9999,[]))
    result=opt(0)[1]
    assert ''.join(result).replace('/','')==txt,(txt,result)
    return result
events=[]
for n,u in enumerate(units,1):
    if u['speaker_id']!='narrator':continue
    pos=0
    pieces=wrap(u)
    if ep==2 and n==25:pieces=['他到近旁的枝上舒展双腿。','伸左腿，伸右腿，','最后连脚趾也/一根根活动了一遍。']
    if ep==2 and n==21:pieces=['爸爸小心地站起来。','妈妈接过他的位置，/把两颗蛋拢到身下。','爸爸没有马上飞走，','先把旁边翘起来的/一根细枝拨平。']
    if ep==5 and n==28:pieces=['回去时，栗栗把小布收起来。','两只小蛾一前一后飞过矮树枝，','一根直触角、/一根弯触角的小夜蛾，','停在前面等了等。']
    if ep==5 and n==6:pieces=['小棕蛾赶紧收回前脚。','栗栗把一块小布铺在树根上，/请两位新朋友等一等。','皮皮还没有来，','他们约好一起看/今晚开放的小白花。']
    assert ''.join(pieces).replace('/','')==plain(u)
    for block in pieces:
        start=time_at(u,pos)
        if events and (pos or start-events[-1][1]<=10):events[-1][1]=start
        events.append([start,frame(u['end_s'])+3,block,n])
        pos+=len(clean(block))
assert all(e>s for s,e,txt,n in events)
assert all(a[1]<=z[0] for a,z in zip(events,events[1:]))
cues=m.cues;speech=m.speech
for c in speech:
    c['tokens']=c.get('tokens') or sum(c['lines'],[])
assert clean(''.join(c['text'] for c in speech))==clean(''.join(plain(u) for u in units if u['speaker_id']!='narrator'))
assert clean(''.join(q['text'] for q in m.series['utterances']))==clean(''.join(plain(u) for u in units))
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
        center(f'森 林 居 民   ·   {ep:02d}',82,font(35,True),'#796237')
        center(m.title,153,font(min(67,560//len(m.title)),True),'#693722')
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
@lru_cache(None)
def viewport(p):
    h,w=m.source(p).shape[:2];s=max(968/w,1552/h)
    W,H=round(w*s),round(h*s)
    return W,H,(W-968)//2,round((H-1552)*crops[ep].get(p+1,.42))
@lru_cache(None)
def page(p):
    base=origin(p).copy();base[:Y]=head()
    base[Y:bottom,50:1030]=b.stock()[Y:bottom,50:1030]
    W,H,x,y=viewport(p)
    base[A:bottom,56:1024]=cv.resize(m.source(p),(W,H),interpolation=cv.INTER_LANCZOS4)[y:y+1552,x:x+968]
    cv.rectangle(base,(55,A-1),(1024,bottom),(121,166,190),2,cv.LINE_AA)
    return base
b.art=lambda _:np.zeros((1720,968,3),np.uint8)
b.page=page
# Use original curl field on the independent lower sheet. No title or caption on the back.
back=b.reverse()[Y:].copy()
cv.line(back,(34,7),(1046,7),b.GOLD,3)
curl.H=1920-Y
@lru_cache(None)
def grid():return np.meshgrid(np.arange(1080,dtype='f'),np.arange(curl.H,dtype='f'))
curl.b=SimpleNamespace(grid=grid,smooth=b.smooth,reverse=lambda:back)
def project(p,x,y):
    W,H,dx,dy=viewport(p)
    return 56+round(x*W/136)-dx,A+round(y*H/242)-dy
def rows(i):
    tok=cues[i]['tokens']
    if ep>=5:return cues[i]['lines']
    cut=divide.get(ep,{}).get(i)
    return [tok[:cut],tok[cut:]] if cut else cues[i]['lines']
def position(c):return positions[ep][c['page']+1,c['speaker_id']]
@lru_cache(None)
def printed(i):
    c=cues[i]; p=c['page']; im=page(p).copy()
    x,y,hx,hy=position(c)[:4]
    cx,cy=project(p,x,y);tx,ty=project(p,hx,hy)
    ls=rows(i)
    py=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',41)
    ws=[[42 if not z['pinyin'] else max(80,math.ceil(py.getlength(z['pinyin']))+9) for z in row] for row in ls]
    w=min((position(c)+(850,))[4],max(252,76+max(map(sum,ws))))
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
    if dist<77 or dist>510:print('route',i,round(dist))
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
    for i,j in enumerate(events):head(j[2])
    cards=[]
    for c in speech:
        i=cues.index(c)
        art=cv.resize(printed(i),(144,256),interpolation=3)
        cv.putText(art,str(i),(9,248),0,.54,(0,0,180),2)
        cards.append(art)
    while len(cards)%6:cards.append(np.zeros_like(cards[0]))
    cv.imwrite(str(temp/f'layout{ep}.jpg'),np.vstack([np.hstack(cards[i:i+6]) for i in range(0,len(cards),6)]))
    print('header',events)
if 'proof' in args:proof()
def state(f):
    if any(c["start"]<=f<c["end"] for c in speech):return None,0.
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
    if f<20 or (ep==4 and f<95) or f>=duration-60:return f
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
    out=np.vstack([mode(f),img])
    if ep==4 and f<95:maple(out,f)
    return out
def maple(im,f):
    # Continue FR004's maple landing after the pop-up, above the pool and below the header.
    from sample import key,leaf,place,arc,smooth,sin,pi,cos
    t=(f+lead)/25
    # A real red maple from the story falls into the pool as the picture opens.
    if 1.54<t<5.75:
        x=key(t,1.54,164,2.36,298,3.06,89,3.81,278,4.35,254,5.75,296)
        y=key(t,1.54,883,2.19,514,2.92,677,3.6,1260,4.22,1538,5.75,1542)
        if t>4.19:
            for a in (0,.24,.55):
                z=t-4.19-a
                if 0<z<1:
                    ov=im.copy()
                    arc(ov,262,1559,24+154*z,6+39*z,(199,243,255),3,0,8,166)
                    arc(ov,262,1560,24+154*z,6+39*z,(99,168,181),2,0,192,331)
                    cv.addWeighted(im,1-.61*sin(pi*z),ov,.61*sin(pi*z),0,im)
        place(im,leaf(),x,y,key(t,1.54,0,2.25,.79,3.21,.68,4.22,.52),49-207*smooth(1.54,4.22,t),.84+.16*cos(7*t),1-smooth(4.89,5.75,t),.85)

def render():
    # Only use a fresh directory. Rerunning a verified batch must not overwrite a release.
    if ep>=6 and any((HERE/n).exists() for n in ('phone.mp4','video.mp4','checks.json')):
        import hashlib
        if (HERE/'checks.json').is_file():
            check=json.loads((HERE/'checks.json').read_text())
            if check['episode']==m.name and all(
                    hashlib.sha256((HERE/(key+'.mp4')).read_bytes()).hexdigest()==check['videos'][key]['sha256']
                    for key in ('video','phone')):
                print('Verified output already exists',m.name)
                return
        raise FileExistsError(f'Inspect existing output before rendering in {HERE}')
    # FR002–004 reuse AAC. Later chapters mix page sounds with the source reading.
    def writer(name,size,quality,rate):
        return sp.Popen(['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','yuv420p','-s',size,'-r','25','-i','-','-i',str(HERE.parent/'initial-v1'/'video.mp4') if ep<5 else str(temp/(m.name+'.wav')),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','3' if name=='video' else '1','-preset','veryfast','-crf',str(quality),'-maxrate',str(rate)+'k','-bufsize',str(rate*2)+'k','-g','250','-colorspace','smpte170m','-color_primaries','bt709','-color_trc','bt709','-c:a','copy' if ep<5 else 'aac','-b:a','144k','-movflags','+faststart',str(HERE/(name+'.mp4'))],stdin=sp.PIPE)
    if ep>=5:m.audio()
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
