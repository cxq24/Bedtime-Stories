"""A shared linen case with a story-specific cover engraving and pop-up insert."""
from paint import *
import book, sample as b
from book import star, gold
from PIL import ImageOps
base_tree=book.tree
base_desk=book.desk

def setup(ep,title,source):
    @lru_cache(None)
    def cover():
        im=b.foil().copy()
        # Use the approved cloth and spine but print this episode's own title and painting.
        noise=np.random.default_rng(12).normal(0,3,(105,452,1))
        patch=np.clip(np.array([39,52,128])+noise,0,255).astype('uint8')
        im[1093:1198,254:706]=patch
        pic=source(2 if ep==3 else 0)
        w=pic.shape[1];h=int(.9*w)
        top=int((pic.shape[0]-h)*{1:.36,2:.21,3:.42}[ep])
        mat=cv.resize(pic[top:top+h],(640,576),interpolation=cv.INTER_AREA)
        m=np.zeros((576,640),np.uint8);arc(m,320,288,290,274,255)
        cv.copyTo(mat,m,im[469:1045,161:801])
        p=Image.fromarray(im[:,:,::-1]);d=ImageDraw.Draw(p)
        d.text((480,1138),title,font=font(min(53,435//len(title)),True),anchor='mm',fill='#ffe29b')
        return np.asarray(p)[:,:,::-1].copy()
    @lru_cache(None)
    def paper():
        p=b.reverse().copy()
        return p
    @lru_cache(None)
    def leaf_art(_):
        return cv.resize(b.page(0),(941,1672),interpolation=cv.INTER_AREA)
    @lru_cache(None)
    def desk():
        d=base_desk().copy()
        if ep==2:d=np.clip(d*[1.12,.68,.54]+[23,4,3],0,255).astype('uint8')
        return d
    @lru_cache(None)
    def forest(n):
        pic,matte=base_tree(n)
        if ep==2:pic=np.clip(pic*[1.2,.76,.60]+[27,6,8],0,255).astype('uint8')
        if ep==1:pic=np.clip(pic*[.89,1.13,.87],0,255).astype('uint8')
        if ep==3:pic=np.clip(pic*[1.14,1.24,.72],0,255).astype('uint8')
        return pic,matte
    book.cover=cover;book.paper=paper;book.art=leaf_art;book.tree=forest;book.desk=desk
    def opener(f):
        sec=(f+51)/25
        times={1:[0,.50,1.22,2.17,2.84],2:[0,.70,1.48,2.09,2.84],3:[0,.62,1.39,2.32,2.84]}[ep]
        clock=np.interp(sec,times,[0,.66,2.62,3.66,4.4])
        out=book.openbook(clock)
        if ep==1:
            # Tuan Tuan counts three trees. They rise one by one from the binding.
            for j,x in enumerate([339,540,741]):
                v=smooth(1.31+j*.124,1.75+j*.124,sec)
                leave=smooth(2,2.59,sec)
                if v>0 and leave<1:
                    sprite=forest([2,0,1][j])
                    h=round((426 if j!=1 else 521)*v*(1+.45*leave))
                    w=round(248*(1+.65*leave))
                    xx=round(x-w/2+(j-1)*520*leave)
                    yy=round(1154+371*leave-h)
                    if h>4 and 0<=xx and xx+w<=1080:
                        tex=cv.resize(sprite[0],(w,h),interpolation=cv.INTER_AREA)
                        mask=cv.resize(sprite[1],(w,h),interpolation=cv.INTER_AREA)
                        blend(out[yy:yy+h,xx:xx+w],tex,mask*(1-smooth(1.97,2.32,sec)))
        elif ep==2:
            # Two speckled paper eggs cradled in a nest; the moon rises with the page.
            v=smooth(1.10,1.48,sec)*(1-smooth(1.63,1.79,sec))
            if v:
                layer=out.copy(); y=round(1193-124*v)
                for k in range(18):
                    a=2*pi*(k/18)
                    arc(layer,540,y+34,223-2*k,58+k,(49,70+3*k,117+4*k),7,7*sin(a),0,360)
                for x,tilt in [(478, -15),(607,13)]:
                    arc(layer,x,y-52,62,86,(150,189,224),-1,tilt)
                    arc(layer,x-5,y-59,57,80,(208,232,249),-1,tilt)
                    for k in range(18):
                        disk(layer,x+39*sin(k*19),y-63+56*cos(1.67*k),1+k%3,(132,166,186))
                for k in range(10):arc(layer,540,y+10,214-4*k,65+k,(41,67+5*k,110+7*k),8,3*sin(k),0,180)
                cv.addWeighted(layer,v,out,1-v,0,out)
            for j in range(10):
                u=(sec*.52+j*.317)%1
                star(out,68+(j*227)%945,82+(j*73)%312,1+11*(sin(pi*u)**3)*(1-smooth(1.8,2.55,sec)),gold)
        else:
            # Three knocks make small golden echoes at the wooden bucket on the case.
            for i in range(3):
                u=(sec-.12-i*.22)/.54
                if 0<u<1:
                    layer=out.copy()
                    for j in [-1,1]:
                        arc(layer,527,1042,98+235*u,76+185*u,gold,9,12,(-38 if j==1 else 142),38 if j==1 else 218)
                    v=.86*sin(pi*u)
                    cv.addWeighted(layer,v,out,1-v,0,out)
        return out
    return opener
