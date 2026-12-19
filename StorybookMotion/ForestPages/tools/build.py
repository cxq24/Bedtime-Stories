"""Run python build.py EPISODE [proof] from this directory. Original narration timing, 25 fps."""
import sys, subprocess as sp, json, os, math, wave, time, re, bisect
from pathlib import Path
from functools import lru_cache
import cv2 as cv, numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.signal import butter,sosfilt
D=Path(__file__).resolve().parents[1]
os.chdir(D)
(D/"tmp").mkdir(exist_ok=True)
R=D.parents[1]
sys.path.insert(0,str(D/'FR004/legacy/page-tests'))
import sample as b, book
from curl import curl
from paint import font
cv.setNumThreads(1)
ep=int(sys.argv[1]); name=f'FR{ep:03}'
folder=D/name/'initial-v1';folder.mkdir(exist_ok=True,parents=True)
P=R/'episodes'/name.lower()/('v001' if ep==1 else 'v003')
def read(p):return json.loads(p.read_text())
series=read(R/'docs/story-development/forest-residents/结构化JSON/series_v001.json')['episodes'][ep-1]
assert series['id']==name and [q['text'] for q in series['utterances']]==[q['text'] for q in read(P/'script.snapshot.json')['utterances']]
title=series['title']
cues=read(P/'subtitles.ruby.json')['cues']
A=D/'FR004/legacy/watercolor/art'
voice=[None,P/'audio/dialogue.mp3',P/'audio/dialogue.flac',P/'audio/dialogue-aac.m4a',A/'dialogue-aac.m4a'][ep]
duration=[0,6824,4117,3743,4156][ep]; lead=51
nframes=duration+lead
if ep==1:
    pages=[(round(r['start_s']*25),r['id']) for r in read(P/'storyboard.json')['shots']]
    artdir=P/'images'
elif ep==2:
    pages=[(0,'S01'),(605,'S02'),(650,'S03'),(1090,'S05'),(1258,'S04'),(1546,'S05'),(1599,'S04'),(1750,'S06'),(2007,'S07'),(2212,'S08'),(2575,'S09'),(2880,'S08'),(3486,'S10'),(3527,'S11')]
    artdir=P.parent/'v001/images'
elif ep==3:
    pages=[(x,f'{i+1:02}') for i,x in enumerate(read(P/'checks/source-stills.json')['cuts_abs_frames'][:-1])]
    pages[9]=(2872,'10')
    artdir=P/'art'
else:
    pages=[(int(k),s) for s,k in re.findall(r"\('([\dfrgb]+)',(\d+),'",(P/'render.py').read_text())]
    artdir=A
    assert len(pages)==19
marks=[s for s,_ in pages];files=[artdir/(s+('.png' if ep==2 else '.jpg')) for _,s in pages]
turns=[(x-14,x+12) for x in marks[1:]]
if ep==4:turns[:5]=b.TURNS
if ep==1:
    # Use source WordBoundary times for reflow; never display a punctuation-only card.
    units=read(P/'audio/timeline.json')['units']
    for c in cues:
        c.update(start=round(c['start_s']*25),end=round(c['end_s']*25))
    for i,j in [(9,10),(14,15),(17,18),(40,41),(48,49),(75,76),(94,95),(99,100)]:
        x,y=cues[i],cues[j]
        assert x['unit_id']==y['unit_id']
        tok=x['tokens']+y['tokens']
        split={9:12,14:13,17:10,40:10,48:7,75:12}.get(i,len(tok))
        if split<len(tok):
            u=next(z for z in units if z['unit_id']==x['unit_id'])
            heard=sum(bool(t['pinyin']) for t in tok[:split])
            pos=0
            for w in u['boundaries']:
                if pos>=heard:break
                pos+=len(w['text'])
            mid=round(25*(u['start_s']+w['offset']/1e7-u['trim_start_s']))
            if x['start']<mid<y['end']: x['end']=y['start']=mid
        else:x['end']=y['end']
        for z,t in [(x,tok[:split]),(y,tok[split:])]:
            z['tokens']=t;z['text']=''.join(q['hanzi'] for q in t)
