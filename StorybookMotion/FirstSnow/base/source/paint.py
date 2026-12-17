import numpy as np, cv2 as cv, os, sys, json, subprocess as sp
from pathlib import Path
from functools import lru_cache
from math import *
from PIL import Image, ImageFont, ImageDraw
cv.setNumThreads(1)
D=Path(__file__).resolve().parents[1]
A=D/'assets'
W,H=720,1280
def smooth(a,b,t):
 u=min(1,max(0,(t-a)/(b-a)))
 return u*u*(3-2*u)
def key(t,*k):
 v=k[1]
 for i in range(2,len(k),2):
  if t<=k[i]:return v+(k[i+1]-v)*smooth(k[i-2],k[i],t)
  v=k[i+1]
 return v
def bump(t,*times,w=.18):
 return max([0]+[exp(-((t-x)/w)**2) for x in times])
@lru_cache(None)
def sound(num):
 pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(A/f'orig{num}.m4a'),'-ar','48000','-ac','1','-f','f32le','-']),np.float32)
 z=pcm[:len(pcm)//1920*1920].reshape(-1,1920)
 q=np.sqrt(np.mean(z*z,axis=1))
 return np.convolve(np.clip((q-.004)/np.percentile(q,94),0,1)**.65,[.16,.65,.19],'same')
def talk(num,t,a,b):
 if not a<=t<=b:return 0
 v=sound(num)[round(t*25)]
 return v*(.83+.17*sin(t*32))
@lru_cache(None)
def art(n):
 return cv.imread(str(A/(n+'.jpg')))
def view(im,x,y,width,roll=0):
 y+=570
 m=cv.getRotationMatrix2D((x,y),roll,W/width)
 m[:,2]+=np.array([W/2-x,H/2-y])
 return cv.warpAffine(im,m,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)
def pt(x,y):return int(round(x)),int(round(y))
def poly(p):return np.int32(np.round(p))
def line(im,p,c,w=1,closed=False):
 cv.polylines(im,[poly(p)],closed,c,w,cv.LINE_AA)
def fill(im,p,c):
 cv.fillPoly(im,[poly(p)],c,cv.LINE_AA)
def disk(im,x,y,r,c):
 cv.circle(im,pt(x,y),max(1,round(r)),c,-1,cv.LINE_AA)
def arc(im,x,y,a,b,col,w=-1,ang=0,lo=0,hi=360):
 cv.ellipse(im,pt(x,y),pt(a,b),ang,lo,hi,col,w,cv.LINE_AA)
def bez(a,b,c,d):
 u=np.linspace(0,1,41)[:,None];v=1-u
 return v**3*a+3*v*v*u*b+3*v*u*u*c+u**3*d
def blend(dst,src,m):
 a=m[:,:,None].astype(np.float32)/255.
 dst[:]=np.clip(dst+(src.astype('f')-dst)*a,0,255)
