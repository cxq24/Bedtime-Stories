"""Precompute the v2 turning sheet and shadow fields once per turn phase."""
import numpy as np, cv2 as cv
from functools import lru_cache
from math import sin, cos, pi
import sample as b
W,H=b.W,b.H
@lru_cache(30)
def fields(k):
    t=k/26
    X,Y=b.grid()
    u=t*.44+.56*b.smooth(0,1,t)
    ang=.33*(1-u)**1.7+.048+.012*sin(pi*u)
    nx,ny=cos(ang),sin(ang)
    r=26+96*sin(pi*u)**.92
    crease=(nx*W+ny*H)*(1-u)-u*142
    d=X*nx+Y*ny-crease
    q=np.clip(d/r,0,1)
    rad=np.arcsin(q)
    half=np.sqrt(np.maximum(0,1-q*q))
    df=r*rad-np.maximum(0,d)
    xf=X+nx*df;yf=Y+ny*df
    front=(d<r)&(xf<W)&(yf<H)
    db=r*(pi-rad)-np.minimum(0,d)-d
    xb=X+nx*db;yb=Y+ny*db
    back=(d<r)&(xb<W)&(yb<H)
    def shadow(mask,delta,blur):
        sm=cv.resize(mask.astype('uint8')*255,(W//5,H//5),interpolation=cv.INTER_AREA)
        sm=cv.warpAffine(sm,np.float32([[1,0,delta/5],[0,1,delta/9]]),(W//5,H//5),borderMode=cv.BORDER_REPLICATE)
        return cv.resize(cv.GaussianBlur(sm,(0,0),blur/5),(W,H)).astype('f')/255
    fade=min(1,4*sin(pi*u))
    g=np.where(front,(1-.37*(1-half)+.062*np.sin(2*rad))*(1-fade*(.29*shadow(back,-15,29)+.12*shadow(back,-3,6))),
                  1-fade*(.34*shadow(front,24,32)+.17*shadow(front,5,6)))
    g[back]=(.938+.085*np.cos(np.minimum(4,db/(r*1.27)))-.32*(1-half)+.075*np.sin(rad*2))[back]
    reach=np.clip(xf/W,0,1)**2*(1+.22*yf/H)*sin(pi*min(1,t/.91))**2
    sx=np.where(back,xb,np.where(front,xf+83*reach,X))
    sy=np.where(back,yb,np.where(front,yf+(16+21*(.5-yf/H))*reach,Y))
    sy=np.clip(sy,0,H-1)+np.where(back,2*H,np.where(front,0,H)).astype('f')
    maps=cv.convertMaps(np.clip(sx,0,W-1),sy,cv.CV_16SC2)
    edge=np.where((np.minimum(W-xb,H-yb)<3)&back)
    contour=cv.morphologyEx((front.astype('uint8')+back.astype('uint8')),cv.MORPH_GRADIENT,np.ones((3,3),'uint8'))
    return maps,cv.merge([np.round(128*g).astype('uint8')]*3),edge,np.where(contour)
def curl(a,c,k):
    maps,shade,edge,outline=fields(k)
    im=cv.remap(np.vstack((a,c,b.reverse())),*maps,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    im=cv.multiply(im,shade,scale=1/128)
    im[edge]=(135,187,223)
    im[outline]=cv.GaussianBlur(im,(3,3),.65)[outline]
    return im
