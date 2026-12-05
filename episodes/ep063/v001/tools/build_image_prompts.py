import json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[4];out=root/'episodes/ep063/v001';refs=out/'references'
plan=json.loads((out/'storyboard.json').read_text())
pipi=str((root/'03_素材与参数/角色参考图库/v4/初始化与转场评估_v001/角色原图/pipi_identity_v001.png').resolve())
pipiward=str((root/'03_素材与参数/角色参考图库/v4/初始化与转场评估_v001/角色原图/pipi_wardrobe_v001.png').resolve())
mimi=str((root/'03_素材与参数/角色参考图库/v4/初始化与转场评估_v001/角色原图/mimi_identity_v001.png').resolve())
scenes={'home_main':refs/'home_main_reference.png','home_evening':refs/'home_main_reference.png','porch':refs/'porch_reference.png','entry':refs/'home_main_reference.png','bedroom':refs/'bedroom_reference.png'}
for s in plan['shots']:
 r=[]
 if 'pipi' in s['characters']: r += [pipi,pipiward]
 if 'mimi' in s['characters']: r += [mimi]
 scene=scenes.get(s['scene_id'])
 if scene: r.append(str(scene.resolve()))
 if s['scene_id'] in ('home_main','home_evening','entry','opening'): r.append(str((refs/'bag_button_reference.png').resolve()))
 if s['scene_id']=='porch': r.append(str((refs/'home_main_reference.png').resolve()))
 assert len(r)<=5,(s['id'],r)
 prompt='Single full-frame 9:16 portrait watercolor children’s picture-book illustration, soft paper grain, calm muted palette, cinematic but gentle natural light. Reserve the lower 25 percent as uncluttered subtitle-safe area. No words, letters, captions, logos, watermark, border, panels, or collage. One coherent scene and perspective. '
 if 'pipi' in s['characters']:
  prompt+='Depict Pipi as the exact same small warm-gray rabbit child from identity reference: round face, pink nose, naturally drooping long ears. Day scenes use beige shirt, gray-blue short overalls and blue shoes; bedtime uses the starry sleep cap and sleep clothes from wardrobe reference. Keep proportions and face consistent; pose may differ. '
 if 'mimi' in s['characters']:
  prompt+='Depict exactly one Mimi, the same tiny warm gray-brown mouse from identity reference, round ears, fine whiskers and long thin tail; keep the muted gray-purple apron. Do not change species, face, size or outfit. '
 prompt+='Exact story composition: '+s['visual_direction']+' Acting: '+s['acting_direction']+' Continuity before/after: '+s['state_before']+' '+s['state_after']+' Preserve the same canvas satchel, button, loop, handkerchief and notebook from reference where shown. Follow reference for fixed character and location design; only include items required by this shot. '
 (out/'prompts'/f"shot_{s['id']:02d}.json").write_text(json.dumps({'episode':'ep063','shot_id':s['id'],'prompt':prompt,'references_loaded':r,'character_ids':s['characters'],'scene_reference':s['scene_id'],'status':'prompt_ready'},ensure_ascii=False,indent=2)+'\n')
 (refs/f"shot_{s['id']:02d}.json").write_text(json.dumps({'shot_id':s['id'],'reference_paths':r,'reference_sha256':{x:hashlib.sha256(Path(x).read_bytes()).hexdigest() for x in r},'status':'ready'},ensure_ascii=False,indent=2)+'\n')
print('PREPARED',len(plan['shots']),'prompts')
