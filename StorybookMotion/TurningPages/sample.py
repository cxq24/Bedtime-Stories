"""Forest Residents · a page-turning proof. Frame units are original FR004 audio ticks."""
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent/'Woodpecker'/'src'))
from paint import *
import book
from motion import place,leaf
from PIL import ImageFilter
import wave
from scipy.signal import butter,sosfilt
FPS=25
LEAD=51
STOP=989
N=STOP+LEAD
SHEETS=['01','02','03','04f','04','04g']
# Start inclusive, end exclusive. No per-card cuts.
TURNS=[(181,210),(370,398),(723,751),(775,799),(915,942)]
S=BASE/'preview'
S.mkdir(exist_ok=True)
INK=(43,58,108);GOLD=(99,164,211);PAPER=(211,236,249)
def sprig(im,x,y,size,theta,color,berry):
    def pt0(a,b):
        return (x+size*(a*cos(theta)-b*sin(theta)),y+size*(a*sin(theta)+b*cos(theta)))
    line(im,[pt0(0,0),pt0(10,-27),pt0(13,-66),pt0(7,-98)],color,max(1,round(size*2)))
    for i in range(5):
        u=1 if i%2 else -1;v=14+15*i
        j=12-(v-55)**2*.004
        path=np.vstack((bez((j,-v),(j+u*5,-v-16),(j+u*19,-v-19),(j+u*25,-v-31)),bez((j+u*25,-v-31),(j+u*26,-v-11),(j+u*9,-v-2),(j,-v))))
        fill(im,[pt0(a,b) for a,b in path],color)
        line(im,[pt0(j,-v),pt0(j+u*17,-v-19)],berry,max(1,round(size)))
    for i,j in [(5,-98),(-4,-106),(10,-111)]:
        disk(im,*pt0(i,j),4*size,berry)
@lru_cache(None)
def stock():
    rng=np.random.default_rng(115)
    paper=rng.normal(0,3,(H,W)).astype('f')
    paper+=cv.resize(rng.normal(0,2,(220,129)).astype('f'),(W,H),interpolation=cv.INTER_CUBIC)
    im=np.clip(paper[:,:,None]+np.array(PAPER,'f'),0,255).astype('uint8')
    return im
@lru_cache(None)
def reverse():
    # Endpaper printed in material coordinates. No mirrored type on the back.
    p=stock().copy()
    for j in range(13):
        for i in range(8):
            x=30+159*i-78*(j%2);y=85+j*159
            sprig(p,x,y,.89,.53 if j%2 else -.53,(166,204,222),(127,169,212))
            book.star(p,x+69,y+17,8,(140,185,226))
    for i,a in [(32,4),(46,2)]:
        cv.rectangle(p,(i,i),(W-i,H-i),GOLD,a,cv.LINE_AA)
    for x,y in [(77,77),(W-77,77),(77,H-77),(W-77,H-77)]:
        book.star(p,x,y,25,INK)
    return p
@lru_cache(None)
def page(i):
    p=stock().copy()
    # A thin bound edge, printed illustration and a numbered botanical footer.
    p[:,:17]=INK
    p[:,10:12]=GOLD
    for x in (W-4,W-10,W-17):p[1:-1,x:x+1]=(149,185,213)
    for a,b in [(38,4),(46,1)]:cv.rectangle(p,(a,a),(W-a,H-a),GOLD,b,cv.LINE_AA)
    ill=cv.resize(art(SHEETS[i]),(968,1720),interpolation=cv.INTER_LANCZOS4)
    p[56:1776,56:1024]=ill
    cv.rectangle(p,(55,55),(1024,1776),(121,166,190),2,cv.LINE_AA)
    for x,t in [(403,1.20),(677,-1.20)]:sprig(p,x,1824,.72,t,(72,117,119),(47,78,162))
    for x in (398,682):book.star(p,x,1825,9,INK)
    for x0,x1 in [(56,378),(702,1024)]:line(p,[(x0,1825),(x1,1825)],GOLD,2)
    pil=Image.fromarray(p[:,:,::-1]);d=ImageDraw.Draw(pil)
    d.text((540,1822),str(i+1),font=font(55,True),fill='#834329',anchor='mm')
    p=np.array(pil)[:,:,::-1].copy()
    x=np.arange(W,dtype='f')
    shade=1-.27*np.exp(-((x-16)/18)**2)-.042*np.exp(-x/90)+.027*np.exp(-((x-66)/34)**2)
    p=cv.multiply(p,cv.merge([np.tile(shade,(H,1))]*3),dtype=cv.CV_8U)
    return p
