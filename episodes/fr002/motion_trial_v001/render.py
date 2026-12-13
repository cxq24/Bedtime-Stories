"""FR002 24.00–35.36s. Run with local/picturebook dependencies from the repository."""
from pathlib import Path
import sys, json, math, subprocess
import numpy as np
import cv2 as cv
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'local/picturebook'))
from bubbles import layout
cv.setNumThreads(1)
old=ROOT/'episodes/fr002/v001'
ref=old.parent/'v002'
out=ROOT/'Outputs/2026-12-14/fr002-motion-trial-v001'
W,H=1080,1920
def source(n):
    return cv.imread(str(old/f'images/S{n:02}.png'))
art=source(2)
def pose(x=0,y=0,z=1,angle=0,p=(0,0),sy=None):
    a=math.radians(angle)
    c,s=math.cos(a),math.sin(a)
    h=z if sy is None else sy
    u,v=p
    return np.array([[z*c,-h*s,x-z*c*u+h*s*v],[z*s,h*c,y-z*s*u-h*c*v],[0,0,1.]])
def pivot(p,a=0,x=0,y=0,w=1,h=1):
    return pose(p[0]+x,p[1]+y,w,a,p,h)
def key(t,*points):
    for (a,x),(b,y) in zip(points,points[1:]):
        if t<=b:
            f=max(0,(t-a)/(b-a))
            return x+(y-x)*f*f*(3-2*f)
    return points[-1][1]
def pts(s):
    return np.fromstring(s,sep=' ',dtype=np.int32).reshape(-1,2)
def layer(pic,alpha):
    x,y,w,h=cv.boundingRect(alpha)
    box=np.s_[y:y+h,x:x+w]
    data=cv.merge((*cv.split(pic[box]),alpha[box]))
    return data,pose(x,y)
def cut(s,pic=art,blur=.85):
    a=np.zeros(pic.shape[:2],np.uint8)
    cv.fillPoly(a,[pts(s)],255,lineType=cv.LINE_AA)
    return layer(pic,cv.GaussianBlur(a,(0,0),blur))
def paint(dst,obj,m=np.eye(3),opacity=1):
    tex,local=obj
    m=m@local
    h,w=tex.shape[:2]
    xy=m[:2]@np.array([[0,w,w,0],[0,0,h,h],[1]*4])
    x,y=np.maximum(0,np.floor(xy.min(axis=1)).astype(int)-2)
    r,b=np.minimum(dst.shape[1::-1],np.ceil(xy.max(axis=1)).astype(int)+2)
    if r<=x or b<=y:return
    m[:2,2]-=(x,y)
    tile=cv.warpAffine(tex,m[:2],(r-x,b-y),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)
    a=tile[:,:,3].astype('float32')*(opacity/255)
    view=dst[y:b,x:r]
    view[:]=cv.blendLinear(view,np.ascontiguousarray(tile[:,:,:3]),1-a,a)
# Painted foreground, separate front lip for the reverse angle
base=cut('0 212 38 206 53 191 86 170 114 160 145 145 172 134 207 122 226 120 240 114 256 116 238 132 227 141 211 152 194 167 167 181 120 237 90 298 75 383 77 470 91 551 115 637 127 677 220 701 315 726 430 739 548 714 609 680 664 691 730 682 783 688 809 707 834 752 866 692 906 635 943 563 992 412 992 1584 0 1584')
rim=cut('0 614 52 629 95 701 163 783 193 815 262 841 326 871 390 878 451 880 506 881 590 868 651 844 706 816 759 773 820 744 871 689 923 603 992 466 992 1584 0 1584')
# Restore the bark behind the moving toes.
bark=art.copy()
for xx in range(804,900):
    yy=round(406-4*math.sin((xx-804)*.026))
    u=(xx-804)%38
    sample=art[411:435,894+min(u,38-u)]
    f=min(1,(xx-804)/7,(899-xx)/6)
    bark[yy:yy+24,xx]=bark[yy:yy+24,xx]*(1-f)+sample*f
