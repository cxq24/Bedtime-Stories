import json, sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
board=json.loads((ROOT/'storyboard.json').read_text())
for spec in sys.argv[1:]:
    shot_text,source_text=spec.split('=',1); sid=int(shot_text); source=Path(source_text)
    prompt=json.loads((ROOT/'prompts'/f'shot_{sid:02}.json').read_text())
    target=ROOT/'images'/f'shot_{sid:02}.png'; target.write_bytes(source.read_bytes())
    with Image.open(target) as im: size=[im.width,im.height]
    side={'image_tool':'built-in image_gen','episode':'ep054','shot_id':sid,'image':f'images/shot_{sid:02}.png',
          'prompt':prompt['prompt'],'references_loaded':prompt['references_loaded'],'output_source':str(source),
          'size_px':size,'review_status':'generated_pending_contact_sheet_review'}
    (ROOT/'images'/f'shot_{sid:02}.source.json').write_text(json.dumps(side,ensure_ascii=False,indent=2)+'\n')
    shot=next(s for s in board['shots'] if s['id']==sid); shot['image_status']='generated'; shot['image_path']=f'images/shot_{sid:02}.png'
(ROOT/'storyboard.json').write_text(json.dumps(board,ensure_ascii=False,indent=2)+'\n')
print(f'IMPORTED {len(sys.argv)-1} image(s)')