# Check all dialogue events against the source text, not synthesized substitutes.
flatten=lambda s:re.sub(r'[^\u3400-\u9fff0-9A-Za-z]','',s)
assert flatten(''.join(c['text'] for c in cues))==flatten(''.join(z['text'] for z in series['utterances']))
speech=[c for c in cues if c['speaker_id']!='narrator' and c['text']]
def page_at(f):return bisect.bisect_right(marks,f)-1
for c in speech:
    c['page']=page_at((c['start']+c['end'])/2)
    if not 'tokens' in c:c['tokens']=sum(c['lines'],[])
# Avoid collecting a new speech card on the old sheet.
def cue_at(f,p):
    for c in speech:
        if c['page']!=p:continue
        if c['start']<=f<c['end']:return c
        if p<len(turns):
            a,end=turns[p]
            if c['start']<=a<c['end']<=f<end:return c
    return None

# Measured in 145 x 258 proof coordinates for the first two episodes.
heads1={0:((43,78),None),2:((45,73),(103,66)),3:((28,113),None),4:((41,120),(107,114)),5:((47,104),(96,100)),6:((82,28),(105,99)),7:((60,44),None),8:((54,61),(116,61)),9:(None,(46,78)),10:((43,87),None),11:((78,100),None),13:((88,38),None),14:((38,95),(92,93)),16:((52,30),None),19:((108,31),None),20:((105,33),(31,98)),21:((19,65),None)}
heads2={1:((88,21),),3:((65,25),(112,56)),5:((75,37),),6:((66,10),),8:((103,34),(52,56)),9:((56,39),(98,58)),11:((89,50),(39,37))}
@lru_cache(None)
def source(i):
    v=cv.imread(str(files[i]));assert v is not None,files[i]
    return v
def shift(p):
    if ep==2:return 454
    if ep==1:return {0:100,2:165,6:390,7:348,8:204,9:90,10:130,13:340,16:385,19:378,20:390,21:206}.get(p,0)
    return 0

@lru_cache(None)
def sheet(p):
    img=source(p);sh=shift(p)
    if ep==4:return b.art(pages[p][1])
    if ep==2:
        # Use the unused lower mist for a night-sky heading above the owls.
        w=968; h=round(img.shape[0]*w/img.shape[1])
        img=cv.resize(img,(w,h),interpolation=cv.INTER_AREA)
        sky=np.zeros((1720,w,3),np.uint8)
        for yy in range(sh+66):
            a=yy/(sh+66)
            sky[yy]=np.array([70,43,35])*(1-a)+np.array([143,111,94])*a
        rng=np.random.default_rng(243)
        for j in range(85):
            x,y=rng.integers([14,10],[950,sh-12])
            book.star(sky,x,y,2 if j%5 else 6,(176,204,232))
        # Do not add a second moon to the original twilight illustration.
        sky[sh+65:]=img[65:1720-sh]
        for y in range(65):
            a=b.smooth(0,65,y)
            sky[y+sh]=sky[y+sh]*(1-a)+img[y]*a
        return sky
    if ep==1 and sh:
        # Retain the complete original art. Fit it in a gilded inset if a crown is high.
        hh=1720-sh;ww=round(hh*img.shape[1]/img.shape[0]);left=(968-ww)//2
        inset=cv.resize(img,(ww,hh),interpolation=cv.INTER_AREA)
        board=b.reverse()[85:1805,56:1024].copy()
        board[sh:,left:left+ww]=inset
        cv.rectangle(board,(left-2,sh-2),(left+ww+1,1719),b.GOLD,3,cv.LINE_AA)
        return board
    if ep==3:
        h,w=img.shape[:2];cw=round(h*968/1720);m=(w-cw)//2
        if m>0:img=img[:,m:m+cw]
    return cv.resize(img,(968,1720),interpolation=cv.INTER_AREA)
if ep!=4:
    b.SHEETS=list(range(len(pages)));b.art=sheet
else:b.SHEETS=[v for _,v in pages]

