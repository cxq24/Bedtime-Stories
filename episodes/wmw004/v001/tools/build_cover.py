from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json, hashlib

P = Path(__file__).resolve().parents[1]
BASE = P / 'images/scene_A.jpg'
OUT = P.parent / 'delivery/封面.jpg'
W, H = 1080, 1920
PANEL = (160, 330, 920, 650)
FONT_PATH = Path('/workspace/Bedtime-Stories/episodes/fable001/v001/fonts/NotoSansCJKsc-Regular.otf')
if not FONT_PATH.exists():
    FONT_PATH = Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
FONT_SIZE = 100
SAFE_MARGIN = 28

im = Image.open(BASE).convert('RGB').resize((W, H), Image.Resampling.LANCZOS)
d = ImageDraw.Draw(im)
d.rounded_rectangle(PANEL, radius=52, fill='#fffaf0', outline='#809779', width=5)
font = ImageFont.truetype(str(FONT_PATH), FONT_SIZE)
lines = [('谁动了', 430), ('点心', 548)]
boxes = []
for text, cy in lines:
    # center by actual ink bounds, then draw at the resulting top-left
    b = d.textbbox((0, 0), text, font=font)
    x = (W - (b[2] - b[0])) / 2 - b[0]
    y = cy - (b[1] + b[3]) / 2
    d.text((x, y), text, font=font, fill='#3e453b')
    boxes.append([round(x+b[0], 2), round(y+b[1], 2), round(x+b[2], 2), round(y+b[3], 2)])

x0, y0, x1, y1 = PANEL
margins = [min(b[0]-x0, b[1]-y0, x1-b[2], y1-b[3]) for b in boxes]
assert min(margins) >= SAFE_MARGIN, {'boxes': boxes, 'margins': margins}
im.save(OUT, quality=94, optimize=True)
record = {
    'cover': OUT.name,
    'canvas_px': [W, H],
    'panel': list(PANEL),
    'title_lines': [x[0] for x in lines],
    'ink_bounds': boxes,
    'minimum_inner_margin_px': round(min(margins), 2),
    'safe_margin_required_px': SAFE_MARGIN,
    'font_size_px': FONT_SIZE,
    'sha256': hashlib.sha256(OUT.read_bytes()).hexdigest(),
}
(P / 'checks/cover_layout.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(record, ensure_ascii=False))