@lru_cache(None)
def grid():
    return np.meshgrid(np.arange(W,dtype='f'),np.arange(H,dtype='f'))
def shade(a,g):
    return cv.multiply(a,cv.merge([g.astype('f')]*3),dtype=cv.CV_8U)
def turn(a,b,t):
    # Developable sheet: flat page, arc of radius r, lifted, returned back.
    # Inverse orthographic projection in the local normal/tangent basis.
    if t<=0:return a
    if t>=1:return b
    X,Y=grid()
    u=t*.44+.56*smooth(0,1,t)
    ang=.33*(1-u)**1.7+.048+.012*sin(pi*u)
    nx,ny=cos(ang),sin(ang)
    r=26+96*sin(pi*u)**.92
    crease=(nx*W+ny*H)*(1-u)-u*142
    d=X*nx+Y*ny-crease
    q=np.clip(d/r,0,1)
    rad=np.arcsin(q)
    half=np.sqrt(np.maximum(0,1-q*q))
    # Trace both sides of the cylinder. Material position runs continuously across the bend.
    out=b.copy()
    df=r*rad-np.maximum(0,d)
    xf=X+nx*df;yf=Y+ny*df
    front=(d<r)&(xf<W)&(yf<H)
    top=cv.remap(a,xf,yf,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    top=shade(top,1-.37*(1-half)+.062*np.sin(2*rad))
    db=r*(pi-rad)-np.minimum(0,d)-d
    xb=X+nx*db;yb=Y+ny*db
    back=(d<r)&(xb<W)&(yb<H)
    flap=cv.remap(reverse(),xb,yb,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    g=.938+.085*np.cos(np.minimum(4,db/(r*1.27)))-.32*(1-half)+.075*np.sin(rad*2)
    flap=shade(flap,g)
    edge=(np.minimum(W-xb,H-yb)<3)&back
    flap[edge]=(135,187,223)
    # Two shadows: one falling on the next page, one from the lifted back onto the current face.
    def shadow(mask,delta,blur):
        sm=cv.resize(mask.astype('uint8')*255,(W//5,H//5),interpolation=cv.INTER_AREA)
        sm=cv.warpAffine(sm,np.float32([[1,0,delta/5],[0,1,delta/9]]),(W//5,H//5),borderMode=cv.BORDER_REPLICATE)
        return cv.resize(cv.GaussianBlur(sm,(0,0),blur/5),(W,H)).astype('f')/255
    fade=min(1,4*sin(pi*u))
    out=shade(out,1-fade*(.34*shadow(front,24,32)+.17*shadow(front,5,6)))
    top=shade(top,1-fade*(.29*shadow(back,-15,29)+.12*shadow(back,-3,6)))
    for layer,mask in [(top,front),(flap,back)]:
        m=cv.GaussianBlur(mask.astype('uint8')*255,(3,3),.74)
        cv.copyTo(layer,cv.compare(m,255,cv.CMP_EQ),out)
        y,x=np.where((m>0)&(m<255))
        v=m[y,x,None].astype('f')/255
        out[y,x]=(layer[y,x]*v+out[y,x]*(1-v)).astype('uint8')
    return out
@lru_cache(None)
def card(i):
    c=cuts[i]; spk=c['speaker_id']; narr=spk=='narrator';rows=c['lines']
    split={2:2,4:2,9:2,16:2,20:1}.get(i)
    if split:rows=[rows[0][:split],rows[0][split:]]
    bg,stroke={'mimi':('#ffede2','#97542e'),'young_woodpecker':('#fff2d6','#92462a'),'pipi':('#f2f3fc','#57506d'),'narrator':('#fffaeb','#7b4e31')}[spk]
    py=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',46)
    han=font(76)
    widths=[[54 if not a['pinyin'] else max(99,ceil(py.getlength(a['pinyin']))+13) for a in l] for l in rows]
    w=min(866,94+max(map(sum,widths)))
    h=54+147*len(rows)
    top=127
    if narr:
        top=94;w=h=min(max(w,h,408),513 if 2<=i<=5 else 567)
        cx=540

    else:
        hx,hy=c['head']; hx=56+hx*968/W;hy=56+hy*1720/H
        cx=int(np.clip(hx,99+w/2,981-w/2))
        if hy>820:top=int(min(362,hy-h-207))
        if i==7:top=165
    x=cx-w//2
    layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer)
    rect=(x,top,x+w,top+h)
    d.rounded_rectangle(rect,24 if narr else 72,fill=bg,outline=stroke,width=3)
    if narr:
        d.rounded_rectangle((x+11,top+11,x+w-11,top+h-11),14,outline='#d4b089',width=2)
    else:
        dx=np.clip(hx-cx,-w*.28,w*.28)
        gap=hy-top-h-28
        for k,rr in enumerate([17,12,7]):
            v=[.21,.57,.91][k]
            xx=round(cx+dx*(1-v)+(hx-cx)*v);yy=round(top+h+gap*v)
            d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=bg,outline=stroke,width=2)
    for j,l in enumerate(rows):
        a=np.array(widths[j],float);a*=min(1,(w-76)/a.sum())
        left=cx-a.sum()/2
        y=round(top+h/2+147*(j-(len(rows)-1)/2))
        for obj,ww in zip(l,a):
            xx=round(left+ww/2)
            for word,ft,base,col in [(obj['pinyin'],py,y-17,stroke),(obj['hanzi'],han,y+64,'#39291f')]:
                while ft.getlength(word)>ww-4 and word not in '，。！？、':ft=ft.font_variant(size=ft.size-1)
                bb=d.textbbox((xx,base),word,font=ft,anchor='ms')
                assert x+8<=bb[0] and bb[2]<=x+w-8 and top+8<=bb[1] and bb[3]<=top+h-8,(word,bb,rect)
                d.text((xx,base),word,font=ft,anchor='ms',fill=col,stroke_width=int(ft==han))
            left+=ww
    shadow=Image.new('RGBA',(W,H),(47,24,9,0))
    shadow.putalpha(layer.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v:v*.27))
    result=Image.new('RGBA',(W,H));result.alpha_composite(shadow,(0,8));result.alpha_composite(layer)
    x,y,r,b=result.getbbox()
    pix=np.asarray(result)[y:b,x:r]
    return x,y,pix[:,:,:3][:,:,::-1].copy(),pix[:,:,3].copy()
oldcover=book.cover
@lru_cache(None)
def foil():
    p=oldcover().copy()
    sprig(p,180,510,.91,.58,book.gold,INK)
    sprig(p,777,510,.91,-.66,book.gold,INK)
    return p
def intro(t):
    # Same hardback and pop-up forest, different flyleaf and first page.
    orig=book.art
    book.cover=foil
    book.paper=reverse
    book.art=lambda name:cv.resize(page(0),(941,1672),interpolation=cv.INTER_AREA) if name=='01' else orig(name)
    try:im=book.openbook(np.interp(t,[0,.62,1.46,2.27,2.84],[0,.66,2.62,3.63,4.4]))
    finally:book.art=orig
    return im
def compose(f):
    t=(f+LEAD)/25
    if f<20:im=intro(t)
    else:
        i=sum(f>=hi for lo,hi in TURNS)
        if i<len(TURNS) and f>TURNS[i][0]:
            a,b=TURNS[i];im=turn(page(i),page(i+1),(f-a)/(b-a))
        else: im=page(i).copy()
    if t<1.55:
        z=t/1.55
        place(im,leaf(),839-666*z+54*sin(2*pi*z),42+635*z,.85-.40*z,10-171*z,.85+.15*cos(10*z),1-smooth(1.07,1.45,t),1.25)
    # A real red maple from the story falls into the pool as the picture opens.
    if 1.54<t<5.75:
        x=key(t,1.54,164,2.36,298,3.06,89,3.81,278,4.35,254,5.75,296)
        y=key(t,1.54,883,2.19,514,2.92,677,3.6,1260,4.22,1416,5.75,1421)
        if t>4.19:
            for a in (0,.24,.55):
                z=t-4.19-a
                if 0<z<1:
                    ov=im.copy()
                    arc(ov,262,1437,24+154*z,6+39*z,(199,243,255),3,0,8,166)
                    arc(ov,262,1438,24+154*z,6+39*z,(99,168,181),2,0,192,331)
                    cv.addWeighted(im,1-.61*sin(pi*z),ov,.61*sin(pi*z),0,im)
        place(im,leaf(),x,y,key(t,1.54,0,2.25,.79,3.21,.68,4.22,.52),49-207*smooth(1.54,4.22,t),.84+.16*cos(7*t),1-smooth(4.89,5.75,t),.85)
    for idx,c in enumerate(cuts[:22]):
        if c['start']<=f<c['end']:
            x,y,im2,m=card(idx)
            reg=im[y:y+m.shape[0],x:x+m.shape[1]]
            blend(reg,im2,m)
            break
    return im
def test():
    for i in range(22):card(i)
    for name,frames in [('intro',[-51,-38,-27,-16,-8,0,9,19,27,53]),('cues', [38,100,133,200,222,290,342,416,513,700,737,775,804,850,966])]:
        thumbs=[cv.resize(compose(f),(216,384),interpolation=cv.INTER_AREA) for f in frames]
        cv.imwrite(str(S/(name+'.jpg')),np.vstack([np.hstack(thumbs[j:j+5]) for j in range(0,len(thumbs),5)]))

def audio():
    hz=48000
    pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(A/'dialogue-aac.m4a'),'-ar','48000','-ac','1','-f','f32le','-']),np.float32)
    track=np.zeros(N*1920,dtype='f')
    track[LEAD*1920:]=pcm[:STOP*1920]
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
    sound(4.20,np.sin(2*pi*(560*t+1760*t*t))*np.exp(-32*t)*(1-np.exp(-1100*t)),-46)
    for start,end in TURNS:
        a=(start+LEAD)/25;d=(end-start)/25
        noise(a,.39*d,-45,580,3790)
        noise(a+.16*d,.73*d,-42+rng.random(),222,1550)
        noise(a+.27*d,.54*d,-47,1100,3920)
        noise(a+.68*d,.31*d,-45,120,930)
        tap(a+.85*d,120+22*rng.random(),-44)
    # Keep the source voice uncompressed and at unity gain.
    track+=fx
    assert np.max(abs(track))<.999
    with wave.open(str(S/'mix.wav'),'wb') as w:
        w.setparams((1,2,hz,len(track),'NONE',''))
        w.writeframes(np.rint(track*32767).astype('<i2').tobytes())
def render():
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','25','-i','-','-i',str(S/'mix.wav'),'-filter_threads','1','-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-g','75','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','160k','-movflags','+faststart',str(BASE/'FR004-turn.mp4')]
    pr=sp.Popen(cmd,stdin=sp.PIPE)
    for f in range(-LEAD,STOP):
        if f%100==0:print(f,flush=True)
        pr.stdin.write(compose(f))
    pr.stdin.close()
    if pr.wait():raise RuntimeError('Video encoding failed')
if __name__=='__main__':
    audio()
    test()
    render()