branch=cut("""992 346 960 365 935 389 916 402 898 407 859 404 826 405 804 409 789 415
771 405 769 392 762 384 756 396 751 382 739 371 728 374 732 383 713 379 708 382 712 387 698 388 697 392 706 398 720 398 714 403 731 403 726 410 738 408 747 407 745 413 756 412 768 408 783 416 766 425 746 423
733 411 723 409 720 417 702 411 693 415 701 421 687 424 678 431 686 430 673 441 670 449 679 448 695 442 692 451 696 454 713 442 709 449 713 451 725 444 738 429 764 428
748 441 736 441 717 449 721 453 710 462 714 465 709 477 712 482 721 481 731 470 733 480 740 475 748 459 750 468 755 464 756 443 785 428
844 428 832 446 816 450 818 457 807 459 795 472 803 474 811 471 796 481 788 496 790 502 803 494 798 510 803 517 806 512 808 528 816 528 827 513 833 519 837 512 834 498 846 503 844 487 837 478 850 476 841 461 851 443 850 432 856 444 848 457 856 455 856 468 862 474 865 469 879 479 884 470 879 462 890 467 884 455 890 453 870 434 861 430
898 434 924 448 947 474 977 514 991 526 991 458 958 434 940 418 953 398 969 390 991 383""",bark)
# Dad's shoulder, flight feathers, head and chest. Feet stay registered to the nest.
fan=cut("""394 701 428 664 463 618 485 574 498 540 506 501 508 470 533 456 552 445 569 441 596 444 617 454 603 451 637 466 653 479 648 480 678 496 689 509 682 509 710 535 729 558 736 580 725 574 745 613 755 646 755 665 750 668 733 655 713 628 712 637 703 635 690 622 694 650 691 665 683 666 667 657 653 637 652 652 646 662 637 661 625 652 614 630 616 650 607 679 597 688 586 684 578 663 575 680 559 701 543 708 537 706 535 692 521 711 504 725 495 724 494 711 478 725 463 730 459 725 460 719 441 729 428 728 431 719 413 726 404 724 410 715 396 719 392 713""")
torso_art=art.copy()
patch=cv.resize(art[463:500,390:506],(116,99))
blend=np.clip(np.arange(99)[::-1]/15,0,1)
alpha=(blend[:,None]*np.clip(np.arange(116)/13,0,1))[...,None]
torso_art[373:472,390:506]=patch*alpha+art[373:472,390:506]*(1-alpha)
chest=cut("""230 425 289 373 473 386 505 454 508 505 503 541 482 594 447 641 411 680 379 709 356 743 363 753 389 756 398 766 396 787 381 780 365 781 363 794 351 789 338 790 307 786 294 784 294 803 279 792 248 789 235 812 224 790 197 791 177 800 180 775 193 762 205 756 192 723 149 746 135 740 128 683 151 556""",torso_art)
near=cut("""273 418 301 429 322 451 330 481 321 521 294 568 254 620 217 664 186 687 187 674 166 700 133 728 124 729 119 709 124 656 111 661 106 633 109 596 124 557 117 559 125 535 147 508 137 508 146 489 173 463 164 465 190 439 222 419 247 416""")
face=cut("""230 409 251 391 247 392 266 344 258 351 287 315 275 325 310 289 327 288 299 270 294 254 299 251 299 241 310 242 309 234 324 236 335 232 353 240 371 253 411 245 444 245 472 253 467 235 474 237 476 224 482 228 490 218 499 223 503 219 511 227 515 225 521 242 526 256 516 280 535 303 547 333 551 370 545 400 525 435 509 450 497 454 486 461 479 459 470 465 457 458 453 464 432 456 422 461 402 455 385 454 341 436 317 456 304 432 277 418""")
# Image 10 supplies an upstroke texture. Local origin at the shoulder.
up=cut("""294 218 285 201 280 163 283 143 278 127 259 103 238 84 214 72 204 70 216 85 176 66 147 58 149 62 114 56 97 56 92 59 104 65 135 83 97 76 75 78 64 84 73 91 108 104 80 106 58 110 47 119 59 127 89 134 68 138 49 147 43 158 60 165 85 170 69 176 54 187 52 194 70 202 100 205 79 216 74 226 87 232 119 233 98 242 92 250 103 256 122 260 110 268 109 274 121 279 140 278 133 290 142 296 160 298 156 307 165 312 184 308 179 319 190 321 198 316 197 323 213 309 236 281 260 263""",source(10)[50:470,400:760])

