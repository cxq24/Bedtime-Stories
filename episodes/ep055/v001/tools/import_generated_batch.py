import json,hashlib,sys,shutil
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
board=json.loads((ROOT/'storyboard.json').read_text())
for arg in sys.argv[1:]:
    sid_s,src_s=arg.split('=',1); sid=int(sid_s); src=Path(src_s); dest=ROOT/'images'/f'shot_{sid:02}.png'
    if dest.exists():
        backup=ROOT/'checks/candidates'/f'shot_{sid:02}_previous.png'; backup.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(dest,backup)
    shutil.copy2(src,dest)
    with Image.open(dest) as im: size=[im.width,im.height]; im.verify()
    prompt=json.loads((ROOT/'prompts'/f'shot_{sid:02}.json').read_text())
    meta={'image_tool':'built-in image_gen','episode':'ep055','shot_id':sid,'image':f'images/shot_{sid:02}.png','generation_source':str(src),'prompt':prompt['prompt'],'references_loaded':prompt['references_loaded'],'size_px':size,'size_bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'review_status':'generated_pending_contact_sheet_review'}
    (ROOT/'images'/f'shot_{sid:02}.source.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    board['shots'][sid]['image_status']='generated_pending_review'
(ROOT/'storyboard.json').write_text(json.dumps(board,ensure_ascii=False,indent=2)+'\n')
print('IMPORTED',len(sys.argv)-1)
