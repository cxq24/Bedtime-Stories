"""Layered watercolor motion. Scene coordinates use a 360 by 640 phone guide."""
import json, math, subprocess, sys
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image, ImageOps
cv.setNumThreads(1)
FPS=25
W,H=1080,1920
sin,cos=math.sin,math.cos

def ease(x):
    x=min(1,max(0,x))
    return x*x*(3-2*x)

def camera(row,end,t):
    start,n,z0,z1,offset,*_=row
    progress=ease((t-start)/(end-start))
    z=z0+(z1-z0)*progress
    return z, (1-z)*180, offset+(1-z)*(320-offset)

def background(path,night):
    im=np.array(ImageOps.fit(Image.open(path).convert('RGB'),(W,H),method=Image.Resampling.LANCZOS))
    # Soft extension of sky for lettering. Never reflect the characters.
    rng=np.random.default_rng(123)
    space=660
    y,x=np.mgrid[:space,:W]
    f=(y/space)**1.6
    base=np.array([35,48,91])+(np.array([147,153,199])-[35,48,91])*f[:,:,None]
    noise=cv.resize(rng.normal(size=(18,26)),(W,space),interpolation=cv.INTER_CUBIC)*4+rng.normal(size=(space,W))*2
    top=base+noise[:,:,None]
    top+=np.clip((y/space-.4)*1.46,0,1)[:,:,None]*(np.mean(im[:50],axis=(0,1))-base)
    im=np.vstack((np.uint8(np.clip(top,0,255)),im))
    a=np.clip((np.arange(245)-1)/150,0,1)[:,None,None]
    a=a*a*(3-2*a)
    # Melt the border into the sky, preserving ear tufts.
    a=np.maximum(a,np.clip((np.arange(245)-20)/85,0,1)[:,None,None])
    im[space:space+245]=im[space:space+245]*a+(top[-1:].mean(axis=1)+noise[-1:-246:-1,:,None])*(1-a)
    if night:
        sky=(np.arange(im.shape[0])[:,None]<space+460)&(im[:,:,0].astype(float)>im[:,:,1]*1.025)&(im[:,:,2]>129)&(im[:,:,2].astype(float)>.94*im[:,:,1])
        m=cv.GaussianBlur(sky.astype('float32'),(0,0),8)[:,:,None]*night
        im=np.uint8(np.clip(im*[1-.16*night,1-.10*night,1+.015*night]+np.array([0,4,17])*night+im*m*[-.32,-.20,.015],0,255))
    return im

