from paint import *
gold=(121,205,248)
def star(im,x,y,r,c):
 fill(im,[(x+r*(1 if i%2==0 else .29)*cos(i*pi/4),y+r*(1 if i%2==0 else .29)*sin(i*pi/4)) for i in range(8)],c)
@lru_cache(None)
def cover():

 rng=np.random.default_rng(101)
 h,w=1320,900
 y,x=np.indices((h,w),np.float32)
 nap=rng.normal(0,5,(h,w))+4*np.sin(x*2.7)+3*np.sin(y*1.9)+24*np.exp(-((x-112)/20)**2)-23*np.exp(-((x-80)/10)**2)-15*((x-390)/510)**2
 im=np.clip(np.array([39,52,128])+nap[:,:,None],1,255).astype('uint8')
 for l,r in [(132,4),(146,2)]:
  cv.rectangle(im,(l,l-68),(w-l+64,h-l+68),gold,r,cv.LINE_AA)
 for x in [38,63,99]:
  line(im,[(x,0),(x,h)],gold,2)
 for x in [180,781]:
  for y in [120,1200]:
   star(im,x,y,24,gold)
   arc(im,x,y,28,28,gold,2)
   for k in range(3):
    s=(1 if x<400 else -1)
    d=(1 if y<600 else -1)
    arc(im,x+s*42,y+d*45,67+9*k,67+9*k,gold,2,0,180 if s==1 and d==1 else (0 if s==-1 and d==-1 else 270 if s==-1 else 90),270 if s==1 and d==1 else (90 if s==-1 and d==-1 else 360 if s==-1 else 180))
 disk(im,475,224,51,gold);disk(im,496,206,47,(39,52,128))
 for x,y,r in [(554,200,16),(384,221,9),(525,261,10),(300,240,12),(662,217,12)]:star(im,x,y,r,gold)
 pil=Image.fromarray(im[:,:,::-1]);d=ImageDraw.Draw(pil)
 for i,c in enumerate('森林居民'):
  for off,col in [(4,'#25391d'),(0,'#ffe6a1')]:
   d.text((282+132*i,367+off),c,font=font(111,True),anchor='mm',fill=col)
 d.text((480,1138),'红羽毛照够了吗？',font=font(53,True),anchor='mm',fill='#f3d48c')
 im=np.asarray(pil)[:,:,::-1].copy()
 crop=cv.resize(art('01')[341:1191,0:941],(640,576))
 m=np.zeros((h,w),np.uint8);arc(m,481,757,292,277,255)
 im[469:1045,161:801][m[469:1045,161:801]>0]=crop[m[469:1045,161:801]>0]
 for j in (0,8,24):arc(im,481,757,292+j,277+j,gold,3 if j!=8 else 7)
 for i in range(72):
  t=pi*i/36
  disk(im,481+308*cos(t),757+293*sin(t),3,gold)
 for x in (214,747):
  line(im,[(x-29,1136),(x+29,1136)],gold,3);star(im,x,1136,13,gold)
 return im
@lru_cache(None)
def desk():
 y,x=np.indices((1400,1400),np.float32)
 rng=np.random.default_rng(4)
 q=y+.14*x+7*np.sin(y*.025+x*.008)+4*np.sin(x*.015)
 g=np.sin(q*.44)*3+np.sin(q*.89)*2+np.sin(q*.12)*4+np.sin(q*.045)*3+rng.normal(0,3,y.shape)
 g+=cv.resize(rng.normal(0,7,(850,12)),y.shape,interpolation=cv.INTER_CUBIC)
 g-=38*np.exp(-((y%144)/1.4)**2)
 g+=58*np.exp(-((x-y*.53-245)/178)**2)-48*((x-650)**2+(y-720)**2)/510**2
 return np.clip(np.array([51,84,125])+g[:,:,None]*[.63,.93,1.19],3,255).astype('uint8')
@lru_cache(None)
def paper():
 x=np.linspace(0,1,450)
 a=1-.28*np.exp(-x*18)+.028*np.sin(6*x)
 im=np.clip(np.array([188,223,248])*a[None,:,None]+np.random.default_rng(3).normal(0,3,(650,450,1)),0,255).astype('uint8')
 cv.rectangle(im,(21,24),(428,625),(124,176,207),2)
 for i in (56,388):
  for j in (56,594):star(im,i,j,16,(102,156,187))
 return im
