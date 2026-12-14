from pathlib import Path
import json,hashlib
from PIL import Image,ImageOps,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;R=P.parents[2]
im=ImageOps.fit(Image.open(P/'images/A0.png').convert('RGB'),(1080,1920),method=Image.Resampling.LANCZOS)
d=ImageDraw.Draw(im);panel=(110,750,970,1170);d.rounded_rectangle(panel,46,fill='#fff9ea',outline='#bb945a',width=5)
font=ImageFont.truetype(str(R/'episodes/fr002/v001/fonts/NotoSansCJKsc-Regular.otf'),92)
boxes=[]
for text,y in [('树洞里的榛子',910),('去哪儿了？',1040)]:
 b=font.getbbox(text,anchor='ls');x=540-(b[0]+b[2])/2
 d.text((x,y),text,font=font,fill='#55412d',anchor='ls');boxes.append([x+b[0],y+b[1],x+b[2],y+b[3]])
assert all(panel[0]+36<b[0]<b[2]<panel[2]-36 and panel[1]+36<b[1]<b[3]<panel[3]-36 for b in boxes)
# User-requested localized cover retouch; keep the edited master on reproduction.
edited=P/'images/cover_title_only_v001.png'
if edited.exists():
 im=ImageOps.fit(Image.open(edited).convert('RGB'),(1080,1920),method=Image.Resampling.LANCZOS)
im.save(P/'cover.jpg',quality=95)
(P/'checks/cover-layout.json').write_text(json.dumps(dict(canvas=[1080,1920],panel=panel,ink_bounds=boxes,minimum_required_margin_px=36,sha256=hashlib.sha256((P/'cover.jpg').read_bytes()).hexdigest()),ensure_ascii=False,indent=2)+'\n')
