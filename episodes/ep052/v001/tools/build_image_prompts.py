#!/usr/bin/env python3
import json
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
R={k:str((OUT/v).resolve()) for k,v in {
 'pipi_id':'references/pipi_identity_v001.png','day':'references/pipi_wardrobe_v001.png','sleep':'references/pipi_sleep_wardrobe.png',
 'room_day':'references/bedroom_day_ref.png','room_night':'references/bedroom_night_ref.png',
 'pot_empty':'references/pot_empty_ref.png','pot_sprout':'references/pot_seedling_ref.png','tools':'references/tool_basket_ref.png'}.items()}
board=json.loads((OUT/'storyboard.json').read_text())
units={u['id']:u for u in json.loads((OUT/'narration-units.json').read_text())}
base='Vertical 9:16, one static hand-painted watercolor illustration for a Chinese bedtime picture book, delicate washes and subtle paper grain. Use a fresh composition that illustrates this exact line; no panels, collages, split screen, text, letters, readable writing, captions, subtitles, watermark or border. Keep the key subject in the upper two thirds and lower quarter calm for subtitles. '
plant_lock='The same small red terracotta pot with a single rim stays on the right bedroom windowsill. It contains dark soil and exactly one young sunflower; never add another plant or flower. The current stage is exactly the one specified for this shot. The bedroom layout is fixed: bed on left, broad wooden window and sill on right, shelves and warm wood walls unchanged. '
for s in board['shots']:
 ids=[r['unit_id'] for r in s['source_ranges']]
 is_open=s['paragraph_id']=='p000'
 night=s['paragraph_id'] in {'p006','p007'}
 has_pipi='pipi' in s['characters']
 sleep=any(uid in {'p006_u04','p006_u05'} or uid.startswith('p007_') for uid in ids)
 refs=[]
 if has_pipi: refs += [R['pipi_id'], R['sleep'] if sleep else R['day']]
 refs.append(R['room_night'] if night else R['room_day'])
 # Stage-specific reference prevents the seedling appearing before the real reveal.
 all_text=''.join(units[uid]['text'] for uid in ids)
 if is_open and '第一片小叶子' in all_text or is_open and '嫩叶' in all_text:
  refs.append(R['pot_sprout'])
 elif s['paragraph_id']=='p001' or (s['paragraph_id']=='p002' and any(u in ids for u in ['p002_u01','p002_u02'])):
  refs.append(R['pot_empty'])
 else:
  refs.append(R['pot_sprout'])
 if any('PROP_SPATULA_01' in s['continuity_refs'] or 'PROP_BASKET_01' in s['continuity_refs'] for _ in [0]): refs.append(R['tools'])
 refs=list(dict.fromkeys(refs));assert len(refs)<=5,(s['id'],refs)
 wardrobe=''
 if has_pipi:
  wardrobe=('Pipi is the same warm-gray round-faced rabbit with a pink nose and naturally drooping long ears from the official identity reference. ' +
    ('Wear pale soft pajamas and the unchanged navy star sleep cap with a yellow pompom. ' if sleep else 'Wear a cream shirt, gray-blue short overalls and blue shoes from the official day outfit; the small yellow school backpack appears only when the line says he has just returned from school. '))
 # Protect stage ordering.
 stage=''
 if s['paragraph_id']=='p001': stage='There is no visible sprout yet: keep the soil flat and unbroken, with no green, crack, stem or leaf. '
 elif s['paragraph_id']=='p002' and any(u in ids for u in ['p002_u01','p002_u02']): stage='Only the first tiny central soil crack is visible; show no green sprout or leaves yet. '
 else: stage='The sprout has exactly one slender pale-green stem and a pair of tiny soft cotyledons, no mature leaves, no third leaf, no flower, and no large sunflower. '
 if is_open:
  stage='Opening teaser only: show the same small plant in a poetic standalone composition, no Pipi and no story-action duplicate composition. '
 prop=''
 if any('PROP_SPATULA_01' in s['continuity_refs'] for _ in [0]): prop='The plant-care tool is a single thin light-wood spatula with one smoothly rounded blunt tip. The nearby basket is a small woven straw basket; no metal or sharp blade. '
 if any('PROP_CLOD_01' in s['continuity_refs'] for _ in [0]): prop+='Show exactly one small dry hard soil clod beside the stem until it is moved; do not damage the stem or leaves. '
 if s['paragraph_id'] in {'p006','p007'}: prop+='The nature journal is a small closed/open paper notebook as specified in the action, with only a simple drawing of exactly two leaves and no readable writing. '
 if s['paragraph_id']=='p007': prop+='The orange carrot-shaped plush toy is held by Pipi in bed. The green star is only a faint watercolor memory motif near the blanket, never a speech or thought bubble. '
 prompt=base+plant_lock+wardrobe+stage+prop+s['visual_direction']+' Give Pipi a natural expression, eye direction, ear position and posture that fit this precise moment; do not copy a default sleepy or worried reference expression. Keep visual identity consistent with the supplied official images.'
 entry={'shot_id':s['id'],'title':s['title'],'prompt':prompt,'references_loaded':refs,'asset_ids':s['continuity_refs']}
 (OUT/'prompts'/f"shot_{s['id']:02}.json").write_text(json.dumps(entry,ensure_ascii=False,indent=2)+'\n')
 (OUT/'references'/f"shot_{s['id']:02}.json").write_text(json.dumps({'episode':'ep052','shot_id':s['id'],'referenced_image_paths':refs,'continuity_asset_ids':s['continuity_refs'],'characters':s['characters'],'wardrobe_ids':s['wardrobe_ids'],'image_source_manifest':f"images/shot_{s['id']:02}.source.json"},ensure_ascii=False,indent=2)+'\n')
 (OUT/'references'/f"cast_shot_{s['id']:02}.json").write_text(json.dumps({'shot_id':s['id'],'characters':s['characters'],'wardrobe':s['wardrobe_ids'],'formal_registry_file':'references/pipi_day_reference_manifest.json' if has_pipi else None,'actual_loaded_files':refs},ensure_ascii=False,indent=2)+'\n')
(OUT/'prompts/shot_prompts.json').write_text(json.dumps([json.loads(p.read_text()) for p in sorted((OUT/'prompts').glob('shot_*.json'))],ensure_ascii=False,indent=2)+'\n')
print('PROMPTS_READY',len(board['shots']),'max_refs',max(len(json.loads(p.read_text())['references_loaded']) for p in (OUT/'prompts').glob('shot_[0-9][0-9].json')))
