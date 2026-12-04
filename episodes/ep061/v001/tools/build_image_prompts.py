import json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[4];out=root/'episodes/ep061/v001';refs=out/'references'
plan=json.loads((out/'storyboard.json').read_text())
pipi=str((root/'03_素材与参数/角色参考图库/v4/初始化与转场评估_v001/角色原图/pipi_identity_v001.png').resolve())
ward=str((root/'03_素材与参数/角色参考图库/v4/初始化与转场评估_v001/角色原图/pipi_wardrobe_v001.png').resolve())
scenes={'bedroom':str((refs/'bedroom_reference.png').resolve()),'bedroom_evening':str((refs/'bedroom_reference.png').resolve()),'opening':str((refs/'art_tools_reference.png').resolve()),'school':str((refs/'classroom_reference.png').resolve()),'school_memory':str((refs/'classroom_reference.png').resolve()),'wash':str((refs/'handwash_reference.png').resolve())}
for s in plan['shots']:
 r=[]
 if 'pipi' in s['characters']:r += [pipi,ward]
 if 'goat_teacher' in s['characters']:r += [str((refs/'goat_teacher_identity.png').resolve())]
 r += [scenes[s['scene_id']]]
 if s['scene_id'] in ('bedroom','bedroom_evening'):r += [str((refs/'art_tools_reference.png').resolve())]
 assert len(r)<=5
 prompt='Single full-page 9:16 portrait watercolor picture-book illustration, soft paper grain, calm spring palette, gentle warm natural lighting, cinematic composition. Keep lower 25 percent uncluttered for subtitles. No text, letters, captions, logos, watermark, borders, panels, or collage. One coherent perspective. '
 if 'pipi' in s['characters']:
  prompt += 'Pipi is the exact same small warm-gray rabbit child in the identity reference, round face, pink nose, naturally drooping long ears. Daytime clothes: beige shirt, gray-blue short overalls with straps and chest panel; no backpack, no hat, blue shoes only when standing. Preserve the established identity without copying reference pose. '
 if 'goat_teacher' in s['characters']:
  prompt += 'Show exactly one adult anthropomorphic goat art teacher from the identity reference, beige fur, small brown horns, sage cardigan and cream apron. No text or lettering. '
 prompt += 'Story image and precise composition: '+s['visual_direction']+' Acting: '+s['acting_direction']+' Continuity state: '+s['state_before']+' '+s['state_after']+' Keep only objects mentioned or shown in references; painting is a spring oak grove watercolor, one brush, clear rinse glass, three-green palette, folded white cotton cloth, simple wooden brush rest, small wooden tray. '
 (out/'prompts'/f"shot_{s['id']:02d}.json").write_text(json.dumps({'episode':'ep061','shot_id':s['id'],'prompt':prompt,'references_loaded':r,'character_ids':s['characters'],'scene_reference':s['scene_id'],'status':'prompt_ready'},ensure_ascii=False,indent=2)+'\n')
 (refs/f"shot_{s['id']:02d}.json").write_text(json.dumps({'shot_id':s['id'],'reference_paths':r,'reference_sha256':{x:hashlib.sha256(Path(x).read_bytes()).hexdigest() for x in r},'status':'ready'},ensure_ascii=False,indent=2)+'\n')
print('PREPARED',len(plan['shots']),'prompts')
