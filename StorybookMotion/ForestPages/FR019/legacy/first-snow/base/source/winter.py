from paint import *
@lru_cache(None)
def flake():
 mask=np.zeros((232,232),np.uint8)
 for j in range(6):
  a=j*pi/3;d=np.array([cos(a),sin(a)])
  def ptf(l,w=0):return np.array([116,116])+d*l+np.array([-d[1],d[0]])*w
  line(mask,[ptf(0),ptf(104)],255,6)
  for s in (-1,1):
   line(mask,[ptf(0),ptf(28,s*16),ptf(22,0)],255,4)
   for l,w in [(35,22),(57,26),(79,15)]:
    line(mask,[ptf(l),ptf(l+w*.92,w*s)],255,5)
    disk(mask,*ptf(l+w*.92,w*s),3,255)
  disk(mask,*ptf(104),4,255)
 return mask
def crystal(im,x,y,r,a=0,opacity=1):
 if r<=0 or opacity<.01:return
 m=cv.getRotationMatrix2D((116,116),a,r/106)
 x0=max(0,int(x-1.3*r));y0=max(0,int(y-1.3*r))
 region=im[y0:max(0,int(y+1.3*r)),x0:max(0,int(x+1.3*r))]
 if not region.size:return
 m[:,2]+=[x-x0-116,y-y0-116]
 k=cv.warpAffine(flake(),m,region.shape[1::-1])
 shadow=cv.dilate(k,np.ones((5,5),np.uint8))
 blend(region,np.full_like(region,(165,125,88)),shadow*.58*opacity)
 blend(region,np.full_like(region,(255,255,254)),k*opacity)
def drop(im,x,y,r):
 if r<2:return
 x,y=pt(x,y);r=int(r)
 u=im.copy()
 arc(u,x,y,r,r*.95,(180,147,109))
 arc(u,x,y+1,.8*r,.8*r,(233,217,190))
 arc(u,x-1,y,r*.78,r*.78,(250,242,227),max(1,int(.19*r)),0,20,133)
 arc(u,x,y,r,r*.94,(246,235,223),2,0,175,320)
 cv.addWeighted(im,.35,u,.65,0,im)
 disk(im,x-r*.34,y-r*.49,.22*r,(255,255,255));disk(im,x+.31*r,y+.36*r,.105*r,(250,255,255))
@lru_cache(None)
def flakes():
 rng=np.random.default_rng(345)
 return [(rng.uniform(0,W+320),rng.uniform(0,H+100),rng.uniform(0,6),rng.uniform(.63,1.2),z) for z,n in [(1,84),(2,29),(4,9)] for _ in range(n)]
def drift(im,t):
 for x,y,phase,s,z in flakes():
  X=(x+t*(z*11+4)+sin(phase+1.4*t)*z*9)%(W+320)-160
  Y=(y+t*(z*45+10)*s+6*sin(phase+t))%(H+100)-50
  if X<-36 or X>W+36:continue
  r=s*z**1.56*1.9
  if z==1:
   disk(im,X,Y,r,(247,246,245));continue
  n=round(r*2.3);x0=max(0,round(X)-n);y0=max(0,round(Y)-n)
  reg=im[y0:max(0,round(Y)+n),x0:max(0,round(X)+n)]
  if not reg.size:continue
  v,u=np.indices(reg.shape[:2],np.float32)
  m=np.exp(-((u+x0-X)**2+(v+y0-Y)**2)/(r*r))
  blend(reg,np.full_like(reg,(255,253,250)),m*(202 if z==2 else 113))
 return im
@lru_cache(None)
def clearing():
 im=art('snow')[:715,422:824]
 im=cv.resize(im,(W,H))
 im=cv.GaussianBlur(im,(81,81),22)
 rng=np.random.default_rng(7)
 for i in range(37):
  x,y=rng.uniform(0,W),rng.uniform(0,H);o=im.copy()
  disk(o,x,y,rng.uniform(8,64),(246,238,224))
  cv.addWeighted(o,.13,im,.87,0,im)
 im=cv.GaussianBlur(im,(21,21),4)
 for i in range(22):
  x=rng.uniform(-170,W+200);h=rng.uniform(220,650)
  line(im,bez((x,1320),(x-10,1180),(x+60,1310-h),(x+rng.uniform(-275,275),1290-h)),(93,135,147),rng.integers(5,23).item())
 return cv.GaussianBlur(im,(73,73),17)
@lru_cache(None)
def grain():
 r=np.random.default_rng(99)
 return (r.normal(0,2.25,(H,W))+cv.resize(r.normal(0,3.2,(120,75)),(W,H)))[:,:,None].astype('f')
def blade(t):
 im=clearing().copy()
 u=t-9.5
 bend=(34*(1-exp(-3.4*u)*cos(10*u)) if u>0 else 0)+4*sin(t*2.9)
 # A continuous quadratic arc, with a rigid base and a flexible tip.
 def path(h):
  q=np.linspace(0,1,281)
  x=-105+811*q
  y=1180-1410*q+860*q*q+bend*q**1.95+h*(1-q**2.5)
  return np.stack([x,y],1)
 def band(a,b,c):
  fill(im,np.vstack((path(a),path(b)[::-1])),c)
 band(0,128,(54,78,88));band(0,118,(67,106,112));band(0,84,(76,130,131));band(0,41,(113,156,160))
 band(0,15,(166,196,203));band(48,54,(143,184,196))
 rng=np.random.default_rng(9)
 for j in range(40):
  pos=rng.uniform(0,115);a=int(rng.uniform(0,240));n=int(rng.uniform(8,76))
  c=tuple(int(x) for x in rng.uniform(.85,1.1)*np.array([87,139,149]))
  line(im,path(pos)[a:a+n],c,1)
 p=path(0)
 for j in range(155):
  x,y=p[rng.integers(0,275)];r=rng.uniform(.1,2.7)
  disk(im,x,y+r,r,(224,227,214))
 for i,r in [(56,13),(103,9),(122,5),(254,4)]:
  x,y=p[i];drop(im,x,y-r+2,r)
 im=np.clip(im+grain()*1.65,0,255).astype(np.uint8)
 x,y=p[194];s=min(1,(t-8.04)/1.46)
 x+=(-220+86*sin(s*7))*(1-s);y-=78+(1-s)*590
 crystal(im,x,y,82,52+105*s+3*exp(-4*max(0,u))*sin(13*max(0,u)))
 return drift(im,t)
