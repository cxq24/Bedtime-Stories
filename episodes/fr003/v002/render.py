"""FR003 v002. Frame-accurate layered picture book, at 25fps, from locked raster assets."""
from PIL import Image,ImageDraw,ImageFilter,ImageFont,ImageOps
from pathlib import Path
import math,sys,os,subprocess,json,argparse,bisect
import numpy as np
import cv2
P=Path(__file__).resolve().parent; A=P/'assets'; ROOT=P.parents[2]; W,H=540,960; FPS=25
T=json.loads((P/'audio/timeline.json').read_text()); U=T['units']; N=round(T['duration_s']*FPS)
def unit(i):return U[i-1]['start_s']
def beat(i,word,after=0,occ=0):
 u=U[i-1]; pool=[]; words=''
 for b in u['boundaries']:
  text=''.join(c for c in b['text'] if '\u4e00'<=c<='\u9fff')
  if not text:continue
  words+=text
  pool.extend(u['start_s']-u['trim_start_s']+b['offset']/1e7+b['duration']/1e7*j/len(text) for j in range(len(text)))
 offset=-1
 for j in range(occ+1):
  offset=words.find(word,offset+1)
  if offset<0:raise ValueError((i,word,words))
 return pool[offset]+after
def clip(x):return min(1.,max(0.,x))
def lerp(a,b,v):return a+(b-a)*v
def smooth(v):v=clip(v); return v*v*(3-2*v)
def e(t,a,b):return smooth((t-a)/(b-a))
def bump(t,a,c,b):return e(t,a,c)*(1-e(t,c,b))
def key(t,ks): 
 if t<=ks[0][0]:return ks[0][1]
 for (a,x),(b,y) in zip(ks,ks[1:]):
  if t<b:return lerp(x,y,e(t,a,b))
 return ks[-1][1]
calls=[
 (0,1,4,'让路','path','S01', '乌鸦落到矮树桩、昂胸；栗栗挪篮、解释'),
 (unit(5)-.12,5,5,'挑豆与飞往第二桩','path','S02','皮皮手接触筛，先滚掉一颗；小乌鸦展翼飞至桶桩'),
 (unit(6)-.10,6,10,'敲木桶','stump','S03','倒扣桶；两次短啄回弹、一次强啄；桶先歪后滚'),
 (beat(10,'滚')-.13,10,12,'滚坡撞篮','slope','S04','看清桶沿前进、扑上高枝、扶筛、撞篮翻倒及三豆散落'),
 (unit(13)-.13,13,15,'惊后对话','bough','S05','桶在坡底不动；从高枝和地面听说者各自回应'),
 (unit(16)-.12,16,18,'落地看篮','gather','S06','乌鸦从高处落地，看倾覆的篮，栗栗告知草里有几颗'),
 (unit(19)-.12,19,19,'找回三颗','search','S07','乌鸦跳矮枝、指卷叶和石缝；兔和刺猬伸爪拾回'),
 (unit(20)-.12,20,24,'灰灰扶桶','repair','S08','灰灰到场扶桶，小乌鸦坦白后伸翼，两人接触同桶并推稳'),
 (unit(25)-.12,25,29,'空碟交接','end','S09','栗栗递空碟，乌鸦接住后收翼，末尾轻啄拾豆后留静'),
]
starts=[x[0] for x in calls]
def shot(t):return calls[bisect.bisect_right(starts,t)-1]
def active(t):
 j=bisect.bisect_right([z['start_s']-.09 for z in U],t)-1
 return U[j] if j>=0 and t<U[j]['end_s']+.015 else None
