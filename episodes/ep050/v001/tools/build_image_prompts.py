#!/usr/bin/env python3
import json
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
R={k:str((OUT/v).resolve()) for k,v in {
'pipi_id':'references/pipi_identity_v001.png','pipi_day':'references/pipi_day_wardrobe.png','pipi_sleep':'references/pipi_sleep_wardrobe.png',
'tuan':'references/tuantuan_identity_v001.png','rong':'references/rongrong_identity_v001.png','yard':'references/winter_yard_snowman_ref.png','empty_yard':'references/winter_yard_empty_ref.png','room':'references/bedroom_scene_ref.png'}.items()}
board=json.loads((OUT/'storyboard.json').read_text()); entries=[]
base=('Vertical 9:16, one single static hand-painted watercolor storybook illustration for a quiet Chinese bedtime story, delicate washes, subtle paper grain, warm natural expression, consistent character proportions. No panel, no collage, no split screen, no text, no letters, no captions, no watermark, no border. Keep faces and key objects in the upper two thirds and lower quarter quiet for large subtitles. ')
for s in board['shots']:
 refs=[]
 if 'pipi' in s['characters']:
  refs.append(R['pipi_id']); refs.append(R['pipi_sleep'] if s['wardrobe_ids']['pipi']=='sleep_v001' else R['pipi_day'])
 if 'tuantuan' in s['characters']: refs.append(R['tuan'])
 if 'rongrong' in s['characters']: refs.append(R['rong'])
 empty_state=s['id'] in {2,3,4,5,6}
 refs.append(R['room'] if '卧室' in s['location'] or '床' in s['location'] or '屋' in s['location'] else (R['empty_yard'] if empty_state else R['yard']))
 refs=list(dict.fromkeys(refs)); assert len(refs)<=5,(s['id'],refs)
 identity=''
 if 'pipi' in s['characters']:
  identity+='Pipi is the same warm-gray round-faced rabbit with a pink nose and naturally drooping long ears; keep identity consistent with the loaded official references. '
  identity+=('Wear the unchanged navy star sleep cap with yellow pompom and soft pale sleepwear. ' if s['wardrobe_ids']['pipi']=='sleep_v001' else 'Wear the same pale yellow winter coat and blue winter shoes from the wardrobe reference, no backpack. ')
 if 'tuantuan' in s['characters']: identity+='Tuantuan is the same small squirrel as the official identity reference. '
 if 'rongrong' in s['characters']: identity+='Rongrong is the same small bear as the official identity reference. '
 lock='The snowman always consists of two white snowballs, a bright orange carrot nose, exactly two dark pinecone eyes, two twig arms, and exactly two small pinecones at its feet. The old cap is the same dark cranberry-red flannel cloth cap with one round wooden button at its front; never change color, shape, material or button. Keep the snowy cottage yard layout stable: gate on left, porch/cottage and warm bedroom window on right, snowman centered in yard. Never move the snowman indoors, cover it with a blanket or show it melting. '
 if s['id'] in {2,3,4}: lock='There is no snowman yet at this point. Absolutely no snowman, no finished snowman, cap, face, arms or pinecones in the yard. Show only the empty open yard and objects explicitly named in the shot. '
 elif s['id']==5: lock='Only two plain round snowballs are present, one stacked on the other to form the snowman body; no nose, eyes, arms, hat or pinecones yet. '
 elif s['id']==6: lock='The snowman has only two round snowballs, one orange carrot nose, exactly two dark pinecone eyes, and two twig arms; no hat or pinecone decorations at its feet yet. '
 extra=''
 if s['id']==1: extra='Use a close portrait crop of the snowman head and red flannel cap; button and cloth texture are clear, no Pipi, and do not copy the full wide reference composition. '
 if s['id']==13: extra='The same cranberry cap stays fully on the snowman head. Pipi gently adjusts its brim and turns the single round wooden button toward the warm bedroom window; never lift or remove the cap. '
 if s['id']==18: extra='Pipi is simply thinking beside the complete snowman in the real yard. No thought bubble, cloud, inset, imagined duplicate, blanket or hypothetical scene. Keep the snowman unchanged. '
 prompt=base+identity+lock+extra+s['visual_direction']+' Facial expression, eye direction and body pose should match this moment specifically; do not copy a neutral or sleepy reference expression. Use the loaded images only for identity, wardrobe and the exact yard/bedroom continuity; create a new composition for this shot.'
 entry={'shot_id':s['id'],'title':s['title'],'prompt':prompt,'references_loaded':refs,'asset_ids':s['continuity_refs']}
 entries.append(entry)
 (OUT/'prompts'/f"shot_{s['id']:02}.json").write_text(json.dumps(entry,ensure_ascii=False,indent=2)+'\n')
 (OUT/'references'/f"shot_{s['id']:02}.json").write_text(json.dumps({'episode':'ep050','shot_id':s['id'],'referenced_image_paths':refs,'continuity_asset_ids':s['continuity_refs'],'characters':s['characters'],'image_source_manifest':f"images/shot_{s['id']:02}.source.json"},ensure_ascii=False,indent=2)+'\n')
(OUT/'prompts/shot_prompts.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
print('PROMPTS_READY',len(entries),'max refs',max(len(x['references_loaded']) for x in entries))
