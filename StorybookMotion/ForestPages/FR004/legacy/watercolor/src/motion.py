from camera import *
from maple import leaf
from book import openbook
@lru_cache(None)
def golden():
 tex=art('14')[952:1128,331:510].copy()
 m=np.zeros(tex.shape[:2],np.uint8)
 p=[(357,1086),(371,1089),(388,1087),(408,1068),(426,1050),(441,1041),(465,1031),(477,1018),(479,1000),(473,985),(478,981),(483,992),(484,1014),(479,1043),(466,1064),(449,1080),(427,1091),(397,1098),(377,1096),(359,1090)]
 fill(m,np.array(p)-[331,952],255)
 bg=art('14').copy()
 roi=bg[952:1128,331:510]
 roi[:]=cv.inpaint(tex,cv.dilate(m,np.ones((6,6),np.uint8)),5,cv.INPAINT_TELEA)
 return bg,(tex,cv.GaussianBlur(m,(5,5),.9))
def place(im,obj,x,y,scale,rot,squash=1,opacity=1,soft=0):
 tex,m=obj
 M=cv.getRotationMatrix2D((0,0),rot,scale)
 M[:,:2]=M[:,:2]@np.diag([squash,1])
 radius=ceil(max(m.shape)*.8*scale)+6
 x0=max(0,int(x)-radius);y0=max(0,int(y)-radius)
 if y+radius<=0 or x+radius<=0:return
 reg=im[y0:int(y)+radius,x0:int(x)+radius]
 if reg.size==0:return
 M[:,2]=np.array([x-x0,y-y0])-M[:,:2]@(np.array(m.shape[::-1])*.5)
 size=reg.shape[1::-1]
 fg=cv.warpAffine(tex,M,size,borderMode=cv.BORDER_REFLECT)
 mask=cv.warpAffine(m,M,size)
 if soft:
  mask=cv.GaussianBlur(mask,(0,0),soft)
  fg=cv.GaussianBlur(fg,(0,0),soft)
 blend(reg,fg,mask*float(opacity))
def drift(im,t):
 # Descending, fluttering, then a short glide along the ground.
 u=(t-144.24)/8.72
 x=505-76*u+71*sin(u*4*pi-.83)
 y=478+714*u-34*sin(4*pi*u)
 rot=22+42*sin(u*4*pi+1.05)-58*smooth(.83,1,u)
 place(im,golden()[1],x,y,1.08,rot,.89+.11*cos(12*pi*u))
def pencil(im,t):
 if t<89.76:return
 # Thin contours on the blank side of the sketchbook.
 for k,start in enumerate((89.76,91.36)):
  if t<=start:continue
  if k==0:
   branch=bez((674,1263),(680,1250),(701,1216),(750,1181))
   path=np.vstack([bez((690,1241),(631,1173),(748,1142),(762,1171)),bez((762,1171),(787,1226),(741,1259),(690,1241))])
  else:
   branch=bez((744,1290),(762,1266),(786,1249),(849,1210))
   path=np.vstack([bez((757,1276),(774,1234),(808,1216),(863,1201)),bez((863,1201),(843,1236),(815,1268),(757,1276))])
  curve=np.vstack([path,branch])
  layer=im[1130:1300,620:890]
  tmp=layer.copy()
  line(tmp,curve[:int(len(curve)*smooth(0,1.31,t-start))]-[620,1130],(46,73,109),2)
  cv.addWeighted(tmp,.67,layer,.33,0,layer)
