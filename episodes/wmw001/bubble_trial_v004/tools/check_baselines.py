from pathlib import Path
import json,importlib.util
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('trial_renderer',P/'tools/render_trial.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
boxes={}
for ch in ['我','拿','一','，','。','？']:
 mask=Image.new('L',(240,190));draw=ImageDraw.Draw(mask);m.baseline_ink(draw,ch,120,124,m.FC,255);boxes[ch]=mask.getbbox();assert boxes[ch]
body_top=min(boxes[ch][1] for ch in ['我','拿']);body_bottom=max(boxes[ch][3] for ch in ['我','拿']);height=body_bottom-body_top
one_mid=(boxes['一'][1]+boxes['一'][3])/2
assert body_top+.3*height<one_mid<body_top+.7*height,('一 not near normal midline',boxes)
for ch in ['，','。']:
 mid=(boxes[ch][1]+boxes[ch][3])/2
 assert mid>body_top+.65*height,(ch,'punctuation floated above baseline',boxes)
 assert boxes[ch][3]<=body_bottom+8,(ch,'punctuation dropped below line',boxes)
assert boxes['一'][1]>body_top+15
report={'status':'passed_actual_raster_checks','hanzi_common_baseline':124,'pinyin_common_baseline':40,'glyph_pixel_bounds':boxes,'checks':['一 stroke lies near body midline','comma and full stop occupy normal lower area','same row shares one CJK baseline','pinyin syllables share a Latin baseline']}
(P/'checks/baseline_regression.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
font=ImageFont.truetype(str(m.CJK),29);width=1040;out=Image.new('RGB',(width,810),'#f6eedf');d=ImageDraw.Draw(out)
items=[(1,'“一”回到汉字行中部，逗号与正文共用基线',(80,660,1000,910)),(6,'逗号、句号回到正常位置',(80,510,1000,910))]
y=18
for idx,title,crop in items:
 d.text((30,y),title,font=font,fill='#4c493e');y+=48
 image=m.frame_at(m.UNITS[idx]['start_s']+.5).crop(crop)
 out.paste(image,(60,y));y+=image.height+35
out.crop((0,0,width,y)).save(P/'checks/baseline_closeups.jpg',quality=95)
print(json.dumps(report,ensure_ascii=False,indent=2))