cut={
 'land':beat(2,'落'), 'puff':beat(2,'挺'), 'basket_nudge':beat(2,'挪'),
 'first_bean':beat(5,'滚'), 'fly':beat(5,'飞'), 'peck_1':beat(7,'啄了啄',.21),
 'peck_2':beat(8,'啄',.10),'look':beat(8,'看'),'ears':beat(8,'竖起'),
 'peck_3':beat(10,'敲',.13),'tilt':beat(10,'歪'),'roll':beat(10,'滚'),
 'flight':beat(11,'扑棱'),'high_branch':beat(11,'高枝',.25),'sieve_hold':beat(11,'扶',.16),
 'impact':beat(11,'碰倒',.04),'scatter':beat(11,'豆子',.08),'barrel_stop':beat(12,'停住',.28),
 'return':beat(16,'落',.35),'lower_branch':beat(19,'跳上矮枝',.39),
 'leaf_found':beat(19,'卷叶',.21),'rock_found':beat(19,'缝',.12),'pick':beat(19,'捡',.08),
 'raise':beat(20,'起',.14),'help':beat(24,'扶',.13),'push':beat(24,'推回',.13),
 'offer':beat(25,'递给',.25),'transfer':beat(27,'接住',.15),'fold':beat(27,'收好',.12),'light_peck':beat(28,'啄',.05),
}
for i,k in enumerate(['peck_1','peck_2','peck_3']):assert cut[k]<cut['tilt']
S={}
def load(name):
 if name not in S:
  p=A/(('crow' if name=='crow_flight' else name)+'.png'); im=Image.open(p).convert('RGBA')
  # Remove a very thin warm-paper fringe only near sprite boundaries.
  if name in ('pipi','lili','huihui','crow','crow_front','crow_flight'):
   a=np.array(im); al=a[:,:,3]; er=cv2.erode(al,np.ones((5,5),np.uint8)); paper=(a[:,:,0]>207)&(a[:,:,1]>178)&(a[:,:,2]>125)&((a[:,:,0].astype(int)-a[:,:,2].astype(int))<83)
   al=np.where(paper & (er<180),np.minimum(al,er),al).astype(np.uint8)
   if name.startswith('crow'):
    cream=(a[:,:,0]>168)&(a[:,:,1]>146)&(a[:,:,2]>110)&((a[:,:,0].astype(int)-a[:,:,2].astype(int))>20)&((a[:,:,0].astype(int)-a[:,:,2].astype(int))<92)
    num, lab, stats, _=cv2.connectedComponentsWithStats(np.uint8(cream & (al>0)))
    for i in range(1,num):
     if stats[i,cv2.CC_STAT_AREA]>26: al[lab==i]=0
   if name=='crow_flight':
    blank=np.zeros(al.shape,np.uint8)
    cv2.fillPoly(blank,[np.array([(78,77),(100,85),(95,111),(82,123),(57,136),(30,143),(18,147),(26,132),(35,120),(46,102),(62,89)],np.int32)],255)
    a[:,:,:3]=cv2.inpaint(np.ascontiguousarray(a[:,:,:3]),np.uint8((blank>0)&(al>0))*255,6,cv2.INPAINT_TELEA)
   a[:,:,3]=al; im=Image.fromarray(a)
  S[name]=im
 return S[name]