def anchor(c):
    p=c['page'];spk=c['speaker_id'];sh=shift(p)
    if ep==1:
        x,y=heads1[p][spk=='pipi']
        return (540+(x-72.5)/145*(1720-sh)*.5625,56+sh+y*(1720-sh)/258)
    if ep==2:
        x,y=heads2[int(pages[p][1][1:])][int(spk!='owl_father')]
        return (56+x*968/145,56+sh+y*1547/258)
    x,y=c['head']
    return (56+x*968/1080,56+y*1720/1920)

def rows(c):
    if ep!=1:return c['lines']
    t=c['tokens']
    if len(t)<=7:return [t]
    if c['text'].startswith('那我在家等你'):return [t[:7],t[7:]]
    if c['text'].startswith('我一直在下面'):return [t[:5],t[5:]]
    splits=[j for j in range(2,len(t)-1) if t[j]['pinyin']]
    k=min(splits,key=lambda j: abs(len(t)-2*j)+(0 if t[j-1]['hanzi'] in '，。！？”' else 5))
    return [t[:k],t[k:]]
@lru_cache(None)
def printed(idx):
    c=cues[idx];p=c['page'];speaker=c['speaker_id']
    im=b.page(p).copy()
    if ep==4 and idx<22:
        x,y,pix,m=b.card(idx)
        b.blend(im[y:y+len(m),x:x+m.shape[1]],pix,m)
        return im
    hx,hy=anchor(c);ls=rows(c)
    py=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',46)
    widths=[[48 if not a['pinyin'] else max(98,math.ceil(py.getlength(a['pinyin']))+13) for a in line] for line in ls]
    w=min(874,max(270,90+max(map(sum,widths))))
    h=54+147*len(ls)
    cx=int(np.clip(hx,95+w/2,985-w/2))
    top=round(np.clip(hy-h-174,99,472))
    if ep==3 and p==5 and speaker=='young_crow':
        cx=684; top=420; w=min(612,w)
    if ep==1 and p in (6,20) and speaker=="pipi":
        top=114
        if p==6:
            w=min(511,w);cx=367;top=528
    if ep==1 and p in (9,11):top=116
    if ep==1 and p==10:top=119
    if ep==2:top=min(top,171)
    if ep==4:top=min(top,156 if p>=15 else 270)
    if ep==3 and p==11:top=451;cx=min(980-w//2,802);hx=840
    if ep==3 and p==5 and speaker=="pipi":top=566
    if ep==3 and p==1 and speaker=='lili':top=203
    x=cx-w//2
    bg,stroke={'pipi':('#f2f3fc','#57506d'),'mimi':('#ffede2','#97542e'),'owl_mother':('#fff1e6','#91513d'),'yuanyuan':('#effaf4','#536754'),'lili':('#fff0dc','#875c40'),'huihui':('#e8f4f0','#435653'),'young_crow':('#eff4f8','#49516a')}.get(speaker,('#fff2d6','#92462a'))
    layer=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(layer)
    d.rounded_rectangle((x,top,x+w,top+h),72,fill=bg,outline=stroke,width=3)
    tipx=hx;tipy=hy-28
    bx=float(np.clip(hx,cx-.27*w,cx+.27*w));by=top+h
    if ep==1 and p in (6,20) and speaker=='pipi':
        # Route the line of dots to the outside of the high character.
        side=1 if p==6 else -1
        if p==6:bx=559;tipx=hx-36
        else:bx=336;tipx=hx
    if ep==3 and p==5 and speaker=='young_crow':
        bx=x;by=top+110;tipx=hx+12;tipy=hy+45
    gap=math.dist((bx,by),(tipx,tipy))
    if gap<84:print('Short connector',p,c['text'],gap)
    for k,rr in enumerate([17,12,7]):
        v=[.20,.54,.90][k]
        xx=round(bx*(1-v)+tipx*v);yy=round(by*(1-v)+tipy*v)
        d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=bg,outline=stroke,width=2)
    for j,l in enumerate(ls):
        a=np.array(widths[j],float);a*=min(1,(w-82)/a.sum())
        left=cx-a.sum()/2
        y=round(top+h/2+147*(j-(len(ls)-1)/2))
        for obj,ww in zip(l,a):
            xx=round(left+ww/2)
            for word,ft,base,clr in [(obj['pinyin'],py,y-17,stroke),(obj['hanzi'],font(76),y+64,'#39291f')]:
                while ft.getlength(word)>ww-4 and word not in '，。！？、…—':ft=ft.font_variant(size=ft.size-1)
                bb=d.textbbox((xx,base),word,font=ft,anchor='ms')
                assert x+5<=bb[0] and bb[2]<=x+w-5 and top+5<=bb[1] and bb[3]<=top+h-5,(word,bb,c['text'])
                d.text((xx,base),word,font=ft,anchor='ms',fill=clr,stroke_width=int(ft.size>50))
            left+=ww
    left,y,right,bot=layer.getbbox()
    plate=layer.crop((left-20,y-21,right+21,bot+26))
    shadow=Image.new('RGBA',plate.size,(48,32,13,0));shadow.putalpha(plate.getchannel('A').filter(ImageFilter.GaussianBlur(8)).point(lambda v:v*.26))
    shadow.alpha_composite(plate)
    v=np.asarray(shadow)
    b.blend(im[y-21:bot+26,left-20:right+21],v[:,:,:3][:,:,::-1],v[:,:,3])
    return im
