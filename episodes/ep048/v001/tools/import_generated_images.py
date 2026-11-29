#!/usr/bin/env python3
"""Import imagegen outputs by shot and retain their prompt/reference provenance."""
import argparse,json,shutil
from pathlib import Path
from PIL import Image
OUT=Path(__file__).resolve().parents[1]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--image',action='append',default=[],help='SHOT_ID=/absolute/source.png');ap.add_argument('--overwrite',action='store_true');args=ap.parse_args()
 board=json.loads((OUT/'storyboard.json').read_text());entries={x['shot_id']:x for x in json.loads((OUT/'prompts/shot_prompts.json').read_text())}
 for pair in args.image:
  sid_s,source_s=pair.split('=',1);sid=int(sid_s);source=Path(source_s);target=OUT/'images'/f'shot_{sid:02}.png'
  if not source.is_file():raise FileNotFoundError(source)
  if target.exists() and not args.overwrite:raise FileExistsError(target)
  prompt=entries[sid];shutil.copy2(source,target)
  with Image.open(target) as im:size=list(im.size);im.verify()
  side={'image_tool':'built_in image_gen','shot_id':sid,'image':f'images/shot_{sid:02}.png','prompt':prompt['prompt'],'references_loaded':prompt['references_loaded'],'output_source':str(source),'size_px':size,'review_status':'generated_pending_contact_sheet_and_continuity_review'}
  (OUT/'images'/f'shot_{sid:02}.source.json').write_text(json.dumps(side,ensure_ascii=False,indent=2)+'\n')
  shot=next(s for s in board['shots'] if s['id']==sid);shot['image_status']='generated';shot['image_source']=f'images/shot_{sid:02}.source.json'
  prompt['output_source']=str(source)
 (OUT/'prompts/shot_prompts.json').write_text(json.dumps([entries[k] for k in sorted(entries)],ensure_ascii=False,indent=2)+'\n')
 (OUT/'storyboard.json').write_text(json.dumps(board,ensure_ascii=False,indent=2)+'\n');print('IMPORTED',','.join(x.split('=',1)[0] for x in args.image))
if __name__=='__main__':main()
