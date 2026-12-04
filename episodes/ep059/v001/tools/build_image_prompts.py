#!/usr/bin/env python3
"""Prepare shot-specific image prompts and verified reference manifests."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[4]; OUT=ROOT/'episodes/ep059/v001'; REF=OUT/'references'
plan=json.loads((OUT/'storyboard.json').read_text()); cast=json.loads((REF/'episode_cast.json').read_text())
characters={c['id']:c for c in cast['characters']}
PIPI_ID=str((ROOT/characters['pipi']['identity_reference']).resolve())
PIPI_WARD=str((ROOT/characters['pipi']['wardrobe_reference']).resolve())
BIRD=str((ROOT/characters['swallow_ep059']['identity_reference']).resolve())
PORCH=str((REF/'porch_eaves_reference.png').resolve()); BED=str((REF/'bedroom_reference.png').resolve()); SCHOOL=str((REF/'school_stream_reference.png').resolve())
for s in plan['shots']:
    refs=[]
    if 'pipi' in s['characters']: refs += [PIPI_ID,PIPI_WARD]
    if 'swallow_ep059' in s['characters']: refs += [BIRD]
    if s['scene_id'] in ('school_memory',): refs += [SCHOOL]
    elif s['scene_id'] in ('bedroom','bedroom_final'): refs += [BED]
    elif s['scene_id'] in ('porch','porch_night','interior','house_exterior','opening'): refs += [PORCH]
    # Paired exterior/interior wide views use both anchors, still one coherent perspective.
    if s['scene_id']=='house_exterior': refs += [BED]
    assert len(refs)<=5,(s['id'],refs)
    style='Single full-page vertical 9:16 watercolor picture-book illustration, delicate paper grain, soft late-spring colors and cinematic but gentle natural lighting. Keep the lower 25 percent low-detail for readable subtitles. No text, letters, captions, logos, watermarks, frames, panels, or collage. One coherent perspective.'
    actor=[]
    if 'pipi' in s['characters']:
        wardrobe=s['wardrobe_ids'].get('pipi','day_v001')
        outfit=('light pajamas with the dark navy cap patterned with small yellow stars; no bag' if wardrobe=='sleep_v001' else 'beige shirt, gray-blue short overalls with visible straps and chest panel, and simple blue shoes; no backpack and no hat')
        actor.append(f"Pipi is the same small warm-gray rabbit child with a round face, pink nose, and naturally drooping long ears. Dress him in {outfit}. Preserve his identity, but give him only the expression and body language described for this shot; do not copy the reference pose or default sleepy/sad face.")
    if 'swallow_ep059' in s['characters']:
        actor.append('Show the same small swallow from its identity reference: charcoal-black crown/back and pointed wings, white belly, tiny dark beak and feet, long subtly forked tail; natural small bird proportions, non-anthropomorphic, no clothes or accessories.')
    loc=''
    if s['scene_id'] in ('porch','porch_night','interior','house_exterior','opening'):
        loc='The porch location reference fixes the same wooden door, roof overhang, horizontal beam, shallow nest attached to the beam on the door’s right, left wall corner for the small three-legged stool, and sheltered right corner for the wooden toolbox. Follow the exact state in this shot; do not copy a reference prop state if the action has changed it.'
    elif s['scene_id'] in ('bedroom','bedroom_final'):
        loc='The bedroom reference fixes bed at right, closed window at left facing the porch eaves, cream curtains with small green leaf pattern, cream pillow, warm yellow blanket, and one warm bedside lamp. Keep the same furniture positions and keep the window closed.'
    elif s['scene_id']=='school_memory':
        loc='The school memory reference fixes the distant school, green playground and shallow stream. Keep this clearly daytime and visually separate from the present-day porch.'
    acting=s.get('acting_direction','')
    prompt='\n\n'.join([style,*actor,loc,'Shot story and precise composition: '+s['visual_direction'], 'Acting and expression: '+acting, 'Continuity: '+s['state_before']+' Then '+s['state_after']])
    obj={'episode':'ep059','shot_id':s['id'],'prompt':prompt,'references_loaded':refs,'character_ids':s['characters'],'wardrobe_ids':s['wardrobe_ids'],'scene_reference':s['scene_id'],'status':'prompt_ready_pending_generation'}
    p=OUT/'prompts'/f"shot_{s['id']:02d}.json";p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
    man={'shot_id':s['id'],'characters':s['characters'],'wardrobe_ids':s['wardrobe_ids'],'reference_paths':refs,'reference_sha256':{x:hashlib.sha256(Path(x).read_bytes()).hexdigest() for x in refs},'location_reference':s['scene_id'],'status':'verified_ready_for_generation'}
    (REF/f"shot_{s['id']:02d}.json").write_text(json.dumps(man,ensure_ascii=False,indent=2)+'\n')
print(f'PREPARED {len(plan["shots"])} shot prompts with identity, wardrobe and scene references')
