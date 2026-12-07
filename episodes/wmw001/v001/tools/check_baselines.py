from pathlib import Path
import json,importlib.util
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('renderer',P/'tools/render_episode.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
b={}
for ch in ['我','拿','一','，','。','？']:
 im=Image.new('L',(240,190));m.baseline_ink(ImageDraw.Draw(im),ch,120,124,m.FC,255);b[ch]=im.getbbox();assert b[ch]
top=min(b[ch][1] for ch in ['我','拿']);bottom=max(b[ch][3] for ch in ['我','拿']);height=bottom-top
assert top+.3*height<(b['一'][1]+b['一'][3])/2<top+.7*height
for ch in ['，','。']:assert (b[ch][1]+b[ch][3])/2>top+.65*height and b[ch][3]<=bottom+8
(P/'checks/baseline_regression.json').write_text(json.dumps({'status':'passed_actual_raster_checks','glyph_pixel_bounds':b,'hanzi_common_baseline':124,'pinyin_common_baseline':40},ensure_ascii=False,indent=2)+'\n')
print('Baseline raster checks passed')