def stage(t):
 v=shot(t)[4]
 # layout in plate pixels. Actor tuple: x, foot y, full height, flip, lean, articulation mode.
 R={}
 def a(k,x,y,h,flip=False,rot=0,m='rest'):R[k]=(x,y,h,flip,rot,m)
 if v=='path':
  x=153;y=594; h=198
  a('crow',x,y-(17 if t<cut['land'] else 0)+10*bump(t,cut['land']-.03,cut['land']+.15,cut['land']+.42),h,False,-7*bump(t,cut['puff']-.3,cut['puff']+.12,cut['puff']+1.2),'rest')
  a('lili',391+9*e(t,cut['basket_nudge']-.4,cut['basket_nudge']+.75),697,198,False,5*bump(t,cut['basket_nudge']-.7,cut['basket_nudge'],cut['basket_nudge']+1),'nudge')
  if t>=calls[1][0]:
   a('pipi',195,741,204,False,-10*bump(t,beat(5,'挑')-.6,beat(5,'挑')+.1,beat(5,'豆子')+.75),'sieve')
   f=e(t,cut['fly']-.23,cut['fly']+1.0)
   a('crow',343-201*f,600-78*math.sin(math.pi*f)-17*f,173,True,9-15*f,'fly' if 0<f<1 else 'rest')
 elif v=='stump':
  p=max(bump(t,cut[k]-.43,cut[k],cut[k]+.24) for k in ('peck_1','peck_2','peck_3'))
  a('crow',140+33*p,631,206,False,-20*p,'peck')
  if t>=cut['look']-.22:
   a('lili',474,753,132,False,-9*bump(t,cut['look']-.2,cut['look']+.2,cut['look']+1.1))
   a('pipi',372,751,133,False,7*bump(t,cut['ears']-.2,cut['ears']+.16,cut['ears']+1.4),'alert')
 elif v in ('slope','bough'):
  f=e(t,cut['flight']-.28,cut['high_branch']+.02)
  a('crow',lerp(157,359,f),lerp(625,498,f)-65*math.sin(math.pi*f),155 if v=='slope' else 164,False,-19*math.sin(math.pi*f),'fly' if 0<f<1 else 'rest')
  a('pipi',175,743,189,False,-11*bump(t,cut['sieve_hold']-.55,cut['sieve_hold']+.23,cut['sieve_hold']+1.3),'hold')
  a('lili',411,713,180,False,12*bump(t,cut['impact']-.18,cut['impact']+.24,cut['impact']+1.05),'startle')
 elif v in ('gather','search'):
  f=e(t,cut['return']-.36,cut['return']+.35)
  h=e(t,cut['lower_branch']-.42,cut['lower_branch']+.23) if v=='search' else 0
  a('crow',lerp(361,285,f)-15*h,lerp(498,712,f)-158*h-20*math.sin(math.pi*f)-56*math.sin(math.pi*h),170,False,-14*bump(t,beat(16,'看看')-.2,beat(16,'看看')+.25,beat(16,'篮子')+.45),'fly' if 0<f<1 or 0<h<1 else 'point' if v=='search' else 'rest')
  a('pipi',161+26*e(t,cut['pick']-2,cut['pick']),770,199,False,-19*bump(t,cut['pick']-1,cut['pick'],cut['pick']+.6),'collect' if v=='search' else 'rest')
  a('lili',414-19*e(t,cut['pick']-2,cut['pick']),746,193,False,17*bump(t,cut['pick']-.6,cut['pick']+.22,cut['pick']+.76),'collect' if v=='search' else 'rest')
 elif v=='repair':
  f=e(t,beat(20,'过来')-.45,cut['raise']); p=e(t,cut['push']-.25,cut['push']+.72)
  a('huihui',lerp(535,390,f)-38*p,750,218,False,lerp(-4,14,bump(t,cut['raise']-.43,cut['raise'],cut['raise']+1.12)),'barrel')
  a('crow',220+23*e(t,cut['help']-.65,cut['help'])-28*p,747,188,False,-12*bump(t,unit(22)-.15,unit(22)+.7,U[21]['end_s']+.45),'push' if t>=cut['help']-.4 else 'rest')
 else:
  f=e(t,beat(25,'坐')-.45,beat(25,'坐')+.36)
  a('pipi',139,752,209-17*f,False,-7*bump(t,cut['light_peck']+.05,cut['light_peck']+.3,cut['light_peck']+.85),'listen')
  a('lili',386,762,206-12*f,False,9*bump(t,cut['offer']-.45,cut['offer']+.22,cut['transfer']+.34),'offer')
  a('crow',266,743,181-9*f,False,-19*bump(t,cut['light_peck']-.35,cut['light_peck'],cut['light_peck']+.38),'take')
 return R
alias={'young_crow':'crow','lili':'lili','pipi':'pipi','huihui':'huihui'}
def head(t,role):
 x,y,h,f,r,m=stage(t)[alias[role]]
 return (round(2*(x + ((18 if not f else -18) if role=='young_crow' else 0))),round(2*(y-h-4)))
def roll(t):
 # World positions center of barrel; first segment includes the lip of the stump.
 z=cut
 return key(t,[(z['tilt'],(270)),(z['roll'],277),(unit(11)+.15,324),(z['impact'],411),(z['barrel_stop'],467)]),key(t,[(z['tilt'],548),(z['roll'],588),(unit(11)+.15,651),(z['impact'],729),(z['barrel_stop'],783)])
def sprite(im,name,x,y,h,angle=0,flip=False,pc=(.5,1),mult=1.):
 src=load(name); k=h/src.height
 w=max(1,round(src.width*k)); h=max(1,round(h))
 zz=src.resize((w,h),Image.Resampling.LANCZOS)
 if flip:zz=ImageOps.mirror(zz)
 if mult!=1:zz.putalpha(zz.getchannel('A').point(lambda a: round(a*mult)))
 # Pad for an exact transform about the specified pixel pivot; avoid rotating premultiplied alpha twice.
 if abs(angle)>.05:
  cx,cy=round(w*pc[0]),round(h*pc[1])
  xx,yy=max(cx,w-cx),max(cy,h-cy)
  bb=Image.new('RGBA',(2*xx+8,2*yy+8)); bb.alpha_composite(zz,(xx+4-cx,yy+4-cy))
  bb=bb.rotate(angle,Image.Resampling.BICUBIC)
  im.alpha_composite(bb,(round(x)-xx-4,round(y)-yy-4))
 else:im.alpha_composite(zz,(round(x-w*pc[0]),round(y-h*pc[1])))