@lru_cache(None)
def tree(num):
 im=np.zeros((800,510,3),np.uint8)
 rng=np.random.default_rng(73+num)
 col=[(64,137,189),(44,107,190),(59,106,99),(38,123,211)][num]
 clusters=[(238,166,130),(150,304,129),(341,263,119),(327,399,123),(150,441,117)]
 for x,y,r in clusters:
  for i in range(76):
   a=rng.uniform(0,2*pi);l=r*rng.random()**.5
   c=tuple(float(b) for b in np.array(col)*rng.uniform(.76,1.23))
   disk(im,x+l*cos(a),y+l*sin(a),rng.uniform(13,44),c)
 for i in range(1300):
  x,y=rng.integers(0,510),rng.integers(0,600)
  if im[y,x,0]:arc(im,x,y,3,7,gold if i%3==2 else (49,90,141),-1,rng.uniform(-50,50))
 for i,(x,y,r) in enumerate(clusters):
  line(im,bez((257,731),(237,359),(245,400),[x,y]),(31,53,84),14)
  line(im,bez((258,668),(265,555),(x,458),[x,y]),(37,62,99),6)
 fill(im,[(183,798),(228,735),(249,340),(276,673),(301,780),(362,798)],(42,65,100))
 for i in range(65):
  x=rng.integers(32,470);y=rng.integers(717,815)
  disk(im,x,y,rng.integers(15,56),(48,89+int(i%4)*10,112))
 for x,y in [(193,707),(119,729),(337,732)]:
  line(im,[(x,y),(x-5,y+47)],(162,207,237),13)
  arc(im,x,y,35,30,(43,83,185),-1,0,180,360)
  disk(im,x-4,y-17,4,(211,239,247))
 m=cv.dilate((im[:,:,1]>0).astype(np.uint8)*255,np.ones((13,13),np.uint8))
 im[im[:,:,1]==0]=(182,224,250)
 im=np.clip(im.astype(float)+rng.normal(0,6,(800,510,1)),0,255).astype(np.uint8)
 return im,cv.GaussianBlur(m,(3,3),.9)
