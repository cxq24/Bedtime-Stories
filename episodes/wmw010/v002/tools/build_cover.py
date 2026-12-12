from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import hashlib,json
P=Path(__file__).resolve().parents[1];OUT=P/'cover.jpg'
FONT=Path(__file__).resolve().parents[1]/'fonts'/'NotoSansCJKsc-Regular.otf'
im=ImageOps.fit(Image.open(P/'images/cover_background.png').convert('RGB'),(1080,1920),method=Image.Resampling.LANCZOS);d=ImageDraw.Draw(im);panel=(125,760,955,1160)
d.rounded_rectangle(panel,radius=52,fill='#fffaf0',outline='#809779',width=5)
font=ImageFont.truetype(str(FONT),92);lines=[('树洞里的榛子', 900), ('去哪儿了？', 1020)];boxes=[]
for txt,cy in lines:
 b=d.textbbox((0,0),txt,font=font);x=(1080-(b[2]-b[0]))/2-b[0];y=cy-(b[1]+b[3])/2
 d.text((x,y),txt,font=font,fill='#3e453b');boxes.append([x+b[0],y+b[1],x+b[2],y+b[3]])
x0,y0,x1,y1=panel;m=[min(b[0]-x0,b[1]-y0,x1-b[2],y1-b[3]) for b in boxes]
assert min(m)>=36,(boxes,m)
im.save(OUT,quality=94,optimize=True)
rec={'canvas':[1080,1920],'panel':list(panel),'title_lines':[x[0] for x in lines],'ink_bounds':boxes,'minimum_inner_margin_px':round(min(m),2),'required_px':36,'panel_center_px':[round((panel[0]+panel[2])/2,2),round((panel[1]+panel[3])/2,2)],'canvas_center_px':[540,960],'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest()}
(P/'checks/cover_layout.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n');print(json.dumps(rec,ensure_ascii=False))