def shadow(im,x,y,r,o=1):
 # A lightweight reusable diffuse contact shadow, pasted behind each sprite.
 key=('shadow',round(r))
 if key not in S:
  w=max(3,int(r*2));h=max(3,int(r*.66))
  layer=Image.new('RGBA',(w+16,h+16));d=ImageDraw.Draw(layer);d.ellipse((8,8,w+8,h+8),fill=(50,38,18,67))
  S[key]=layer.filter(ImageFilter.GaussianBlur(4))
 layer=S[key]
 if o!=1:
  layer=layer.copy();layer.putalpha(layer.getchannel('A').point(lambda a:round(a*o)))
 im.alpha_composite(layer,(round(x-layer.width/2),round(y-layer.height/2)))
def active_level(t,k):
 u=active(t); rid={'crow':'young_crow'}.get(k,k)
 if u is None or u['speaker_id']!=rid:return 0
 # Not phoneme alignments. Give each measured word one or more small, tapering mouth openings.
 level=0
 for b in u['boundaries']:
  s=u['start_s']-u['trim_start_s']+b['offset']/1e7; d=b['duration']/1e7
  if d<=0 or not s<=t<=s+d:continue
  level=max(level,math.sin(math.pi*(t-s)/d*max(1,len(b['text'])))**2)
 return level
def arm(im,k,x,y,h,goal,bodyangle=0):
 name=k+'_paw'; gx,gy=goal
 sx=x+(-1 if gx<x else 1)*h*.14;sy=y-h*.37
 d=math.hypot(gx-sx,gy-sy); hf=min(.36*h,max(.16*h,d+10))
 rot=math.degrees(math.atan2(-(gx-sx),gy-sy))
 sprite(im,name,gx,gy,hf,rot,False,(.54,.85))
def actor(im,t,k,st):
 x,y,h,f,r,m=st
 flight=m=='fly'; 
 breathe=.9*math.sin(t*2.5+len(k))
 y+=breathe
 if flight:
  # Rear wing attaches at shoulder; front wing occupies the original folded-wing
  # footprint and rotates around the same shoulder, with a one-frame phase lead.
  phi=(t*4.1)%1
  xoff=-h*.09 if not f else h*.09
  sprite(im,'wing',x+xoff,y-h*.4,h*.58,(-1 if f else 1)*(33+67*math.sin(2*math.pi*(phi-.13))),not f,(.72,.87))
 else:shadow(im,x,y-2,h*.40)
 sprite(im,'crow_flight' if flight and k=='crow' else k,x,y,h,r,f)
 if flight:
  sprite(im,'wing',x+xoff+4,y-h*.38,h*.58,(-1 if f else 1)*(8+76*math.sin(2*math.pi*phi)),f,(.73,.88))
 if k=='crow' and m in ('push','take','point'):
  if m=='push': v=bump(t,cut['help']-.51,cut['help'],cut['push']+1.35)
  elif m=='take':v=bump(t,cut['transfer']-.66,cut['transfer'],cut['fold']+.66)
  else:v=max(bump(t,cut['leaf_found']-.52,cut['leaf_found'],cut['leaf_found']+.65),bump(t,cut['rock_found']-.54,cut['rock_found'],cut['rock_found']+.75))
  if v>.05:sprite(im,'wing',x+4,y-h*.37,h*.46,70*v-18,True,(.76,.77),min(1.,v*2.7))
 if k=='lili' and m=='nudge':
  f0=bump(t,cut['basket_nudge']-.6,cut['basket_nudge']+.12,cut['basket_nudge']+.9)
  if f0>.04:arm(im,k,x,y,h,(x-30-24*f0,y-42-4*f0))
 if m=='offer':
  f0=bump(t,cut['offer']-.42,cut['offer']+.55,cut['transfer']+.43)
  if f0>.03:arm(im,k,x,y,h,(x-35-31*f0,y-49-8*f0))
 if m in ('hold','sieve','collect','barrel'):
  if m=='hold':lo,hi=cut['sieve_hold']-.49,cut['sieve_hold']+1.95; goal=(x+34,y-19)
  elif m=='sieve':lo,hi=beat(5,'挑')-.5,beat(5,'豆子')+1.4; goal=(x+38,y-17)
  elif m=='collect':lo,hi=cut['pick']-1.2,cut['pick']+.78;goal=(x+(38 if k=='pipi' else -37),y-2)
  else:lo,hi=cut['raise']-.52,cut['push']+.9;goal=(x-38,y-65)
  if lo<t<hi: arm(im,k,x,y,h,goal)
 # Lips synchronize with heard speaker only. Texture-scale strokes leave fur shape unchanged.
 l=active_level(t,k); d=ImageDraw.Draw(im)
 if k=='crow' and (l>.12 or m=='peck'):
  nx=x+h*(.305 if not f else -.305);ny=y-h*.72
  notch=1+3.7*l
  d.polygon([(nx-7,ny),(nx+6,ny+1),(nx+3,ny+notch),(nx-3,ny+notch*.66)],fill=(49,37,30,240))
  if l>.52:d.line((nx-3,ny+notch-1,nx+3,ny+notch-1),fill=(96,73,63,255),width=1)
 if k!='crow' and l>.20:
  nx=x;ny=y-h*(.594 if k=='pipi' else .574 if k=='lili' else .638)
  d.ellipse((nx-2.8,ny-1,nx+2.8,ny+1+3*l),fill=(96,64,49,245))