def openbook(t,nm="01"):
 # Perspective camera in desk coordinates. Each board and leaf has a separate hinge.
 k=smooth(.62,2.58,t);u=smooth(2.19,4.4,t)
 F=1070.*W/720
 elev=radians(62-16*k-46*u)
 az=radians(13-23*k+10*u)
 center=np.array([1.47*(1-k),.68*u,.15+3.071*u])
 dist=6.81+4.10*k-5.955*u
 right=np.array([cos(az),sin(az),0])
 forward=np.array([-cos(elev)*sin(az),cos(elev)*cos(az),-sin(elev)])
 up=np.cross(right,forward)
 def project(p):
  v=np.array(p)-center;z=dist+v@forward
  return np.array([W*.5+F*(v@right)/z,H*.5-F*(v@up)/z]).T.astype('f')
 out=np.zeros((H,W,3),np.uint8)
 def draw(pts,texture,alpha=None,br=1):
  p=project(pts)
  if type(texture)==tuple:
   fill(out,p,texture);return
  h,w=texture.shape[:2]
  x,y,a,b=cv.boundingRect(p);x1=min(W,x+a+1);y1=min(H,y+b+1);x=max(0,x);y=max(0,y)
  if x>=x1 or y>=y1:return
  reg=out[y:y1,x:x1]
  q=(p-[x,y]).astype('f')
  mm=cv.getPerspectiveTransform(np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]]),q)
  size=reg.shape[1::-1]
  pix=cv.warpPerspective(texture,mm,size,flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  if br!=1:pix=cv.convertScaleAbs(pix,alpha=br)
  if alpha is None:
   m=np.zeros(reg.shape[:2],np.uint8);fill(m,q,255)
   cv.copyTo(pix,m,reg)
  else:blend(reg,pix,cv.warpPerspective(alpha,mm,size))
 def slab(x,y,z,L=2.2):
  return [(x,L,z),(y,L,z),(y,-L,z),(x,-L,z)]
 if u<.9999:
  # Intersect each camera ray with the table, clipping beyond the tabletop.
  yy,xx=np.indices((H//2,W//2),np.float32)
  yy=(H*.5-2*yy)/F;xx=(2*xx-W*.5)/F
  eye=center-dist*forward
  length=(eye[2]+.1)/np.maximum(.005,-float(forward[2])-yy*float(up[2]))
  X=eye[0]+length*(xx*right[0]+yy*up[0]+forward[0])
  Y=eye[1]+length*(xx*right[1]+yy*up[1]+forward[1])
  bg=cv.remap(desk(),(700+64*X).astype('f'),(700-64*Y).astype('f'),cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
  z=1
  if z:
   fog=cv.resize(cv.GaussianBlur(cv.resize(art(nm)[:660],(48,64)),(15,15),6),(W//2,H//2))
   blend(bg,fog,255*np.maximum(np.clip((Y-4)*.21,0,1),np.clip((Y-1)*.37,0,1)*smooth(2.67,3.65,t)))
  out=cv.resize(bg,(W,H),interpolation=cv.INTER_CUBIC)
  for i in range(2):
   m=np.zeros((H,W),np.uint8)
   fill(m,project(slab(-2.95*k+.1,3.17,-.135,2.33)),180 if i==0 else 85)
   m=cv.GaussianBlur(cv.resize(m,(180,320)),(0,0),2+i*5)
   out=cv.multiply(out,cv.cvtColor(255-cv.resize(m,(W,H)),cv.COLOR_GRAY2BGR),scale=1/255)
  def edge(a,b,color):
   for i,j in [(1,2),(2,3),(3,0)]:draw([a[i],a[j],b[j],b[i]],color)
  edge(slab(0,3,-.1),slab(0,3,0),(28,33,81))
  draw(slab(0,3,0),(43,51,121))
  for j in range(9):
   z=j*.025
   edge(slab(0,2.919,z,2.105),slab(0,2.919,z+.025,2.105),(110+6*(j%3),154+6*(j%3),193+5*(j%3)))
  draw(slab(0,2.92,.225,2.11),paper(),br=.8+.20*k)
  order=sorted(range(6),key=lambda j:abs(smooth(.69+.145*j,2.24+.129*j,t)-.5),reverse=True)
  if t<1.47:order=list(reversed(range(6)))
  for j in order:
   a=pi*smooth(.69+.145*j,2.24+.129*j,t);b=2.2 if j==0 else 2.108
   L=3 if j==0 else 2.923
   x=L*cos(a);z=.244+L*sin(a)+.014*(5-j)*cos(a)
   top=[(0,b,.25),(x,b,z),(x,-b,z),(0,-b,.25)]
   if not j:
    low=np.array(top)+[.089*sin(a),0,-.092*cos(a)]
    edge(low,top,(31,41,92))
   if j==0 and a<pi/2-.06:draw(top,cover(),br=.96+.04*cos(a))
   else:draw(top,paper(),br=.84+.15*abs(cos(a)))
 if t>2.56:
  a=smooth(2.56,3.59,t)
  for x,y,h,w,n,dt in [(-2.03,.94,3.18,2.05,2,0),(2.03,.95,3.54,2.22,3,.08),(0,.68,5.95,3.35,-1,.13),(-1.87,-.58,3.7,2.38,0,.26),(1.96,-.61,3.44,2.23,1,.35),(-2.29,-1.72,1.68,1.55,2,.44),(2.05,-1.63,1.99,1.41,0,.52)]:
   b=smooth(2.56+dt,3.46+dt,t)
   if b<.001:continue
   if n==-1:
    # Unfold the painted center spread as the camera approaches.
    ht=h*b*(.62+.38*smooth(3.38,4.21,t))
    z0=.242;yb=y+.46*(1-b)
    tex=art(nm);q=ht/h
    if q<.999:
     tex=tex[round((1-q)*830):round(830+842*q)]
    mask=None
   else:
    x+=copysign(.73*smooth(3.67,4.35,t),x)
    ht=h*sin(b*pi/2);z0=.24;yb=y+1.07*cos(b*pi/2)
    tex,mask=tree(n)
    shadow=np.zeros((H,W),np.uint8)
    fill(shadow,project([(x-w*.39,y,.24),(x+w*.27,y,.24),(x+w*.45,y-.45,.24),(x-w*.13,y-.48,.24)]),85)
    shadow=cv.resize(cv.GaussianBlur(cv.resize(shadow,(180,320)),(19,19),3),(W,H))
    out=cv.multiply(out,cv.cvtColor(255-shadow,cv.COLOR_GRAY2BGR),scale=1/255)
   draw([(x-w/2,yb,z0+ht),(x+w/2,yb,z0+ht),(x+w/2,y,z0),(x-w/2,y,z0)],tex,mask,.89+.11*b)
 mix=smooth(4.32,4.4,t)
 if mix:out=cv.addWeighted(out,1-mix,view(art(nm),470.5,266,941),mix,0)
 return out
