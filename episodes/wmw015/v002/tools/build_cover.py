from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import hashlib,json
P=Path(__file__).resolve().parents[1];OUT=P/'cover.jpg'
FONT=P/'fonts'/'NotoSansCJKsc-Regular.otf'
title=json.loads((P/'source_info.json').read_text())['title']
im=ImageOps.fit(Image.open(P/'images/cover_background.png').convert('RGB'),(1080,1920),method=Image.Resampling.LANCZOS)
panel=(125,760,955,1160);d=ImageDraw.Draw(im)
d.rounded_rectangle(panel,radius=52,fill='#fffaf0',outline='#809779',width=5)
body=title.replace('，','，')
if '，' in body:
 a,b=body.split('，',1);lines=[a+'，',b]
else:
 cut=(len(body)+1)//2;lines=[body[:cut],body[cut:]]
font=ImageFont.truetype(str(FONT),80);boxes=[]
for txt,cy in zip(lines,[895,1030]):
 bb=d.textbbox((0,0),txt,font=font);x=(1080-(bb[2]-bb[0]))/2-bb[0];y=cy-(bb[1]+bb[3])/2
 d.text((x,y),txt,font=font,fill='#3e453b');boxes.append([x+bb[0],y+bb[1],x+bb[2],y+bb[3]])
x0,y0,x1,y1=panel;m=[min(b[0]-x0,b[1]-y0,x1-b[2],y1-b[3]) for b in boxes]
assert min(m)>=32,(title,boxes,m)
im.save(OUT,quality=94,optimize=True)
rec={'canvas':[1080,1920],'panel':list(panel),'panel_center_px':[540,960],'canvas_center_px':[540,960],'title':title,'title_lines':lines,'ink_bounds':boxes,'minimum_inner_margin_px':round(min(m),2),'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest()}
(P/'checks/cover_layout.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n');print(json.dumps(rec,ensure_ascii=False))