def proof():
    ts=[]
    for c in speech:
        i=cues.index(c)
        im=cv.resize(printed(i),(155,276),interpolation=cv.INTER_AREA)
        cv.putText(im,str(i),(4,269),0,.55,(0,0,0),1,cv.LINE_AA)
        ts.append(im)
    while len(ts)%7:ts.append(np.zeros_like(im))
    cv.imwrite(f'tmp/proof{ep}.jpg',np.vstack([np.hstack(ts[i:i+7]) for i in range(0,len(ts),7)]))
if 'proof' in sys.argv:proof()

from math import pi
def audio():
    hz=48000
    pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(voice),'-ar','48000','-ac','1','-f','f32le','-']),np.float32)
    track=np.zeros(nframes*1920,dtype='f')
    track[lead*1920:]=np.pad(pcm,(0,4096))[:duration*1920]
    fx=np.zeros_like(track)
    rng=np.random.default_rng(7)
    def sound(start,v,db):
        k=round(start*hz)
        fx[k:k+len(v)]+=v*(10**(db/20)/max(1e-7,np.sqrt((v*v).mean())))
    def noise(at,dur,db,lo,hi):
        t=np.arange(round(hz*dur))/hz
        n=sosfilt(butter(2,[lo,hi],fs=hz,btype='bandpass',output='sos'),rng.normal(size=len(t)))
        flutter=np.interp(t,np.linspace(0,dur,round(dur*47)+2),rng.uniform(.48,1.2,round(dur*47)+2))
        sound(at,n*np.sin(t*pi/dur)**1.65*flutter,db)
    def tap(at,f,db):
        t=np.arange(7200)/hz
        sound(at,(np.sin(t*2*pi*f)+.39*np.sin(t*2*pi*f*1.47))*np.exp(-53*t)*(1-np.exp(-1200*t)),db)
    # Three original, muted music-box notes lead into the first question.
    for at,f,db in [(.06,392,-36),(.64,493.883,-37),(1.47,587.33,-38)]:
        t=np.arange(82944)/hz
        env=(1-np.exp(-80*t))*np.exp(-3.5*t)
        tone=np.sin(2*pi*f*t)+.31*np.sin(2*pi*f*2.002*t)*np.exp(-1.8*t)+.14*np.sin(2*pi*f*3.94*t)*np.exp(-5*t)
        sound(at,env*tone,db)
    noise(.02,.62,-50,490,3620)
    for k in range(5):
        noise(.54+.134*k,.37,-44-k*.75,250,2690)
        noise(.59+.145*k,.32,-45,120,720)
    noise(1.38,1.13,-48,500,3100)
    for k in range(3):tap(1.5+.12*k,157+11*k,-43)
    t=np.arange(9800)/hz
    if ep==4:sound(4.20,np.sin(2*pi*(560*t+1760*t*t))*np.exp(-32*t)*(1-np.exp(-1100*t)),-46)
    for start,end in turns:
        a=(start+lead)/25;d=(end-start)/25
        noise(a,.39*d,-45,580,3790)
        noise(a+.16*d,.73*d,-42+rng.random(),222,1550)
        noise(a+.27*d,.54*d,-47,1100,3920)
        noise(a+.68*d,.31*d,-45,120,930)
        tap(a+.85*d,120+22*rng.random(),-44)
    # Keep the source voice uncompressed and at unity gain.
    track+=fx
    if ep==3:
        for j in range(3):tap(.13+j*.22,147+j*25,-38)
    if ep==1:
        for j in range(3):tap(1.52+j*.21,205+36*j,-41)
    if ep==2:
        noise(.04,2.6,-47,122,600)
    track/=max(1,np.max(abs(track))/.978)
    track[-9600:]*=np.linspace(1,0,9600)
    with wave.open(f'tmp/{name}.wav','wb') as w:
        w.setparams((1,2,hz,len(track),'NONE',''))
        w.writeframes(np.rint(track*32767).astype('<i2').tobytes())
