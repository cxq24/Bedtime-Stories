"""Articulated watercolor cutouts. Coordinates are in the original model sheets."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'base'/'source'))
from paint import *
def affine(p=(0,0),a=0,s=1,d=(0,0)):
 M=np.eye(3);M[:2]=cv.getRotationMatrix2D(tuple(map(float,p)),float(a),float(s));M[:2,2]+=d
 return M
def pos(M,p):
 return (M@[*p,1])[:2]
def between(p,q,a,b):
 # Map the two endpoints of a joint onto the animated limb.
 v=np.array(q)-p;w=np.array(b)-a
 ang=degrees(atan2(v[1],v[0])-atan2(w[1],w[0]))
 return affine(p,ang,np.linalg.norm(w)/np.linalg.norm(v),np.array(a)-p)
def mask(im,l):
 z=np.zeros(im.shape[:2],np.uint8)
 fill(z,np.array(l).reshape(-1,2),255)
 return z
def sprite(im,a):
 x,y,w,h=cv.boundingRect(a)
 sl=np.s_[y:y+h,x:x+w]
 return x,y,im[sl].copy(),a[sl].copy()
def stamp(im,part,M):
 x,y,p,k=part
 h,w=k.shape
 tr=M[:2].copy();tr[:,2]+=M[:2,:2]@[x,y]
 a,b,c,d=cv.boundingRect(cv.transform(np.float32([[[0,0],[0,h],[w,h],[w,0]]]),tr))
 X=max(0,a);Y=max(0,b);u=min(a+c,im.shape[1]);v=min(b+d,im.shape[0])
 if u<=X or v<=Y:return
 tr[:,2]-=[X,Y];size=u-X,v-Y
 z=cv.warpAffine(k,tr,size)
 f=cv.warpAffine(p,tr,size,flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 roi=im[Y:v,X:u]
 # Blend feather edges while retaining original pigment in opaque areas.
 z=cv.cvtColor(z,cv.COLOR_GRAY2BGR)
 cv.add(cv.multiply(f,z,scale=1/255),cv.multiply(roi,255-z,scale=1/255),dst=roi)
def shade(im,x,y,w,h,a=.32):
 u=max(0,int(x-1.5*w));v=max(0,int(y-1.6*h))
 reg=im[v:max(0,int(y+1.6*h)),u:max(0,int(x+w*1.5))]
 if not reg.size:return
 Y,X=np.indices(reg.shape[:2],dtype='f')
 m=a*np.exp(-2*((X+u-x)**2/w**2+(Y+v-y)**2/h**2))
 blend(reg,np.full_like(reg,(98,74,68)),m*255)
# Name, source crop, anchor, neck, head outline, eye, bill hinge / tip,
# wing hinge and edge, legs (upper joint, ankle, toes mask).
spec={
 'kid':('chick',610,0,244,(302,216),
 [209,205,208,115,233,26,307,8,428,42,457,148,447,178,427,183,398,216,374,237,308,253,244,238],
 [(342,145,14)],(383,163,436,163),
 [((251,265),[284,257,274,325,237,368,185,412,83,464,78,415,99,314,163,254,226,238])],
 [(286,485,315,537,[299,523,332,521,379,536,382,557,337,559,301,544]),(203,484,222,551,[201,538,240,538,294,552,295,593,172,581,168,558])]),
 'mom':('mother',629,0,291,(393,179),
 [312,177,325,49,345,5,444,3,495,54,503,133,473,150,451,184,426,206,358,213,322,201],
 [(415,100,12)],(452,119,494,122),
 [((313,269),[317,224,375,258,355,325,313,386,242,431,127,468,109,432,151,350,209,271])],
 [(343,502,365,562,[341,551,400,548,448,564,443,586,375,591,319,572]),(260,502,270,571,[248,556,289,555,344,572,355,612,224,589,224,568])]),
 'dad':('father',0,614,221,(158,131),
 [83,125,50,111,62,47,141,1,199,2,237,77,225,109,198,128,152,157,106,151],
 [(129,80,11)],(101,96,61,97),
 [((231,268),[154,291,195,241,275,231,364,260,410,341,431,441,375,436,253,412,192,358])],
 [(216,492,206,546,[192,529,218,537,227,568,140,566,140,537]),(252,495,237,554,[224,541,254,538,282,566,248,591,163,586,159,562])]),
 'turn':('father',618,0,227,(205,157),
 [142,134,181,39,193,8,254,10,309,128,283,167,223,201,182,187],
 [(221,107,11)],(251,126,291,130),
 [((282,281),[220,289,261,250,333,246,416,325,455,466,371,453,275,401])],
 [(193,489,177,546,[160,531,202,540,221,565,136,580,113,552]),(282,489,269,557,[251,539,294,543,315,577,231,595,207,574])]),
 'front':('chick',0,0,302,(310,213),
 [183,208,182,57,276,8,360,6,435,100,420,216,361,232,274,241,227,220],
 [(266,145,12),(357,145,12)],(312,170,312,182),
 [((195,275),[141,449,121,408,105,305,171,223,215,266,210,327,177,384]),((421,282),[460,451,421,360,392,291,414,245,488,310,496,417])],
 [(245,485,244,545,[226,534,259,533,297,570,170,587,172,559]),(351,485,357,547,[340,532,372,530,429,556,411,588,309,576])])
}
def feather(tex,name):
 # Threshold the warm paper, keeping fine barb edges. Suppress the ground shadow.
 b,g,r=cv.split(tex.astype('f'))
 score=(243-g)*.64+(228-b)*.36
 alpha=np.clip((score-14)*12,0,255).astype('uint8')
 foot=np.clip(np.maximum((r-b-65)*14,(173-g)*11),0,255).astype('uint8')
 alpha[531:]=cv.min(alpha[531:],foot[531:])
 alpha=cv.morphologyEx(alpha,cv.MORPH_CLOSE,np.ones((4,4),np.uint8))
 ct,_=cv.findContours((alpha>60).astype('uint8'),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)
 solid=np.zeros_like(alpha);cv.drawContours(solid,[max(ct,key=cv.contourArea)],-1,255,-1)
 solid[531:]=cv.min(solid[531:],cv.morphologyEx(foot[531:],cv.MORPH_CLOSE,np.ones((4,4),np.uint8)))
 return cv.GaussianBlur(solid,(3,3),.65)
@lru_cache(None)
def rig(name):
 file,x,y,c,n,h,eyes,jaw,wings,legs=spec[name]
 img=cv.imread(str(A/'identities'/('grouse_'+file+'.png')))[y:y+610,x:x+610].copy()
 alpha=feather(img,name)
 def part(path,blur=1):
  m=mask(img,path)
  return sprite(img,cv.min(cv.GaussianBlur(m,(0,0),blur),alpha))
 headmask=mask(img,h)
 ht=part(h,3)
 body=alpha.copy();body[:n[1]-15]=0
 # Keep the shaded neck behind the head, removing exposed bill and eye pixels.
 if name=="kid":
  body[:241,352:]=cv.min(body[:241,352:],mask(img,[350,204,367,204,389,224,413,243,417,268,348,268])[:241,352:])
 elif name=="mom":body[:189,455:]=0
 if name=="kid":
  yy,xx=np.indices(body.shape)
  limit=509-(xx-231)**2*.00082+3*np.sin(xx*1.7)+1.6*np.sin(xx*.4)
  body[yy>limit]=0
 elif name=="front":
  body[510:]=0
 else:body[legs[0][1]+15:,:330 if name in ("dad","turn") else 610]=0
 torso=sprite(img,body)
 ws=[(pivot,part(pth,3)) for pivot,pth in wings]
 ls=[]
 for a,b,u,v,path in legs:
  q=[a-13,b-11,a+13,b-11,u+13,v+6,u-13,v+6]
  if name=="kid":
   if u==222:path=[204,539,234,540,246,551,290,557,296,588,163,589,170,553]
   else:path=[302,525,324,525,342,532,381,533,386,550,350,560,325,551,307,543]
  fx,fy,ft,fa=part(path,.8)
  labels,regions,stats,_=cv.connectedComponentsWithStats((fa>79).astype(np.uint8))
  fa[regions!=1+np.argmax(stats[1:,cv.CC_STAT_AREA])]=0
  tx,ty,st,sm=part(q)
  if name=="kid":
   bb,gg,rr=cv.split(st.astype('f'))
   sm=cv.min(sm,np.clip((rr-bb-56)*16,0,255).astype(np.uint8))
  ls.append(((a,b),(u,v),(tx,ty,st,sm),(fx,fy,ft,fa)))
 return torso,ht,ws,ls
def expression(name,head,shut,voice,look):
 X,Y,src,k=head
 f=src.copy();k=k.copy()
 _,_,_,_,n,h,eyes,bill,_,_=spec[name]
 for x,y,r in eyes:
  x-=X;y-=Y
  if shut>.035 or look:
   # Use adjacent feather colour to paint the lid, leaving the sightline visible.
   a=int(r*1.48)
   reg=f[y-a:y+a,x-a:x+a];patch=reg.copy()
   adj=src[y+a+2:y+3*a+2,x-a:x+a]
   if reg.shape!=adj.shape:continue
   if look:
    m=np.zeros((2*a,2*a),np.uint8)
    arc(m,a,a,r+2,r+3,255)
    dx=float(look[0]);dy=float(look[1])
    shifted=cv.warpAffine(patch,np.float32([[1,0,dx],[0,1,dy]]),(2*a,2*a),borderMode=cv.BORDER_REFLECT)
    blend(reg,shifted,cv.GaussianBlur(m,(7,7),1.1))
   if shut>.035:
    m=np.zeros((2*a,2*a),np.uint8);arc(m,a,a,r*1.27,r*1.33,255)
    edge=round(a+r*(2.44*shut-1.22))
    if shut<.93:m[max(0,edge):]=0
    blend(reg,adj,cv.GaussianBlur(m,(5,5),1))
    if shut>.46:arc(f,x,y+r*(shut-1),r*.98,r*.35,(43,56,77),2,0,7,173)
 a,b,u,v=bill;a-=X;b-=Y;u-=X;v-=Y
 if voice>.025:
  if name=='front':
   arc(f,a,b+6,12,voice*9,(40,52,89))
   line(f,[(a-13,b),(a,b+7+voice*10),(a+12,b)],(87,103,126),4)
  else:
   d=1 if u>a else -1
   # Open the lower mandible around the bill commissure.
   q=(u-7*d,v+voice*18+2)
   pts=[(a,b),(u,v-1),q,(a+13*d,b+7)]
   fill(f,pts,(44,51,84));fill(k,pts,255)
   line(f,[(a,b+1),(a+12*d,b+5),q],(77,87,104),4)
   line(k,[(a,b+1),(a+12*d,b+5),q],255,5)
   line(f,[(a+10*d,b+4),q],(139,149,169),1)
 return X,Y,f,k
def actor(im,name,x,y,s,t,*,flip=False,tilt=0,lean=0,lift=0,shift=0,wing=0,voice=0,blinks=(),gaze=None,feet=None,bob=0,breath=1,shadow=True):
 _,_,_,cx,neck,_,eyes,bill,_,_=spec[name]
 torso,ht,ws,ls=rig(name)
 base=np.array([[s*(-1 if flip else 1),0,x],[0,s,y],[0,0,1.]])@affine(d=(-cx,-568))
 if shadow:
  shade(im,x,y+3,274*s,40*s,.33);shade(im,x,y+2,139*s,19*s,.42)
 idle=sin(3.73*t+len(name))*breath
 piv=(cx,467)
 body=affine(piv,lean,1,(shift,bob-2.6*idle))
 head=body@affine(neck,tilt+1.05*idle-2.1*voice,1,(0,-lift-2.8*voice))
 for i,(hip,joint,shin,toes) in enumerate(ls):
  off=feet[i] if feet else (0,0,0)
  land=np.array(joint)+off[:2]
  if name=="kid":
   top=pos(base@body,hip);end=pos(base,land)
   line(im,[top,end],(92,130,171),max(2,int(16*s)))
   disk(im,*end,9*s,(89,132,180))
  stamp(im,shin,base@between(hip,joint,pos(body,hip),land))
  stamp(im,toes,base@affine(joint,off[2],1,off[:2]))
 stamp(im,torso,base@body)
 for i,(point,part) in enumerate(ws):
  a=(wing+idle*1.2)*(-1 if (i or name in ('dad','turn')) else 1)
  stamp(im,part,base@body@affine(point,a))
 b=bump(t,*blinks,w=.082)
 stamp(im,expression(name,ht,b,voice,gaze),base@head)
 return lambda x,y:pos(base@head,(x,y))
def gait(phase,stride=82):
 # Each moving toe follows a lifting arc. The supporting toe cancels pelvis movement.
 p=phase%2
 def ankle(u):
  if u<1:return (stride*(smooth(0,1,u)*2-u-.5),-43*sin(pi*u),-21*sin(2*pi*u))
  return (stride*(1.5-u),0,0)
 return dict(feet=[ankle(p),ankle((p+1)%2)],bob=7*cos(2*pi*p)-5,lean=2.4*sin(2*pi*p)-4,wing=-5*sin(pi*p)**2)
