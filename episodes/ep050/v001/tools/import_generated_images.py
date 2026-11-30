#!/usr/bin/env python3
import argparse,json,shutil
from pathlib import Path
from PIL import Image
OUT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--image',action='append',default=[]);args=ap.parse_args()
board=json.loads((OUT/'storyboard.json').read_text());entries=json.loads((OUT/'prompts/shot_prompts.json').read_text());em={e['shot_id']:e for e in entries}
for pair in args.image:
 sid_s,src_s=pair.split('=',1);sid=int(sid_s);src=Path(src_s);target=OUT/'images'/f'shot_{sid:02}.png'
 if not src.is_file():raise FileNotFoundError(src)
 shutil.copy2(src,target)
 with Image.open(target) as im:size=list(im.size);im.verify()
 entry=em[sid];side={'image_tool':'built-in image_gen','shot_id':sid,'image':f'images/shot_{sid:02}.png','prompt':entry['prompt'],'references_loaded':entry['references_loaded'],'output_source':str(src),'size_px':size,'review_status':'generated_pending_contact_sheet_and_continuity_review'}
 (OUT/'images'/f'shot_{sid:02}.source.json').write_text(json.dumps(side,ensure_ascii=False,indent=2)+'\n')
 board['shots'][sid]['image_status']='generated'; board['shots'][sid]['image_source']=f'images/shot_{sid:02}.source.json'; entry['output_source']=str(src)
(OUT/'storyboard.json').write_text(json.dumps(board,ensure_ascii=False,indent=2)+'\n');(OUT/'prompts/shot_prompts.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
print('IMPORTED',len(args.image))