if ep!=4:
    import hooks
    themed=hooks.setup(ep,title,source)
def opening(f,clean):
    if ep==4:
        if clean and f>=22:
            save=b.cuts
            b.cuts=[]
            try:return b.compose(f)
            finally:b.cuts=save
        return b.compose(f)
    return themed(f)

def still(p,c):
    return printed(cues.index(c)) if c else b.page(p)
def seq():
    # Yield full and caption-free pages together and share common geometry.
    f=-lead
    while f<duration:
        if f<20 or ep==4 and f<93:
            a=opening(f,False)
            yield a,opening(f,True) if f>=22 else a,1
            f+=1; continue
        p=bisect.bisect_right([end for _,end in turns],f)
        c=cue_at(f,p)
        if f>=duration-60:
            a=cv.convertScaleAbs(b.page(p),alpha=1-.94*b.smooth(duration-60,duration-1,f))
            yield a,a,1;f+=1;continue
        if p<len(turns) and f>turns[p][0]:
            start,end=turns[p];k=round((f-start)*26/(end-start));k=min(25,max(1,k))
            nxt=cue_at(f,p+1)
            a=curl(still(p,c),still(p+1,nxt),k)
            clean=curl(b.page(p),b.page(p+1),k) if c or nxt else a
            yield a,clean,1;f+=1;continue
        until=min(duration-60,turns[p][0]+1 if p<len(turns) else duration)
        g=f+1
        while g<until and cue_at(g,p) is c:g+=1
        yield still(p,c),b.page(p),g-f
        f=g
def encode():
    audio()
    def writer(fn,w,h,quality,rate):
        return sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','yuv420p','-s',f'{w}x{h}','-r','25','-i','-','-i',f'tmp/{name}.wav','-c:v','libx264','-threads','2','-preset','superfast','-crf',str(quality),'-maxrate',str(rate)+'k','-bufsize',str(rate*2)+'k','-g','250','-pix_fmt','yuv420p','-colorspace','smpte170m','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','144k','-movflags','+faststart',str(folder/fn)],stdin=sp.PIPE)
    procs=[writer('video.mp4',1080,1920,18,2510),writer('clean.mp4',1080,1920,18,2510),writer('phone.mp4',540,960,21,1000)]
    f=0;now=time.time()
    for a,cl,count in seq():
        frame=cv.cvtColor(a,cv.COLOR_BGR2YUV_I420)
        free=frame if cl is a else cv.cvtColor(cl,cv.COLOR_BGR2YUV_I420)
        phone=cv.cvtColor(cv.resize(a,(540,960),interpolation=cv.INTER_AREA),cv.COLOR_BGR2YUV_I420)
        for _ in range(count):
            for pr,out in zip(procs,(frame,free,phone)):pr.stdin.write(out)
        if f//500!=(f+count)//500:print(name,f+count,round(time.time()-now),flush=True)
        f+=count
    for pr in procs:pr.stdin.close()
    assert [pr.wait() for pr in procs]==[0,0,0]
    assert f==nframes
    print(name,'done',f,round(time.time()-now),flush=True)
if 'render' in sys.argv:encode()

if 'open' in sys.argv:
    shots=[cv.resize(opening(f,False),(198,352),interpolation=cv.INTER_AREA) for f in [-41,-26,-8,0,10,19]]
    cv.imwrite(f'tmp/start{ep}.jpg',np.hstack(shots))