# Water masks follow the bank, in illustration pixels.
ponds={
'01':(0,[ (0,1330),(386,1140),(763,1147),(565,1648),(293,1654)],(263,1322,2.27)),
'02':(0,[(30,1117),(288,1069),(572,1092),(810,1116),(496,1410),(108,1426)],(536,1096,8.06)),
'04f':(0,[(276,1211),(869,1146),(938,1399),(553,1511),(365,1473)],(637,1290,29.78)),
'04':(0,[(7,1052),(664,1138),(720,1281),(503,1432),(408,1658),(0,1669)],(428,1117,32.68)),
'04g':(0,[(0,1220),(565,1173),(926,1212),(926,1511),(667,1657),(220,1669)],(434,1238,37.62)),
'13':(0,[(69,1180),(403,1101),(837,1113),(699,1335),(550,1441),(301,1467)],(532,1118,141.52)),
'14':(0,[(147,1320),(501,1296),(901,1345),(661,1661),(381,1656)],(675,1388,149)),
'15':(0,[(3,774),(430,765),(321,982),(9,1076)],(158,889,153)),
'16':(0,[(2,1150),(382,1162),(781,1183),(497,1666),(7,1662)],(349,1308,155.24))}
@lru_cache(None)
def pondmap(n):
 _,p,(x,y,t0)=ponds[n]
 m=np.zeros((1672,941),np.uint8)
 fill(m,p,255);top=min(v[1] for v in p)-32
 m=cv.GaussianBlur(cv.resize(m[top:],(235,(1672-top)//4)),(19,19),3).astype('f')/255
 Y,X=np.indices(m.shape,dtype='f')
 d=np.hypot(X*4-x,(Y*4-y+top)*3.4)
 return top,m,X,Y,d
def brook(im,t,n,factor):
 top,m,X,Y,d=pondmap(n)
 patch=im[top:];size=patch.shape[1::-1]
 x,y,start=ponds[n][-1]
 pulse=(t-start)
 intensity=max(0,min(1,pulse*3,1-pulse/3.7))
 rhythm=np.sin(Y*.73+X*.08+2.9*t)+np.sin(.3*Y-X*.038-2.15*t)
 a=m*factor
 wave=(2.95*intensity*np.sin(.097*d-8*t)+rhythm*1.24)*a
 patch[:]=cv.remap(patch,cv.resize((X+.5)*(size[0]/m.shape[1])-2+.42*wave,size)-1.5,cv.resize((Y+.5)*(size[1]/m.shape[0])-2+wave,size)-1.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
 if intensity>0:
  v=patch.copy()
  for k in range(3):
   l=pulse-.39*k
   if l<=0:continue
   r=10+105*l**.88
   arc(v,x,y-top,r,.27*r,(186,242,255),2,0,6+6*k,161-k*6)
   arc(v,x,y-top+2,r,.27*r,(66,111,145),1,0,18,137)
  cv.addWeighted(patch,1-.59*intensity,v,.59*intensity,0,patch)
@lru_cache(None)
def lightmap():
 rng=np.random.default_rng(432)
 shape=(209,118)
 y,x=np.indices(shape,dtype='f')
 g=sum(cv.resize(rng.normal(0,1,(i*2,i)).astype('f'),shape[::-1],interpolation=cv.INTER_CUBIC)*a for i,a in [(6,.55),(17,.33),(32,.19)])
 return x,y,g
def air(im,t,n,strength):
 X,Y,g=lightmap()
 v=sin(.8*t)+.44*sin(1.9*t-.7)
 if n!='veins':
  # Upper branches only. All figures are outside the animated strip.
  mx=(X*8+2.6*(v+np.sin(X*.135+t))*(1-Y/53)**2)[:53]
  my=(Y*8+1.63*np.cos(.1*X+1.42*t)*(1-Y/53)**2)[:53]
  if strength<1:mx=mx*strength+(1-strength)*8*X[:53];my=my*strength+(1-strength)*8*Y[:53]
  im[:424]=cv.remap(im,cv.resize(mx,(944,424))[:,:941]-3.5,cv.resize(my,(944,424))[:,:941]-3.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
 z=cv.remap(g,X+4.1*v+1.9*np.sin(.063*Y+t),Y+2.8*cos(.65*t),cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
 d=(X*.86+Y*.45-79-13*sin(t*.69))/19
 gain=(z*(6.5-3.1*np.exp(-((Y-113)/46)**2))+6.3*np.exp(-d*d)-2)*strength
 if n=='veins':gain+=14*np.exp(-((X+.5*Y-64-(t-115.64)*22)/22)**2)
 if n in ponds:gain[pondmap(n)[0]//8+4:]*=.67
 v=np.clip(128+gain,0,255).astype('uint8')
 cv.addWeighted(im,1,cv.cvtColor(cv.resize(v,(941,1672)),cv.COLOR_GRAY2BGR),1,-128,im)
def scene(f):
 t=f/25;s=t+2.12
 if f<22:
  out=openbook(np.interp(s,[0,.43,1.37,2.29,3],[0,.72,2.63,3.65,4.4]))
 elif f>=4020:
  out=openbook(4.4*(1-smooth(160.8,165.53,t)),'16')
  if t>=165.52:out=cv.convertScaleAbs(out,alpha=1-.82*smooth(165.57,166.24,t))
 else:
  n,z,x,y=camera(f)
  im=(golden()[0] if n=='14' else art(n)).copy()
  v=smooth(.88,1.82,t)*(1-smooth(159.1,160.8,t))
  air(im,t,n,v)
  if n in ponds:brook(im,t,n,v)
  if n=='14':drift(im,t)
  if n=='08':pencil(im,t)
  if n=='04f':
   u=(t-29.68)/2.24
   place(im,leaf(),828+62*u+52*sin(u*6),-127+1526*u,.63,-112*u,.66+.32*cos(7*u),.92,1.4)
  if n in ('03','07','09r','12'):
   for a,x0,y0,dur,side in [(16.55,164,-103,6.1,-1),(53.2,198,-108,5.6,-1),(96.16,814,-102,5,1),(119.1,150,-94,5.45,-1)]:
    u=(t-a)/dur
    if 0<u<1:
     place(im,leaf(),x0+side*(320*u+72*sin(10*u)),y0+1192*u-35*sin(12*u),.42,-32+side*213*u,.74+.26*cos(4*pi*u),.86,1.3)
  out=view(im,x,y-570,941/z)
 if 1.55<s<6.9:
  # The red leaf clears the left pop-up and drifts to the pond.
  u=smooth(1.55,4.39,s)
  x=key(s,1.55,173,2.25,65,2.98,242,3.61,112,4.39,287,6.9,328)
  y=key(s,1.55,922,2.32,626,3.02,643,3.78,1263,4.39,1512,6.9,1537)
  scale=key(s,1.55,0,2.33,.53,3.25,.75,4.39,.46)
  place(out,leaf(),x,y,scale,55-236*u+14*sin(9*s)*(1-u),.74+.26*cos(12*u),1-smooth(5.63,6.9,s),.9)
 return out
