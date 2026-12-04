"""Associate generated image sources with the locked board and build review sheets."""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

OUT = Path(__file__).resolve().parents[1]
CHECKS = OUT / 'checks'

def read(path):
    return json.loads(path.read_text())

def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

board_path = OUT / 'storyboard.json'
board = read(board_path)
shots = board['shots']
ready = []
missing = []
for shot in shots:
    i = shot['id']
    rel = f'images/shot_{i:02}.png'
    candidate = OUT / rel
    source = candidate.with_suffix('.source.json')
    shot['motion'] = 'fixed'
    shot['reference_manifest'] = f'references/shot_{i:02}.json'
    if not (candidate.is_file() and source.is_file()):
        missing.append(i)
        continue
    entry = read(source)
    assert entry['sha256'] == hashlib.sha256(candidate.read_bytes()).hexdigest()
    manifest_path = OUT / shot['reference_manifest']
    manifest = read(manifest_path)
    # Keep the actual inputs recorded separately: prompts may be revised after an
    # image is generated, so the final manifest must preserve both plan and provenance.
    for reference in entry['references_loaded']:
        archived = entry.get('archived_input_versions', {}).get(reference)
        path = OUT / archived if archived else Path(reference)
        if not archived and not path.is_file():
            parts = path.parts
            for repo_directory in ('episodes', '03_素材与参数'):
                if repo_directory in parts:
                    path = OUT.parents[2].joinpath(*parts[parts.index(repo_directory):])
                    break
        assert path.is_file(), (i, reference)
    manifest.update(state='generated', actual_loaded_paths=entry['references_loaded'])
    write(manifest_path, manifest)
    shot.update(image=rel, image_status='generated_pending_review', image_source=source.name)
    ready.append((i, candidate, shot['title']))
assert len({read(p.with_suffix('.source.json'))['sha256'] for _, p, _ in ready}) == len(ready)
board.update(shot_count=len(shots), illustrations_generated=len(ready))
write(board_path, board)

def contact(entries, target, columns, tile_width):
    if not entries:
        return
    height = round(tile_width * 16 / 9)
    foot = 25
    rows = (len(entries) + columns - 1) // columns
    canvas = Image.new('RGB', (columns * tile_width, rows * (height + foot)), '#F7F0E4')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(str(OUT.parents[2] / 'local/fonts/NotoSansCJKsc-Regular.otf'), 13)
    for i, (number, path, title) in enumerate(entries):
        with Image.open(path) as original:
            im = ImageOps.fit(original.convert('RGB'), (tile_width, height))
        x = i % columns * tile_width
        y = i // columns * (height + foot)
        canvas.paste(im, (x, y))
        draw.text((x + 4, y + height + 2), f'{number:02}  {title[:12]}', font=font, fill='#182232')
    canvas.save(target, quality=91)

all_target = CHECKS / ('continuity-contact.jpg' if not missing else 'continuity-contact-in-progress.jpg')
contact(ready, all_target, columns=7, tile_width=156)
groups = [(first, min(first + 12, len(shots) - 1), f'shots-{first:02}-{min(first + 12, len(shots) - 1):02}')
          for first in range(0, len(shots), 13)]
for first, last, slug in groups:
    entries = [row for row in ready if first <= row[0] <= last]
    contact(entries, CHECKS / f'continuity-{slug}.jpg', columns=5, tile_width=182)
print(f'Illustrations registered: {len(ready)}/{len(shots)}. Missing: {missing}')
