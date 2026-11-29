#!/usr/bin/env python3
"""Build actual reference manifests and image prompts for episode 048."""
import json
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
board=json.loads((OUT/'storyboard.json').read_text())
R={k:str((OUT/v).resolve()) for k,v in {
 'pipi':'references/pipi_identity_v001.png','day':'references/pipi_day_wardrobe.png',
 'sleep':'references/pipi_sleep_wardrobe.png','room':'references/bedroom_scene_ref.png',
 'sachet':'references/prop_sachet.png','carrot':'references/prop_carrot_plush.png'}.items()}
base=('Single static vertical 9:16 watercolor storybook illustration for a gentle Chinese bedtime story, hand-painted washes and soft paper grain, cozy and natural, clean readable composition, one coherent scene only. No collage, split screen, panels, words, letters, captions, watermark or border. Keep important faces/objects in upper two thirds and leave lower quarter quiet for subtitles. ')
entries=[]
for s in board['shots']:
 refs=[]
 if 'pipi' in s['characters']:
  refs += [R['pipi'], R['sleep'] if s['wardrobe_ids']['pipi']=='sleep_v001' else R['day']]
 refs.append(R['room'])
 c=set(s['continuity_refs'])
 if 'PROP_SACHET_01' in c: refs.append(R['sachet'])
 if 'PROP_CARROT_PLUSH_01' in c: refs.append(R['carrot'])
 refs=list(dict.fromkeys(refs)); assert len(refs)<=5,(s['id'],refs)
 desc=''
 if 'pipi' in s['characters']:
  desc += 'Pipi must match the official warm-gray rabbit identity, round face, pink nose and naturally drooping long ears. Choose the exact facial expression, gaze and pose required for this moment. '
  desc += ('Use the same pale sleepwear and navy star night cap as the sleepwear reference. ' if s['wardrobe_ids']['pipi']=='sleep_v001' else 'Use the same beige shirt, blue-gray short overalls and blue shoes as the daytime wardrobe reference; no backpack. ')
 restrictions=('Only include objects explicitly named in this shot. The one sachet is always the same small, closed, plain light-beige cotton pouch with fine short nap and stitched edges; it has no print or decorations and no lavender or cotton visible outside. Do not add other characters, extra sachets, books, food, toys or unrelated objects. No visible magical glow, scent lines or written labels. ')
 prompt=base+desc+restrictions+s['visual_direction']+' Use reference images to guide identity, location and only the relevant prop. Do not copy a reference composition verbatim.'
 entry={'shot_id':s['id'],'title':s['title'],'prompt':prompt,'references_loaded':refs,'asset_ids':s['continuity_refs']}
 entries.append(entry);s['image_prompt_manifest']=f"prompts/shot_{s['id']:02}.json"
 (OUT/'prompts'/f"shot_{s['id']:02}.json").write_text(json.dumps(entry,ensure_ascii=False,indent=2)+'\n')
 manifest={'episode':'ep048','shot_id':s['id'],'continuity_asset_ids':s['continuity_refs'],'referenced_image_paths':refs,'characters':s['characters'],'image_source_manifest':f"images/shot_{s['id']:02}.source.json"}
 (OUT/'references'/f"shot_{s['id']:02}.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
(OUT/'prompts/shot_prompts.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
(OUT/'storyboard.json').write_text(json.dumps(board,ensure_ascii=False,indent=2)+'\n')
print('PROMPTS_READY',len(entries),'shots; refs',min(len(e['references_loaded']) for e in entries),max(len(e['references_loaded']) for e in entries))
