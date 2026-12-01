import json, sys
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
story = json.loads((root / 'storyboard.json').read_text())
for spec in sys.argv[1:]:
    shot_text, source_text = spec.split('=', 1)
    shot_id = int(shot_text)
    source = Path(source_text)
    prompt = json.loads((root / 'prompts' / f'shot_{shot_id:02}.json').read_text())
    target = root / 'images' / f'shot_{shot_id:02}.png'
    target.write_bytes(source.read_bytes())
    with Image.open(target) as im:
        size = [im.width, im.height]
    sidecar = {
        'image_tool': 'built-in image_gen', 'shot_id': shot_id,
        'image': f'images/shot_{shot_id:02}.png', 'prompt': prompt['prompt'],
        'references_loaded': prompt['references_loaded'],
        'output_source': str(source), 'size_px': size,
        'review_status': 'generated_pending_contact_sheet_review'
    }
    (root / 'images' / f'shot_{shot_id:02}.source.json').write_text(json.dumps(sidecar, ensure_ascii=False, indent=2) + '\n')
    shot = next(s for s in story['shots'] if s['id'] == shot_id)
    shot['image_status'] = 'generated'
    shot['image_path'] = f'images/shot_{shot_id:02}.png'
    print(f'imported shot {shot_id} {size[0]}x{size[1]}')
(root / 'storyboard.json').write_text(json.dumps(story, ensure_ascii=False, indent=2) + '\n')
