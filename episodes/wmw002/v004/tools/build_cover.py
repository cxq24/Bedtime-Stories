from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json, hashlib
P=Path(__file__).resolve().parents[1]
OUT=Path('/workspace/Bedtime-Stories/Outputs/2026-12-09/wmw002-v004')
OUT.mkdir(parents=True,exist_ok=True)
W,H=1080,1920
im=Image.open(P/'images/cover_background.png').convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
cn=ImageFont.truetype(str(P/'fonts/NotoSansCJKsc-Regular.otf'),126)
la=ImageFont.truetype(str(P/'fonts/NotoSans-Regular.ttf'),42)
d=ImageDraw.Draw(im)
rows=[('kē  dǒu  wěi  ba','蝌蚪尾巴',252,366),('qù  nǎ  le','去哪了',492,626)]
for py,han,py_y,han_y in rows:
    d.text((W/2,py_y),py,font=la,fill='#8a7868',anchor='mm')
    d.text((W/2,han_y),han,font=cn,fill='#654f3e',anchor='mm')
im.save(OUT/'封面.jpg',quality=94,optimize=True)
record={'file':'封面.jpg','size':[W,H],'title':'蝌蚪尾巴去哪了','lines':['蝌蚪尾巴','去哪了'],'pinyin':['kē dǒu wěi ba','qù nǎ le'],'scene_source':'episodes/wmw002/v004/images/cover_background.png','sha256':hashlib.sha256((OUT/'封面.jpg').read_bytes()).hexdigest()}
(P/'checks/cover_layout.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(record,ensure_ascii=False))