def eye(frame,px,py,w,h,deg,k):
    # Paint the lid and lash over the original eye without distorting the face.
    if k<.06:return
    cx,cy=int(px),int(py)
    x,y=round(w*1.15),round(h*1.18)
    r=max(x,y)+9
    part=frame[cy-r:cy+r+1,cx-r:cx+r+1]
    if part.shape[:2]!=(2*r+1,2*r+1):return
    layer=part.copy()
    angle=math.radians(deg)
    u=np.linspace(-1,1,31)
    def points(v):
        return np.rint(np.stack([r+x*u*cos(angle)-v*sin(angle),r+x*u*sin(angle)+v*cos(angle)],axis=1)).astype('int32')
    arc=np.sqrt(1-u*u)*y
    edge=points(-arc+(1.85*k)*arc)
    cv.fillPoly(layer,[np.vstack([points(-arc),edge[::-1]])],(199,145,91),cv.LINE_AA)
    cv.polylines(layer,[edge],False,(72,43,23),max(2,x//7),cv.LINE_AA)
    cv.addWeighted(layer,.97,part,.03,0,part)

def glow(dst,x,y,r,p,color=(255,216,123)):
    x,y=int(x),int(y)
    if p<=0 or not (0<=x<W and 0<=y<H):return
    a,b=max(x-r,0),max(y-r,0)
    tile=dst[b:y+r+1,a:x+r+1]
    yy,xx=np.ogrid[b-y:b-y+tile.shape[0],a-x:a-x+tile.shape[1]]
    d=(xx*xx+yy*yy)/(r*r)
    weight=np.minimum(1,np.exp(-5*d)*.43+np.exp(-130*d)*1.5)*p
    tile[:]=tile+(np.array(color)-tile)*weight[:,:,None]

def ambient(frame,t):
    for i in range(23):
        x=30+(i*319)%1025+8*sin(t*.17+i)
        y=34+(i*73)%390
        b=.38+.23*sin(i+1.47*t)
        glow(frame,x,y,12+i%4*3,b,(255,245,202))
    for i in range(12):
        x=(i*371+36+54*sin(.35*t+i)+6*t)%1180-50
        y=1610+(i*121)%316+72*cos(.38*t+3*i)
        glow(frame,x,y,26+i%4*7,.51+.46*sin(t*1.24+3*i))
    # Wind-blown foreground leaves, off the faces and outside the text.
    for i in range(3):
        phase=((t+7.8*i)%23)/8
        if phase>=1:continue
        x=(68 if i!=1 else W-65)+39*sin(phase*10+i)
        y=636+1360*phase+23*sin(phase*12)
        angle=phase*4+sin(phase*13)
        u=np.linspace(-1,1,21)
        v=(1-u*u)*(8+4*sin(phase*14))
        def contour(v):
            return np.array([x+23*u*cos(angle)-v*sin(angle),y+23*u*sin(angle)+v*cos(angle)]).T.astype('int32')
        cv.fillPoly(frame,[np.vstack([contour(v),contour(-v)[::-1]])],(223,155,60),cv.LINE_AA)
        cv.polylines(frame,[contour(0)],False,(171,105,40),2,cv.LINE_AA)

def draw(bg,row,end,t):
    start,n,_,_,offset,eyes,*_=row
    z,dx,dy=camera(row,end,t)
    mat=np.array([[z,0,3*dx],[0,z,3*dy-660*z]])
    out=cv.warpAffine(bg,mat,(W,H),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
    for j,(x,y,w,h,deg) in enumerate(eyes):
        phase=(t-start-2.4-.55*sin(start)-j//2*2.3)%6.27
        close=ease(phase/.115)*(1-ease((phase-.138)/.155))
        if close>0 and n!=6:eye(out,3*(z*x+dx),3*(z*y+dy),3*w*z,3*h*z,deg,close)
    if n in (4,8):
        x,y=(286,44) if n==4 else (296,61)
        glow(out,3*(z*x+dx),3*(z*y+dy),114,.39+.14*sin(t*1.3))
    return out

def render(project,output,samples=False):
    rows=json.loads((project/'staging.json').read_text())
    duration=json.loads((project/'../v001/audio/timeline.json').read_text())['duration_s']
    ends=[r[0] for r in rows[1:]]+[duration]
    if not samples:
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','25','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(output)],stdin=subprocess.PIPE)
    old=None
    for idx,(row,end) in enumerate(zip(rows,ends)):
        print(idx,row[0],row[-1],flush=True)
        bg=background(project/f'../v001/images/S{row[1]:02}.png',0 if idx<5 else .36 if idx==5 else .8 if row[1] not in (4,5,8,10) else .27)
        if samples:
            output.mkdir(exist_ok=True,parents=True)
            for dt in (0,2.53):
                img=draw(bg,row,end,row[0]+dt)
                ambient(img,row[0]+dt)
                Image.fromarray(img).resize((360,640)).save(output/f'{idx}-{int(dt)}.jpg',quality=94)
            continue
        for i in range(round(row[0]*FPS),round(end*FPS)):
            t=i/FPS
            img=draw(bg,row,end,t)
            if old is not None and t<row[0]+.2:
                a=ease((t-row[0]+.04)/.2)
                cv.addWeighted(img,a,old,1-a,0,img)
            if i==round(end*FPS)-1:old=img.copy()
            ambient(img,t)
            if t>duration-1.35:cv.convertScaleAbs(img,dst=img,alpha=1-.94*ease((t-duration+1.35)/1.35))
            enc.stdin.write(memoryview(img))
    if not samples:
        enc.stdin.close()
        if enc.wait():raise RuntimeError('encode failed')

if __name__=='__main__':
    render(Path(sys.argv[1]),Path(sys.argv[2]),'--samples' in sys.argv)
