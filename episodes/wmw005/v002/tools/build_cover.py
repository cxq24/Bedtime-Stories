from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json
P=Path(__file__).resolve().parents[1];OUT=P.parent/'delivery/封面.jpg'
FONT=Path('/workspace/Bedtime-Stories/episodes/fable001/v001/fonts/NotoSansCJKsc-Regular.otf')
im=Image.open(P/'images/scene_A.jpg').convert('RGB');d=ImageDraw.Draw(im);panel=(125,250,955,665)
d.rounded_rectangle(panel,radius=52,fill='#fffaf0',outline='#809779',width=5)
font=ImageFont.truetype(str(FONT),92);lines=[('再玩一会儿',415),('就回家',540)];boxes=[]
for txt,cy in lines:
 b=d.textbbox((0,0),txt,font=font);x=(1080-(b[2]-b[0]))/2-b[0];y=cy-(b[1]+b[3])/2
 d.text((x,y),txt,font=font,fill='#3e453b');boxes.append([x+b[0],y+b[1],x+b[2],y+b[3]])
x0,y0,x1,y1=panel;m=[min(b[0]-x0,b[1]-y0,x1-b[2],y1-b[3]) for b in boxes]
assert min(m)>=36,(boxes,m)
im.save(OUT,quality=94,optimize=True)
rec={'canvas':[1080,1920],'panel':list(panel),'title_lines':[x[0] for x in lines],'ink_bounds':boxes,'minimum_inner_margin_px':round(min(m),2),'required_px':36,'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest()}
(P/'checks/cover_layout.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n');print(json.dumps(rec,ensure_ascii=False))
