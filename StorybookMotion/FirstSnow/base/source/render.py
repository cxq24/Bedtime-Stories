from paint import *
names=['01-book','02-listen','03-snow']
def font(size,serif=False):
 return ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto'+('SerifCJK-Bold' if serif else 'SansCJK-Regular')+'.ttc',size,index=2)
def panel(c):
 lines=c['lines']
 face=font(49)
 n=c['speaker_id']=='narrator'
 h=28+len(lines)*97
 w=54+max(sum((38 if not p else max(66,len(p)*17)) for a,p in l) for l in lines)
 w=min(676,w)
 img=Image.new('RGBA',(w,h))
 d=ImageDraw.Draw(img)
 bg={'mimi':'#ffe5d8','grouse_chick':'#fff0c4','grouse_mother':'#f0f3de','pipi':'#e8eafb'}.get(c['speaker_id'],'#fff7e4')
 d.rounded_rectangle((1,1,w-2,h-2),6 if n else 48,fill=bg,outline='#8b6245',width=2)
 for i,l in enumerate(lines):
  widths=np.array([38 if not p else max(66,len(p)*17) for a,p in l],float)
  widths*=min(1,(w-48)/widths.sum())
  x=(w-widths.sum())/2
  for (a,p),ww in zip(l,widths):
   py=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',30)
   while py.getlength(p)>ww-2:py=py.font_variant(size=py.size-1)
   d.text((x+ww/2,32+97*i),p,fill='#7c533e',font=py,anchor='mm')
   d.text((x+ww/2,72+97*i),a,fill='#402816',font=face,anchor='mm')
   x+=ww
 return np.asarray(img)