def bean(im,x,y,col=0,scale=1.):
 r=4*scale; d=ImageDraw.Draw(im)
 d.ellipse((x-r+1,y-r*.65+2,x+r+1,y+r*.64+2),fill=(87,68,36,95))
 d.ellipse((x-r,y-r*.64,x+r,y+r*.64),fill=['#806541','#ae6547','#a5a052'][col%3],outline='#725234',width=1)
 d.arc((x-r+1,y-r*.63+1,x+r-2,y+r*.46),190,280,fill='#d6af7d',width=1)
def props(im,t,v,front=False):
 z=cut
 if not front:
  if v=='path':
   sprite(im,'stump',153,647,77,-1)
  if v=='stump':
   sprite(im,'stump',245,697,109,-3)
  if v in ('slope','bough','gather'):
   shift=2*math.exp(-4*max(0,t-z['high_branch']))*math.sin(max(0,t-z['high_branch'])*16) if t>=z['high_branch'] else 0
   sprite(im,'bough',334,508+shift,51,-3,False,(.44,.70))
  if v=='search':
   sprite(im,'bough',242,579,43,3,False,(.43,.70))
  return
 # Screen-space state for each prop; use fixed sprites with no accidental duplication.
 if v in ('path','stump','slope','bough','gather','search','end'):
  if v=='path' and t<calls[1][0]:
   n=e(t,z['basket_nudge']-.30,z['basket_nudge']+.61); bx,by,ba=335-34*n,697+11*n,3
  elif v=='stump':bx,by,ba=438,766,0
  elif v=='end':bx,by,ba=442,819,0
  else:
   j=e(t,z['impact']-.04,z['impact']+.38);bx,by,ba=420+13*j,763+19*j,-93*j
   if v=='search':bx,by=465,763
  sprite(im,'basket',bx,by,91 if v!='stump' else 72,ba,False,(.5,.89))
 if (v=='path' and t>=calls[1][0]) or v in ('stump','slope','bough','gather','search','end'):
  sx,sy=(246,737) if v in ('slope','bough','gather','search') else (208,787) if v=='end' else (247,743) if v=='path' else (371,760)
  flick=3*bump(t,z['sieve_hold']-.17,z['sieve_hold']+.05,z['sieve_hold']+.51)
  sprite(im,'sieve',sx,sy,45 if v!='stump' else 31,flick,False,(.5,.55))
  if v=='slope' and z['sieve_hold']-.1<t<z['sieve_hold']+1.4: sprite(im,'pipi_paw',sx-34,sy-4,23,-23,False,(.60,.62))
  for i,(a,b) in enumerate([(-9,-1),(4,-5),(12,1),(-16,4),(2,4),(23,-2)]):bean(im,sx+a,sy+b,i,.7)
 if v=='stump':
  bb=e(t,z['tilt']-.22,z['roll']+.26)
  hit=max(bump(t,z[k],z[k]+.1,z[k]+.34) for k in ('peck_1','peck_2','peck_3'))
  sprite(im,'bucket_closed',257+22*bb,611+27*bb,123,-36*bb-1.6*hit,False,(.5,.96))
 if v in ('slope','bough','gather','search'):
  x,y=roll(t)
  theta=-432*clip((t-z['roll'])/(z['barrel_stop']-z['roll']))
  if v=='search': x,y=484,795
  shadow(im,x,y+33,40)
  sprite(im,'bucket_open',x,y,77,theta,False,(.52,.50))
 if v=='repair':
  f=e(t,z['raise']-.4,z['raise']+.56);p=e(t,z['push']-.28,z['push']+.72)
  x=332-31*p;y=779-19*f-8*p
  if f<.62:sprite(im,'bucket_open',x,y-29,104,104*f,False,(.5,.5))
  else:sprite(im,'bucket_open',x,y-48,107,89+1.2*max(0.,1.-f),False,(.53,.56))
  if z['help']-.03<t<z['push']+.73: sprite(im,'wing',x-42,y-52,72,76,True,(.55,.27))
  if z['raise']-.04<t<z['push']+.85: sprite(im,'huihui_paw',x+37,y-50,34,18,False,(.64,.52))
 if v=='path' and t>=z['first_bean']-.25:
  a=e(t,z['first_bean']-.04,z['first_bean']+.63);bean(im,249+68*a,744+23*a-13*math.sin(math.pi*a),2,.94)
 if v in ('slope','bough','gather','search') and t>=z['scatter']-.16:
  f=e(t,z['scatter']-.16,z['scatter']+.72)
  for i,(sx,sy) in enumerate(((369,807),(442,808),(406,842))):
   k=e(t,z['pick']-.15+i*.13,z['pick']+.43+i*.13) if v=='search' else 0
   if k<.95:
    if v=='search': sx,sy=((317,756),(390,780),(356,806))[i]
    bean(im,lerp(429,sx,f)+(246-sx)*k,lerp(761,sy,f)-28*math.sin(math.pi*f)-36*math.sin(math.pi*k),i)
  if v=='search':
   lift=18*bump(t,z['leaf_found']-.35,z['leaf_found']+.22,z['leaf_found']+.9)
   sprite(im,'leaf',318,766-lift,26,8+lift,False,(.55,.82))
   sprite(im,'rock',402,783,26,0,False,(.5,.86))
 if v=='end' and t>=z['offer']-.40:
  f=e(t,z['offer']-.28,z['offer']+.65); g=e(t,z['transfer']-.07,z['transfer']+.49)
  dx=lerp(355,307,f)-6*g; dy=lerp(727,710,f)+6*g
  sprite(im,'dish',dx,dy,31,-4*f,False,(.5,.5))
  if t>=z['light_peck']-.73:
   b=e(t,z['light_peck']-.64,z['light_peck']-.02); k=e(t,z['light_peck']+.03,z['light_peck']+.62)
   bean(im,lerp(353,310,b)-8*k,lerp(753,737,b)-21*k,2)
