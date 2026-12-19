from camera import *
from PIL import ImageFilter
R=D/'review'
def card(c):
 spk=c['speaker_id'];n=spk=='narrator';lines=c['lines']
 ii=cuts.index(c)
 lower=ii in (10,11,18,19,20,26,33,34,35,36,47,55,56,57,71,72,75,76,82,83)
 scale=.82 if lower else 1
 if ii==33:
  lines=[sum(lines,[])]
  scale=.865
 face=font(71)
 names={'mimi':('#ffede2','#97542e'),'young_woodpecker':('#fff2d6','#92462a'),'pipi':('#f2f3fc','#57506d'),'narrator':('#fffaeb','#7b4e31')}
 bg,col=names[spk]
 ys=145
 h=56+ys*len(lines)
 pyface=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',43)
 widths=[[56 if not a['pinyin'] else max(105,min(164,int(pyface.getlength(a['pinyin']))+14)) for a in l] for l in lines]
 w=min(960,104+max(map(sum,widths)))
 xmid=540
 top=(62 if ii==5 else 104) if n else 132
 if not n:
  f=(c['start']+c['end'])//2
  name,z,x,y=camera(f)
  hx=540+(c['head'][0]-x*1080/941)*z
  hy=960+(c['head'][1]-y*1920/1672)*z
  xmid=max(61+w//2,min(1019-w//2,round(540+(hx-540)*.69)))
  top=round(min(147+52*(2-len(lines)),max(81,hy-h-155)))
 im=Image.new('RGBA',(1080,960))
 d=ImageDraw.Draw(im)
 left=xmid-w//2
 r=28 if n else 77
 box=(left,top,left+w,top+h)
 d.rounded_rectangle(box,r,fill=bg,outline=col,width=3)
 if n:
  d.rounded_rectangle((left+11,top+11,left+w-11,top+h-11),r-8,outline='#d9ba8c',width=2)
 else:
  dx=min(.31*w,max(-.31*w,hx-xmid))
  space=max(0,min(218,hy-top-h-38))
  if space>55:
   for i,rr in enumerate((18,12,7)):
    k=(i+1)/3
    xx=xmid+dx*.82+(hx-xmid-dx*.82)*k
    yy=top+h+space*(.1+k*.81)
    rr=round(rr*min(1,space/115))
    d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=bg,outline=col,width=2)
 shadow=Image.new('RGBA',im.size,(57,35,13,0))
 shadow.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v:v*.28))
 plate=Image.new('RGBA',im.size)
 plate.alpha_composite(shadow,(0,8))
 plate.alpha_composite(im)
 d=ImageDraw.Draw(plate)
 for i,l in enumerate(lines):
  ww=np.array(widths[i],float)
  ww*=min(1,(w-82)/ww.sum())
  x=xmid-ww.sum()/2+(10 if l[-1]['pinyin']=='' else 0)
  for a,dw in zip(l,ww):
   p=a['pinyin'];glyph=a['hanzi']
   f=pyface
   while f.getlength(p)>dw-7:f=f.font_variant(size=f.size-1)
   xp=x+dw/2
   d.text((xp,top+54+ys*i),p,font=f,anchor='mm',fill=col)
   d.text((xp,top+115+ys*i),glyph,font=face,anchor='mm',fill='#382518',stroke_width=1)
   x+=dw
 if lower:
  band=plate.crop((0,top-26,1080,top+h+33))
  band=band.resize((round(1080*scale),round(band.height*scale)),Image.Resampling.LANCZOS)
  plate=Image.new('RGBA',(1080,1920))
  plate.alpha_composite(band,((1080-band.width)//2,(1850 if 33<=ii<=36 else 1822)-band.height))
 else:
  canvas=Image.new('RGBA',(1080,1920))
  canvas.alpha_composite(plate)
  plate=canvas
 return plate
def captions():
 folder=R/'cards'
 folder.mkdir(parents=True,exist_ok=True)
 Image.new('RGBA',(1080,1920)).save(folder/'gap.png')
 ff=['ffconcat version 1.0']
 def part(name,l):
  if l>0:ff.extend(["file 'cards/"+name+".png'",f'duration {l/25:.2f}'])
 cursor=-53
 for i,c in enumerate(cuts):
  part('gap',c['start']-cursor)
  card(c).save(folder/f'{i}.png')
  part(str(i),c['end']-c['start'])
  cursor=c['end']
 part('gap',4156-cursor)
 ff.append("file 'cards/gap.png'")
 (R/'cues.ffconcat').write_text('\n'.join(ff)+'\n')
if __name__=='__main__':captions()
