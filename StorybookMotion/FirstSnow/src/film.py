"""First Snow, 25 fps. All staging times are in the unchanged dialogue recording."""
from actors import *
from winter import drift,blade,crystal,drop
from opening import openbook
N=1465
@lru_cache(None)
def bg(n,b):
 tex=cv.imread(str(ROOT/'art'/f'{n}.png'))
 return cv.GaussianBlur(tex,(0,0),b) if b else tex
def scene(n='path',cx=.5,cy=.5,zoom=1,b=0):
 tex=bg(n,b);h,w=tex.shape[:2]
 s=max(W/w,H/h)*zoom
 x=np.clip(cx*w,W/2/s,w-W/2/s)
 y=np.clip(cy*h,H/2/s,h-H/2/s)
 return cv.warpAffine(tex,np.float32([[s,0,W/2-x*s],[0,s,H/2-y*s]]),(W,H),borderMode=cv.BORDER_REPLICATE)
def white(im,m):
 if m>0:cv.addWeighted(im,1-m,np.full_like(im,(254,248,242)),m,0,im)
def flakes(im,t):
 return drift(im,t)
def breath(im,x,y,t,start,sign=1):
 u=(t-start)/.75
 if not 0<u<1:return
 x+=sign*(14+74*u);y-=44*u
 k=np.zeros((H//4,W//4),np.uint8)
 arc(k,x/4,y/4,5+10*u,3+6*u,255,ang=-25*sign)
 k=cv.GaussianBlur(k,(25,25),5)
 blend(im,np.full_like(im,(255,254,250)),cv.resize(k,(W,H))*.37*sin(u*pi))
def reveal(t):
 s=t+2
 p=key(s,0,.31,.19,.72,.98,2.34,1.81,3.68,2.49,4.4)
 im=openbook(p)
 if s>1.56:
  u=smooth(1.55,2.42,s);crystal(im,564-210*u,191+478*u,15+69*u,110*u)
  white(im,.46*smooth(2.32,2.52,s))
 return im
def discovery(t):
 if t<.52:return reveal(t)
 if t<4.13 or 5.17<=t<8.04:
  close=t>5
  u=smooth(.5,3.7,t)
  im=scene('field',.425+.02*u,.46,1.3,4)
  s=1.62+.22*u if not close else 2.36+.32*smooth(5.17,7.83,t)
  x=285-99*s;y=647+420*s
  a=talk(19,t,1,3.8)
  tilt=key(t,.5,12,.96,18,1.22,5,1.57,12,2.48,1,3.27,8,3.78,4,4.21,-1,5.18,22,5.73,18,7.1,13,7.88,17)
  tr=actor(im,'kid',x,y,s,t,tilt=tilt,voice=a,blinks=(1.12,2.53,3.91,7.55),gaze=(2,-2),lift=7*bump(t,1.44,3.11,w=.28),shadow=False)
  X,Y=tr(422,141)
  z=smooth(.5,1.00,t);m=smooth(5.43,7.15,t);r=(29-16*m)*s
  X-=160*(1-z);Y-=r+430*(1-z)
  crystal(im,X,Y,r,90*z-tilt,1-m)
  drop(im,X,Y+2*s*m,13*s*m)
  if close and 6.48<t<7.46:
   j=sin((t-6.48)*pi/.98)**4
   from opening import star
   star(im,X-8,Y-10,13*j,(255,255,255))
  white(im,.46*(1-smooth(.52,.81,t)))
 elif t<5.17:
  # The head and the pupil rise before the breast stretches.
  im=scene('path',.51,.49,1.27,2)
  j=smooth(4.33,4.99,t)
  tr=actor(im,'kid',296,1079,1.04,t,tilt=1+19*j,lift=10*j,lean=4*j,wing=-5*bump(t,4.63),gaze=(2,-2),blinks=(4.28,))
  x,y=tr(422,141);crystal(im,x,y-29,30,16-j*22)
 elif t<12.4:return blade(t)
 else:raise ValueError
 return flakes(im,t)
def answer(t):
 u=smooth(12.36,15.52,t)
 if t<15.52:
  im=scene('path',.41+.022*u,.504,1.32,1.4)
  a=talk(19,t,12.65,15.28)
  tr=actor(im,'mom',201,1006,1.23-.12*u,t,lean=-5-2*u,tilt=key(t,12.4,-3,13.2,-14,13.77,-6,14.38,-13,15.38,-9),voice=a,blinks=(13.6,15.38),gaze=(1,2))
  breath(im,*tr(492,122),t,13.19)
  actor(im,'kid',529,1086,.61,t,flip=True,tilt=24+6*sin(t*3),lean=5,gaze=(1,-2),blinks=(13.13,14.88))
 elif t<17.18:
  im=scene('field',.51,.46,1.5,3)
  a=talk(19,t,15.64,18.9)
  tr=actor(im,'front',350,1209,1.43,t,tilt=key(t,15.51,-5,16.21,7,16.72,5,17.16,-8),lift=7,voice=a,gaze=(-2,-2),blinks=(16.65,),wing=-7*bump(t,16.24,w=.33))
  crystal(im,555-(t-15.52)*191,154+(t-15.52)*146,16,62*t)
 else:
  j=smooth(17.15,19.25,t)
  im=scene('path',.5,.53,1.14-.14*j)
  actor(im,'mom',144,942,.79,t,tilt=-12+3*j,blinks=(17.3,18.8))
  actor(im,'dad',560,942,.72,t,tilt=9+6*j,blinks=(18.48,),gaze=(-2,2))
  actor(im,'kid',319,1100,.61,t,tilt=10+18*j,voice=talk(19,t,17,18.89),blinks=(17.81,),gaze=(1,-2))
 return flakes(im,t)
def tracks(im,x,y,size,angle=0,flat=1,depth=1):
 # Three tapered toes and a short rear toe pressed into powder with a light rim.
 if x < -size or x>W+size or y<-size or y>H+size:return
 r=int(size*1.45+4);l=max(0,int(x)-r);top=max(0,int(y)-r)
 reg=im[top:min(H,int(y)+r),l:min(W,int(x)+r)]
 if not reg.size:return
 a=np.zeros(reg.shape[:2],np.uint8)
 R=cv.getRotationMatrix2D((0,0),angle,size/100)[:2,:2]
 def P(i,j):
  X,Y=R@[i,j];return pt(x-l+X,y-top+Y*flat)
 for xx,yy in [(-60,-51),(2,-84),(64,-55),(-13,33)]:
  for q in np.linspace(0,1,23):
   disk(a,*P(xx*q,yy*q),size*(.084-.054*q+.012*sin(16*q)),255)
 a=cv.GaussianBlur(a,(0,0),max(.8,size/43))
 rim=cv.warpAffine(a,np.float32([[1,0,0],[0,1,max(2,size*.065)]]),a.shape[1::-1])
 blend(reg,np.full_like(reg,(255,255,255)),rim*depth)
 blend(reg,np.full_like(reg,(165,138,121)),a*depth*.79)
 blend(reg,np.full_like(reg,(220,201,188)),cv.min(a,rim)*.53)
 if size>=36:
  # Irregular edge crystals and loose powder kicked up by the toe.
  rng=np.random.default_rng(342)
  for j in range(44):
   toe=((-60,-51),(2,-84),(64,-55),(-13,33))[j%4]
   u=rng.random()
   cx,cy=P(toe[0]*u+rng.normal(0,10),toe[1]*u+rng.normal(0,8))
   disk(reg,cx,cy,max(1,size*rng.uniform(.003,.018)),(245,237,229) if j%3 else (208,188,176))
def puff(im,x,y,t,at,sz):
 u=(t-at)*2.35
 if 0<=u<=1:
  for i in range(19):
   w=(i*29%17)/17
   disk(im,x+sz*(i%2-.5)*(35+u*(25+w*113)),y-sz*(101-48*w)*u*(1-u),sz*(1-u)*(2+i%4),(250,247,246))
def father(t):
 if t<21.47:
  p=min(5,max(0,(t-19.29)*2.46));walk=gait(p,97)
  x=117+p*81;im=scene('field',.627+.16*p/5,.5,1.03)
  for i in range(6):
   if i>p:break
   tracks(im,109+i*81,993+16*(i%2),52,-83,flat=.49)
   puff(im,109+i*81,993,t,19.29+i/2.46,1)
  actor(im,'dad',x,986,.84,t,flip=True,tilt=-6+4*sin(2*pi*p),gaze=(-2,0),blinks=(20.16,),**walk)
 elif t<23.64:
  u=smooth(21.43,23.54,t)
  im=scene('den',.55,.56,1.16,1.4)
  actor(im,'dad',236,1090,1.24,t,flip=True,lean=-2+9*u,tilt=key(t,21.45,2,22.31,21,23.08,19,23.6,-4),blinks=(21.81,23.51),gaze=(-1,2),shift=26*u)
 elif t<25.14:
  im=scene('field',.74,.5,1.14,2)
  u=smooth(23.64,24.39,t)
  actor(im,'turn',451,1075,1.12,t,flip=True,tilt=key(t,23.64,-5,24.2,11,24.83,3),lean=2-3*u,blinks=(23.74,24.77),gaze=(2,0))
  actor(im,'kid',96,1123,.53,t,tilt=9+12*u,blinks=(24.5,))
 else:
  u=smooth(25.14,28.63,t)
  im=scene('den',.5,.52,1.1,3)
  tr=actor(im,'turn',411,1160,1.36+.13*u,t,flip=True,tilt=key(t,25,2,25.55,8,26.36,-5,26.85,6,27.66,-3,28.4,2),voice=talk(19,t,25.34,28.41),blinks=(26.68,28.41),gaze=(2,1))
  breath(im,*tr(292,128),t,26.47,-1)
 return flakes(im,t)
def stage(t):
 if t<12.4:return discovery(t)
 if t<19.28:return answer(t)
 if t<28.81:return father(t)
 return journey(t)
"""Walking contacts, balance and settling under the boughs."""
def journey(t):
 if t<31.20:
  # Phase counts alternating foot contacts; the camera moves with the shoulders.
  phase=min(6,max(0,(t-28.89)*2.76))
  x=110+phase*67
  im=scene('field',.266+.22*phase/6,.5,1.02)
  for i in range(7):
   if i>phase:break
   tracks(im,x-80*(phase-i)-14,1008+(i%2)*17,37,-83,.53)
   puff(im,x-80*(phase-i),1010,t,28.89+i/2.76,.78)
  mode=gait(phase,79)
  actor(im,'kid',x,1007,1.01,t,tilt=3*sin(phase*2*pi)+4,blinks=(29.67,30.91),gaze=(1,0),**mode)
  return flakes(im,t)
 if t<32.04:
  im=scene('field',.481,.495,1.13,2)
  q=smooth(31.21,31.96,t)
  actor(im,'front',412-45*q,1032,1.22,t,tilt=-7+19*q,lean=3*q,blinks=(31.37,),gaze=(-2,2),wing=-9*sin(q*pi))
  return flakes(im,t)
 if t<33:
  im=scene('field',.48,.5,1.08)
  for j in range(5):tracks(im,386-106*j,989+22*(j%2),42,-81,.55)
  actor(im,'kid',524,1001,1.04,t,flip=True,lean=-6,tilt=-13-13*smooth(32.04,32.59,t),gaze=(2,2),blinks=(32.27,))
  return flakes(im,t)
 if t<37.49:return looking(t)
 if t<43.29:return wobble(t)
 if t<46.65:
  k=smooth(43.3,46.4,t)
  im=scene('field',.34+.016*k,.511,1.06,2.2)
  mom=actor(im,'mom',206,1071,1.27-.22*k,t,lean=-6,tilt=key(t,43.29,-5,43.96,-14,44.85,-6,45.44,-12,46.54,-7),lift=3*sin(3*t),voice=talk(19,t,43.4,46.2),blinks=(44.78,46.46),gaze=(1,2))
  breath(im,*mom(490,123),t,44.78)
  actor(im,'kid',556,1114,.718,t,flip=True,lean=1+6*k,tilt=key(t,43.29,-3,43.97,9,44.5,19,45.92,23,46.28,11,46.57,17),gaze=(1,-2),blinks=(43.52,45.84))
  return flakes(im,t)
 return shelter(t)
def looking(t):
 # Look down. The lens passes over the first two impressions, then reveals a second trail.
 p=smooth(33.18,34.51,t)
 q=smooth(34.41,36.39,t)
 z=1.26-.58*q
 ox=411-208*q
 oy=651+303*p-92*q
 im=scene('path',.51+.085*q,.724-.026*p,3.19-1.05*q,.5)
 for i in range(-2,6):
  tracks(im,ox+(-59 if i%2 else 53)*z,oy-253*z*i,z*81,7*(-1)**i,.96)
  tracks(im,ox+(364+(-63 if i%2 else 61))*z,oy-385*z*i+59*z,z*129,9*(-1)**i,.99)
 Y,X=np.indices((H//4,W//4),dtype='f')
 focus=625+33*sin(t*5)
 alpha=np.clip(((Y*4-focus)/636)**2*.86+((X*4-360)/425)**2*.39-.15,0,1)
 alpha*=1-.64*q
 soft=cv.resize(cv.GaussianBlur(cv.resize(im,(W//3,H//3)),(13,13),2),(W,H))
 blend(im,soft,cv.resize(alpha*234,(W,H)))
 return flakes(im,t)
def wobble(t):
 # The forward ankle unfolds before the supporting foot leaves the snow.
 u=smooth(37.78,38.89,t);r=smooth(38.59,39.87,t)
 land=smooth(39.35,39.89,t)
 k=smooth(42.14,42.66,t)
 toe=67*r
 height=-51*sin(pi*u*.61)*(1-land)
 far=(toe,height,-17*sin(pi*r)+9*(1-land)*u)
 near=(k*62,-37*sin(k*pi),-14*sin(k*2*pi))
 move=key(t,37.48,0,37.8,-6,38.92,11,39.69,18,40.81,24,41.65,21,42.02,42,42.3,13,42.73,34,43.26,30)
 lean=key(t,37.48,-1,38.09,5,38.92,2,39.83,-5,41.52,-10,41.91,-18,42.24,9,42.6,-5,42.92,3,43.29,0)
 wing=key(t,37.48,0,38.78,-4,41.48,-3,41.85,-55,42.1,-21,42.36,-42,42.89,1,43.29,-2)
 bob=key(t,37.48,0,37.81,10,38.51,-9,39.84,9,41.6,4,42.07,19,42.43,-10,42.8,11,43.26,1)
 if 38.69<=t<40.62:
  im=scene('path',.49,.74,2.7,1.4)
  s=2.03;x=199;y=789
 else:
  d=smooth(40.6,41.48,t)
  im=scene('field',.46+.05*d,.5,1.09,1.1)
  x=272-15*d;y=1000;s=1.02-.09*d
 for i in range(-2,3):
  tracks(im,x+(156+207*i)*s,y+(-16-15*(i%2))*s,78*s,-82,.55,.9)
 for i in range(3):
  tracks(im,x-(23+i*97)*s,y+(i%2)*21*s,40*s,-91,.56,.85)
 actor(im,'kid',x,y,s,t,tilt=key(t,37.45,-20,38.55,-10,39.71,-15,41.31,-1,41.96,8,42.32,-9,42.75,8,43.26,1),feet=[far,near],lean=lean,wing=wing,shift=move,bob=bob,gaze=(1,2),blinks=(37.76,39.98,41.96,42.69))
 puff(im,x+156*s,y-15*s,t,39.79,s)
 puff(im,x+51*s,y,t,42.54,s)
 return flakes(im,t)
def shelter(t):
 if t<49.96:
  q=smooth(46.65,49.95,t)
  im=scene('den',.53-.05*q,.41-.185*q,1.28+q*1.02)
  # Several flakes settle against a projecting spray of needles.
  drift(im,t)
  for i in range(3):
   x=125+i*199+27*sin(t*1.85+i)
   u=smooth(46.6+.36*i,48.45+.36*i,t)
   y=-52+(345+42*i)*u
   crystal(im,x,y,14+6*i,u*98,1-smooth(48.36+.36*i,48.62+.36*i,t))
   puff(im,x,y,t,48.43+.36*i,.61)
  return im
 if t<51.68:
  k=smooth(49.96,51.7,t)
  im=scene('den',.753+.03*k,.757,2.18+.64*k)
  # Only a few drifting motes reach the dry leaves.
  for i in range(12):
   disk(im,(i*211+36*sin(t+i))%720,((t-50)*93+i*255)%1260,1+i%3,(241,240,241))
  return im
 q=smooth(51.73,54,t);p=smooth(53,56.6,t)
 im=scene('den',.5,.50+.066*p,1+.23*p)
 # Quiet behind the canopy: flakes are visible only through the opening.
 clone=drift(im.copy(),t)
 m=np.zeros((H,W),np.uint8);arc(m,417,451,198,144,255)
 blend(im,clone,cv.resize(cv.GaussianBlur(cv.resize(m,(180,320)),(17,17),4),(W,H)))
 actor(im,'mom',162-46*p,953+89*p,.785+.17*p,t,lean=-5*q,tilt=-11*q+3*sin(2*t),gaze=(1,2),blinks=(52.32,54.5,55.99))
 actor(im,'dad',556+65*p,960+75*p,.81+.19*p,t,lean=4*q,tilt=12*q+3*sin(t*2.6),gaze=(-1,2),blinks=(52.84,55.55))
 if t<53.27:
  ph=min(5,max(0,(t-51.79)*3.39))
  x=96+ph*52
  actor(im,'kid',x,1140-65*q,.66-.08*q,t,tilt=11+3*sin(ph*pi),**gait(ph,82))
 else:
  rest=smooth(53.72,54.38,t)
  tilt=key(t,53.26,-9,53.73,5,54.2,1,54.94,-9,55.59,-6,56.58,0)
  k=actor(im,'front',358,1068+35*p,.602+.1*p,t,tilt=tilt,bob=12*rest,wing=-14*(1-rest),blinks=(53.63,55.14,56.17),gaze=(-1,-1))
 return im
