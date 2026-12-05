#!/usr/bin/env python3
import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageOps
root=Path(__file__).resolve().parents[1]
src=Path(sys.argv[1]); ids=[int(x) for x in sys.argv[2].split(',')]
im=Image.open(src).convert('RGB'); W,H=im.size; X,Y=W//2,H//2
boxes=[(0,0,X,Y),(X,0,W,Y),(0,Y,X,H),(X,Y,W,H)]
plan=json.loads((root/'storyboard.json').read_text())
refs=['references/pipi_identity_v001.png','references/pipi_wardrobe_v001.png','references/bedroom_puzzle_reference.png','references/puzzle_garden_reference.png','references/puzzle_props_reference.png']
prompt=Path(sys.argv[3]).read_text() if len(sys.argv)>3 else 'Four separate portrait storybook watercolor shots; no text or marks.'
for slot,i in enumerate(ids):
 box=boxes[slot]; crop=im.crop((box[0]+1,box[1]+1,box[2]-1,box[3]-1)); crop=ImageOps.fit(crop,(1080,1920),method=Image.Resampling.LANCZOS)
 out=root/'images'/f'shot_{i:02d}.png'; crop.save(out,optimize=True)
 meta={'episode':'ep062','shot_id':i,'image':str(out.relative_to(root)),'source':'imagegen_contact_sheet_crop','generated_source':str(src),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'crop_xyxy':[box[0]+1,box[1]+1,box[2]-1,box[3]-1],'crop_grid':'2x2','resized_to':[1080,1920],'source_prompt':prompt,'references':refs,'shot_title':plan['shots'][i]['title'],'shot_visual_direction':plan['shots'][i]['visual_direction'],'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'revision':1}
 (root/'images'/f'shot_{i:02d}.source.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
 (root/'prompts'/f'shot_{i:02d}.json').write_text(json.dumps({'shot_id':i,'title':plan['shots'][i]['title'],'shot_direction':plan['shots'][i]['visual_direction'],'contact_sheet_prompt':prompt,'source_image':str(src),'crop_xyxy':meta['crop_xyxy']},ensure_ascii=False,indent=2)+'\n')
 (root/'references'/f'shot_{i:02d}.json').write_text(json.dumps({'shot_id':i,'reference_files':refs,'continuity_refs':plan['shots'][i]['continuity_refs'],'notes':'Character, room and prop identity references; no historical episode plot image reused.'},ensure_ascii=False,indent=2)+'\n')
print('saved shots',ids,'from',src,'size',im.size)
