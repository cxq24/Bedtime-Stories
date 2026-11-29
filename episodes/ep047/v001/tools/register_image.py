import argparse,hashlib,json
from pathlib import Path
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--shot',type=int,required=True);p.add_argument('--generated',type=Path,required=True);a=p.parse_args()
out=Path(__file__).resolve().parents[1]
dest=out/'images'/f'shot_{a.shot:02}.png'
if a.generated.resolve()!=dest.resolve():
    import shutil;shutil.copy2(a.generated,dest)
with Image.open(dest) as im:
    im.verify(); size=Image.open(dest).size
prompt=json.loads((out/'prompts'/f'shot_{a.shot:02}.json').read_text())
meta={'image_tool':'built-in image_gen','shot_id':a.shot,'image':f'images/shot_{a.shot:02}.png','prompt':prompt['prompt'],'references_loaded':[str(x).replace(str(out)+'/','') for x in prompt['referenced_image_paths']],'size_px':list(size),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'review_status':'generated_pending_contact_sheet_and_continuity_review'}
dest.with_suffix('.source.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'shot':a.shot,'size':size,'sha256':meta['sha256']},ensure_ascii=False))
