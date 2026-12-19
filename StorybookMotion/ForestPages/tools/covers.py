from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont,ImageOps
D=Path(__file__).resolve().parents[1];R=D.parents[1]
(D/"tmp").mkdir(exist_ok=True)
episodes=json.loads((R/'docs/story-development/forest-residents/结构化JSON/series_v001.json').read_text())['episodes']
covers=[('episodes/fr001/v001/images/S01.jpg',('团团的','新家在哪儿？')),('episodes/fr002/v001/images/S01.png',('今晚谁来','守着蛋？')),('episodes/fr003/v003/art/03.jpg',('谁把大家','都吓跑了？')),('StorybookMotion/ForestPages/FR004/legacy/watercolor/art/02.jpg',('红羽毛','照够了吗？'))]
sheet=Image.new('RGB',(944,420))
for i,(path,lines) in enumerate(covers):
    assert ''.join(lines)==episodes[i]['title']
    out=D/f'FR00{i+1}'/'initial-v1'
    out.mkdir(exist_ok=True)
    im=ImageOps.fit(Image.open(R/path).convert('RGB'),(1080,1920),method=Image.Resampling.LANCZOS)
    # Lower the empty ground under the artwork so the title never masks a face.
    if i in [0,2,3]:
        crop=ImageOps.fit(Image.open(R/path).convert('RGB'),(1080,1920),method=Image.Resampling.LANCZOS)
        shift=[173,0,120,226][i]
        im.paste(crop,(0,-shift))
        im.paste(crop.crop((0,1920-shift,1080,1920)).transpose(Image.Transpose.FLIP_TOP_BOTTOM),(0,1920-shift))
    from PIL import ImageCms
    card=Image.new('RGBA',im.size);d=ImageDraw.Draw(card)
    d.rounded_rectangle((108,1140,972,1580),48,fill=(255,244,220,240))
    font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',112,index=2)
    for txt,y in zip(lines,[1316,1448]):
        bx=d.textbbox((0,0),txt,font=font); x0=540-(bx[0]+bx[2])/2+(27 if txt.endswith('？') else 0)
        d.text((x0,y-(bx[1]+bx[3])/2),txt,font=font,fill='#182232')
    im.paste(card,mask=card.getchannel('A'))
    im.save(out/'cover.png',icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
    sheet.paste(im.resize((236,420),Image.Resampling.LANCZOS),(236*i,0))
sheet.save(D/'tmp/covers.jpg',quality=92)