babyface=cut("""741 269 751 247 746 250 760 234 769 227 779 211 780 218 795 198 793 205 818 186 820 187 815 195 845 188 837 196 867 198 855 200 884 211 878 211 900 232 894 231 909 262 904 259 907 277 887 285 870 301 854 312 829 322 804 328 786 328 767 323 754 312 745 298 741 285""")
down=art.copy()
yy,xx=np.mgrid[291:390,846:917]
mix=np.clip((xx-860-.62*(yy-315))/16,0,1)*np.clip((383-yy)/14,0,1)
sample=cv.remap(art,(1726-xx).astype('float32'),np.float32(325+(yy-307)*.75),cv.INTER_LINEAR)
sample=np.uint8(sample*np.clip(.98-(xx-864)*.003,.80,1)[...,None])
down[291:390,846:917]=sample*mix[...,None]+art[291:390,846:917]*(1-mix[...,None])
small=cut(' 775 311 848 282 889 291 911 362 913 381 902 394 887 403 852 406 815 395 802 385 793 378 785 365 779 365 773 350',down)
feet=cut('812 409 819 404 834 402 843 405 838 417 827 421 818 420 813 417')
toes=cut('861 403 873 396 886 395 892 400 886 413 878 416 865 414')
fold=cut('868 297 888 270 909 281 923 294 939 324 933 321 941 350 937 347 936 371 929 365 924 382 908 358 894 339 880 324')
# Lid and bill poses share feather samples from the cheeks.
def detail(kind,closed,speak,look):
    img=art.copy()
    if kind=='dad':
        eyes=[(410,394,26,17,-10),(500,384,16,17,-17)]
    else:
        eyes=[(766,287,7,9,-15),(821,269,8,10,-14)]
    for x,y,w,h,ang in eyes:
        if kind=='dad' and look:
            # Track towards the speaker
            u,v=(418,397) if x<440 else (499,389)
            dx,dy=(2,-4) if x<440 else (2,-3)
            a=np.zeros(img.shape[:2],np.uint8)
            cv.circle(a,(u,v),14,255,-1,cv.LINE_AA)
            cv.circle(img,(u,v),13,(147,185,223),-1,cv.LINE_AA)
            paint(img,layer(art,a),pose(dx,dy))
        if closed:
            # Overlay curved eyelids, each in local face coordinates.
            mask=np.zeros(img.shape[:2],np.uint8)
            cv.ellipse(mask,(x,y),(w+4,h+5),ang,0,360,255,-1,cv.LINE_AA)
            tile=art.copy()
            if kind=='dad':
                swatch=art[344:365,352:375] if x<450 else art[353:367,518:531]
            else:swatch=art[277:291,830:850]
            tile[y-35:y+35,x-39:x+39]=cv.resize(swatch,(78,70))
            paint(img,layer(tile,cv.GaussianBlur(mask,(11,11),2.2)))
            cv.ellipse(img,(x,y-2),(w,max(3,h//3)),ang,4,176,(31,50,83),3,cv.LINE_AA)
    if kind=='kid' and speak<1:
        mask=np.zeros(img.shape[:2],np.uint8)
        cv.ellipse(mask,(798,301),(10,11),-18,0,360,255,-1)
        tile=art.copy()
        tile[282:320,779:818]=cv.resize(art[287:306,815:836],(39,38))
        paint(img,layer(tile,cv.GaussianBlur(mask,(7,7),1.4)))
        bill=cut('784 294 785 286 792 280 797 281 803 287 804 298 800 307 797 308 793 301 790 296')
        if speak:
            paint(img,bill,pivot((793,286),h=.79))
        else:
            cv.fillConvexPoly(img,pts('785 293 803 287 797 300 794 301'),(38,87,149),cv.LINE_AA)
            paint(img,cut('784 293 786 285 791 281 796 281 802 287 792 291'))
    obj=face if kind=='dad' else babyface
    tex,loc=obj
    x,y=loc[:2,2].astype(int)
    h,w=tex.shape[:2]
    return np.dstack((img[y:y+h,x:x+w],tex[:,:,3])),loc
faces={(b,l):detail('dad',b,0,l) for b in (0,1) for l in (0,1)}
bfaces={(b,s):detail('kid',b,s,0) for b in (0,1) for s in (0,.5,1)}
# Build a continuous sky with a paper grain and four staggered ridgelines.
def scenery(sun_x,horizon):
    rng=np.random.default_rng(59)
    y,x=np.ogrid[:H,:W]
    v=y-horizon
    stops=[(-1300,[29,44,89]),(-700,[66,86,150]),(-360,[135,143,209]),(-160,[236,172,166]),(-25,[255,201,139]),(65,[240,161,135]),(350,[117,143,175]),(870,[45,66,113])]
    col=np.stack([np.interp(v,[t for t,c in stops],[c[i] for t,c in stops]) for i in [2,1,0]],2)
    dist=(x-sun_x)**2+(v+72)**2
    glow=np.exp(-dist/(2*194**2))
    skies=col+glow[:,:,None]*[-23,18,36]
    for i,j,k in [(13,62,5),(24,122,3),(5,43,5)]:
        skies+=cv.resize(rng.normal(size=(j,i)),(W,H),interpolation=cv.INTER_CUBIC)[:,:,None]*k
    skies+=np.exp(-dist/(2*65**2))[:,:,None]*[12,16,24]
    d=np.clip((56-np.sqrt(dist))/2,0,1)[:,:,None]
    scene=np.uint8(np.clip(skies*(1-d)+d*[164,240,255],0,255))
    for i,(color,level,depth) in enumerate([((161,142,190),-15,0),((167,134,144),55,45),((152,119,102),117,109),((125,92,68),209,154),((100,71,43),370,250)]):
        edge=horizon+level+np.interp(x,np.linspace(0,W,12),rng.uniform(-41,41,12))+np.interp(x,np.linspace(0,W,130),rng.uniform(-6,6,130))
        mask=np.uint8(y>=edge)*255
        if depth:
            for xx in range(-20,W+20,max(8,depth//5)):
                u=xx+rng.integers(-10,11)
                q=int(edge[0,np.clip(u,0,W-1)])
                high=int(depth*rng.uniform(.45,1.3))
                for sign in [-1,1]:
                    points=[(u,q-high)]
                    for j in range(1,13):
                        a=j*high/12
                        size=sign*a*rng.uniform(.16,.29)
                        points.extend([(u+size,q-high+a),(u+.34*size,q-high+a*.9)])
                    cv.fillPoly(mask,[np.int32(points+[(u,q+6)])],255,cv.LINE_AA)
        a=cv.GaussianBlur(mask,(13,13),2.8).astype(np.float32)[:,:,None]/255
        scene=np.uint8(np.clip(scene*(1-a)+a*(np.array(color)+glow[:,:,None]*[0,20,34]),0,255))
    # Non-repeating paper texture, kept still across all frames of a shot.
    grain=rng.normal(size=(H,W))*2.7
    for scale,strength in [(3,2.5),(7,1.7),(14,1.2)]:
        grain+=cv.resize(rng.normal(size=(H//scale,W//scale)),(W,H),interpolation=cv.INTER_CUBIC)*strength
    return np.uint8(np.clip(scene.astype(float)+grain[:,:,None],0,255))
rightLeaves=cut("991 0 945 0 939 24 948 37 962 31 969 17 977 22 958 41 924 54 919 36 904 30 894 47 876 22 851 25 857 38 833 50 825 63 847 69 867 65 890 63 856 78 833 78 822 96 815 109 832 111 811 126 807 152 828 149 840 134 845 152 861 143 870 117 881 124 872 144 893 137 890 169 902 177 916 159 916 139 929 152 938 128 927 104 934 104 918 89 928 65 956 52 944 80 957 78 965 112 978 107 985 118 991 107")

sin=math.sin
def dad(frame,m,t,peek=False):
    if peek:
        i=key(t,(6,0),(6.85,.24),(7.35,.11),(7.97,.22),(8.68,1.04),(9.09,.965),(9.5,1),(10,.94),(10.8,1.04),(11.4,.99))
        m=m@pose(-114+137*i,248-248*i)
        angle=key(t,(6,-6),(7.25,5),(8,-7),(8.75,-13),(9.7,-9),(10.3,-16),(11.4,-11))
        blink=7.44<=t<7.60 or 8.20<=t<8.32 or 10.12<=t<10.28
        look=int(t>=8.28)
        ext=0
    else:
        ext=key(t,(0,.03),(.31,0),(.78,.7),(1.16,1.03),(1.44,.98),(1.6,1),(1.92,.34),(2.23,0),(2.39,.04),(2.65,0))
        angle=key(t,(0,0),(.33,5),(1,-6),(1.53,-2),(1.82,8),(2.3,3),(2.64,6),(3.29,13),(3.55,11),(4.24,2))
        blink=.24<=t<.36 or 1.76<=t<1.88 or 3.55<=t<3.73
        look=0
    breath=sin(t*3.75)
    lean=key(t,(0,0),(.32,7),(1.26,-12),(1.92,12),(2.38,-3),(2.62,0),(3.34,24),(4.26,7),(6.5,0))
    torso=m@pivot((280,772),lean*0.069,0,0,1,1-lean*.0014+.006*breath)
    # Shoulder opens first, primaries trail on the return stroke.
    tip=key(t,(0,0),(.50,0),(1.24,1),(1.62,.94),(2.24,0)) if not peek else 0
    wing=pose(358+ext*93,518-ext*3,.45+.73*ext,42-55*ext-13*tip,(467,515),.80+.22*tip)
    paint(frame,fan,torso@wing)
    paint(frame,chest,torso)
    paint(frame,faces[blink,look],torso@pivot((398,423),angle,lean*.5,lean*.7+breath*2))
    paint(frame,near,torso@pivot((264,476),ext*14-lean*.11,0,-9*ext))
def child(frame,m,t,close):
    # Landing angle and spring response are measured around the fixed branch root.
    dt=max(0,t-4.98)
    spring=math.exp(-4.4*dt)*sin(15*dt)
    br=m@pivot((994,431),-6.6*spring-.34*sin(t*4))
    paint(frame,branch,br@pivot((840,410),w=1.30 if close else 1.17))
    flight=key(t,(4.18,1),(4.98,0))
    pos=br@pose(839+flight*312,410-157*flight-30*sin(flight*math.pi),1-.32*flight,flight*-9,(839,410))
    phase=(t-4.26)*math.pi*5.1
    body=pos@pivot((842,405),flight*-5+.9*sin(t*4),0,-1+3*sin(phase)*flight,1+.04*spring,1-.16*spring+.012*sin(t*4))
    airborne=key(t,(4.98,1),(5.29,0))
    if airborne>.27:
        for i in [1,-1]:
            p=(797,328) if i==1 else (887,315)
            sweep=i*(34*sin(phase)-12-35*(1-airborne))
            mat=pose(*p,i*(.13+.52*airborne),sweep,(264,235),.14+.47*airborne)
            paint(frame,up,body@mat)
    paint(frame,small,body)
    paint(frame,feet,pos@pose(0,-6*flight-1))
    paint(frame,toes,pos@pose(0,-6*flight-1))
    if airborne<=.27:paint(frame,fold,body@pivot((886,303),-airborne*104))
    angle=key(t,(4.2,5),(4.96,-2),(5.12,-10),(5.46,7),(5.93,-10),(6.5,-13),(7.28,-4),(8.2,-13),(8.82,5),(9.32,1),(9.88,-9),(10.35,-3),(10.92,10),(11.36,8))
    blink=5<=t<5.16 or 6.32<=t<6.44 or 8.62<=t<8.74 or 9.45<=t<9.6
    gap=max(max(0,1-abs(t-peak)/width) for peak,width in [(9.81,.11),(10.00,.11),(10.23,.14),(10.55,.13),(10.79,.14)])
    talk=1 if gap>.57 else .5 if gap>.14 else 0
    paint(frame,bfaces[blink,talk],body@pivot((831,301),angle,-2*gap,3*gap+8*spring))
cluster=cut("970 32 958 41 924 54 919 36 904 30 894 47 876 22 851 25 857 38 833 50 825 63 847 69 867 65 890 63 856 78 833 78 822 96 815 109 832 111 811 126 807 152 828 149 840 134 845 152 861 143 870 117 881 124 872 144 893 137 890 169 902 177 916 159 916 139 929 152 938 128 927 104 934 104 918 89 928 65 956 52 970 41")
def setup():
    skies=[scenery(790,1010),scenery(226,1160),scenery(585,1110)]

    return skies
def labels():
    fonts=old/'fonts'
    f=(ImageFont.truetype(str(fonts/'NotoSansCJKsc-Regular.otf'),76),ImageFont.truetype(str(fonts/'NotoSans-Regular.ttf'),48))
    cues=json.loads((ref/'subtitles.ruby.json').read_text())['cues'][17:25]
    frames={}
    for cue in cues:
        img,fill,stroke=layout(cue,[[0,1,1,1,0,[],{'yuanyuan':[269,306]},'']],f)
        for j in range(1+len(cue['dots'])):
            page=img.copy() if j==len(cue['dots']) else Image.new('RGBA',img.size)
            draw=ImageDraw.Draw(page)
            for x,y,r in cue['dots'][:j]:draw.ellipse((x-r,y-r,x+r,y+r),fill,stroke,3)
            if not j and cue['dots']:continue
            ar=np.asarray(page)
            item=layer(cv.cvtColor(ar,cv.COLOR_RGBA2BGR),ar[:,:,3])
            a=cue['start']-600
            for num in (range(a,cue['end']-600) if j==len(cue['dots']) else range(a-8+j*2,a-6+j*2)):
                frames[num]=item
    return frames
def scene(t):
    shot=0 if t<4.24 else 1 if t<6.52 else 2
    frame=skies[shot].copy()
    sway=sin(1.35*t)+.33*sin(2.85*t)
    paint(frame,rightLeaves,pose(-12,-18,-2.08,1.6*sway,(992,0),2.08))
    paint(frame,rightLeaves,pose(W+16,-16,2.1 if shot==1 else 1.76,1.5*sin(1.77*t),(992,0)))
    if shot==0:
        m=pose(-67,467,1.32)
        paint(frame,base,m)
        paint(frame,cluster,pose(226,639,-1.42,-9+1.3*sway,(970,42),1.42))
        dad(frame,m,t)
    elif shot==1:
        m=pose(563,1450,2.84,0,(840,410))
        child(frame,m,t,True)
    else:
        m=pose(-228,598,1.32)
        child(frame,pose(816,1288,1.56,0,(839,410)),t,False)
        dad(frame,m,t,True)
        paint(frame,rim,pose(-86,226,1.36))
    return frame

def draw(n):
    t=n/25
    frame=scene(t)
    # Short shutter only for high-speed wing strokes, keeping lettering sharp.
    if 10<=n<=21 or 40<=n<=54 or 107<=n<=129:
        sides=cv.addWeighted(scene(t-.008),.5,scene(t+.008),.5,0)
        soft=cv.addWeighted(sides,.42,frame,.58,0)
        if n>=107:
            # Hold the eyes and beak sharp while the wings sweep past.
            flight=key(t,(4.18,1),(4.98,0))
            x=round(552+2.84*(308*flight-8))
            y=round(1450-2.84*(148*flight+30*sin(flight*math.pi)+138*(1-.32*flight)))
            protect=np.zeros((H,W),np.uint8)
            cv.ellipse(protect,(x,y),(250,260),0,0,360,255,-1)
            a=cv.blur(protect,(61,61)).astype(np.float32)/255
            frame=cv.blendLinear(frame,soft,a,1-a)
        else:
            frame=soft
    if n in cards:paint(frame,cards[n])
    return frame
if __name__=='__main__':
    cards=labels()
    skies=setup()
    if len(sys.argv)>1:
        for stamp in sys.argv[1:]:
            cv.imwrite(f'/tmp/f{stamp}.jpg',draw(round(float(stamp)*25)))
    else:
        out.mkdir(exist_ok=True,parents=True)
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','25','-i','-','-ss','24','-t','11.36','-i',str(ref/'audio/dialogue.flac'),'-map','0:v','-map','1:a','-c:v','libx264','-crf','17','-preset','veryfast','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(out/'FR002-motion.mp4')],stdin=subprocess.PIPE)
        for n in range(284):enc.stdin.write(memoryview(draw(n)))
        enc.stdin.close()
        if enc.wait():raise RuntimeError('encoding failed')