def bg():
 name='forest.png' if (A/'forest.png').exists() else 'forest_fallback.jpg'
 if name not in S:
  S[name]=ImageOps.fit(Image.open(A/name).convert('RGB'),(W,H),method=Image.Resampling.LANCZOS).convert('RGBA')
 return S[name]
def frame(t):
 im=bg().copy(); v=shot(t)[4]
 props(im,t,v)
 for k,row in sorted(stage(t).items(),key=lambda i:i[1][1]):
  actor(im,t,k,row)
 props(im,t,v,True)
 # Soft end fade, nothing masks action or text. Same image used for both versions.
 f=round(206*e(t,T['duration_s']-1.55,T['duration_s']-.03))
 if f:im.alpha_composite(Image.new('RGBA',(W,H),(25,29,30,f)))
 return im
def spawn(out,quality,scale):
 args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgba','-video_size',f'{W}x{H}','-framerate','25','-i','pipe:0','-an','-vf',f'scale={scale}:{scale*16//9}:flags=lanczos','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf',str(quality),'-threads','3','-movflags','+faststart','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',str(out)]
 return subprocess.Popen(args,stdin=subprocess.PIPE)
def bus(processes):
 for p in processes:p.stdin.close()
 for p in processes: 
  if p.wait():raise RuntimeError('ffmpeg failed')
def preview():
 fpoints=[cut[k]+q for k,q in [('peck_3',-.25),('peck_3',0),('tilt',.13),('roll',.54),('flight',.32),('sieve_hold',.10),('impact',-.10),('impact',.19),('scatter',.72),('barrel_stop',.84),('transfer',0),('light_peck',.04)]]
 sheet=Image.new('RGB',(216*4,415*3),'#efe9d9'); d=ImageDraw.Draw(sheet)
 for i,t in enumerate(fpoints):
  x=i%4*216;y=i//4*415;sheet.paste(frame(t).resize((216,384),Image.Resampling.LANCZOS).convert('RGB'),(x,y));d.text((x+8,y+389),f'{shot(t)[5]}   {t:.2f} s',fill='#383229')
 sheet.save(P/'checks/motion-contact.jpg',quality=91)
 from captions import build
 cap=build(P,head)
 e1=round((cut['peck_3']-.94)*25);e2=round((cut['barrel_stop']+1.08)*25)
 out=P/'checks/trial_muted.mp4';z=spawn(out,22,540)
 for n in range(e1,e2):
  im=frame(n/25)
  for rgba,xy in cap.patches(n): im.alpha_composite(rgba,xy)
  z.stdin.write(im.tobytes())
 bus([z])
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(out),'-ss',str(e1/25),'-i',str(P/'audio/dialogue.flac'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','96k','-t',str((e2-e1)/25),'-movflags','+faststart',str(P/'checks/敲桶撞篮-试剪.mp4')],check=True)
 out.unlink()
def full(out):
 from captions import build
 cap=build(P,head)
 out.mkdir(exist_ok=True,parents=True)
 tmp=P/'checks'; a=spawn(tmp/'clean-h264.mp4',23,1080);b=spawn(tmp/'main-h264.mp4',23,1080)
 for n in range(N):
  im=frame(n/25); a.stdin.write(im.tobytes())
  for rgba,xy in cap.patches(n): im.alpha_composite(rgba,xy)
  b.stdin.write(im.tobytes())
  if n%250==0: print(f'{n}/{N}',flush=True)
 bus([a,b])
 track=tmp/'dialogue.m4a'
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(P/'audio/dialogue.flac'),'-ac','1','-ar','48000','-c:a','aac','-b:a','112k',str(track)],check=True)
 for src,dest in [('clean-h264.mp4','FR003_v002_clean.mp4'),('main-h264.mp4','FR003_v002.mp4')]:
  subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(tmp/src),'-i',str(track),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',str(out/dest)],check=True);(tmp/src).unlink()
 track.unlink()
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(out/'FR003_v002.mp4'),'-vf','scale=540:960:flags=lanczos','-c:v','libx264','-preset','fast','-crf','23','-threads','3','-c:a','copy','-movflags','+faststart',str(out/'watch.mp4')],check=True)
def meta():
 refs=ROOT/'03_素材与参数/角色库/角色'
 a={'fps':25,'canvas':[540,960],'coordinate_space':'layer plate px; output doubles each axis','audio_origin_s':0,'background':('assets/forest.png' if (A/'forest.png').exists() else 'assets/forest_fallback.jpg'),'actors':{k:str((refs/v/'身份图/v001.png').relative_to(ROOT)) for k,v in alias.items()},'pivots':{'body':'foot contact / center','wing':'shoulder 0.73x0.88 of cutout; rear delayed 0.13 cycles','paw':'hand contact point, 0.54x0.85','barrel':'rim/center; swaps profile when upright','branch':'foot resolves to bough elevation'},'beats_absolute_s':cut,'shots':[{'shot_id':sid,'start_frame':round(s*FPS),'end_frame_exclusive':round(calls[i+1][0]*FPS) if i+1<len(calls) else N,'start_s':s,'units':[u['unit_id'] for u in U[a-1:b]],'layout':l,'action_result':res} for i,(s,a,b,_,l,sid,res) in enumerate(calls)],'implementation':'render.py: stage, actor, props, roll','limitations':['口型为按实测词边界安排的粗略开合，不是音素对齐。','站姿采用官方身份原画的剪纸姿势，关键动作有局部独立部件，未实现完整不同机位的生理关节。']}
 (P/'staging.json').write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--trial',action='store_true');p.add_argument('--out',type=Path);a=p.parse_args(); meta()
 if a.trial:preview()
 if a.out:full(a.out)
