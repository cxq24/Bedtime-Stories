import hashlib, json
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
R={k:str((OUT/v).resolve()) for k,v in {
 'pipi_id':'references/pipi_identity_v001.png','day':'references/pipi_wardrobe_v001.png','sleep':'references/pipi_sleep_wardrobe.png',
 'old':'references/bedroom_wind_curtain_ref.png','new':'references/bedroom_moved_pot_ref.png','night':'references/bedroom_night_moved_ref.png'}.items()}
board=json.loads((OUT/'storyboard.json').read_text())
units={u['id']:u for u in json.loads((OUT/'narration-units.json').read_text())}
base=('Vertical 9:16, one single static hand-painted watercolor illustration for a gentle Chinese bedtime picture book, delicate washes and subtle paper grain. '
      'Illustrate this exact moment with a fresh composition; no panels, collage, split screen, text, letters, readable writing, subtitles, watermark or border. '
      'Keep faces and important objects in the upper two thirds and reserve a quiet low-detail subtitle area near the bottom. ')
room=('The exact same warm wooden bedroom is used in every interior shot: broad wooden window and long sill on the right, bed and small desk on the left, shelves high on the left, green spring trees outside. '
      'Only one pale green cotton curtain with tiny yellow leaf-and-flower print hangs from the left side of the window. ')
plant=('The same one short sunflower seedling remains in the same single-rim red terracotta pot. It has exactly four fresh green true leaves and one slender stem; no extra leaves, no flower, no oversized plant, no second potted plant. '
       'The pot is a small round pot, not a planter box, and has no saucer. ')
for s in board['shots']:
    ids=[r['unit_id'] for r in s['source_ranges']]
    has='pipi' in s['characters']
    night=s['paragraph_id'] in {'p007','p008'}
    if night: scene=[R['night']]
    elif s['id']<=21: scene=[R['old']]
    elif s['id']==22: scene=[R['old'],R['new']]
    else: scene=[R['new']]
    refs=([R['pipi_id'], R['sleep'] if night else R['day']] if has else [])+scene
    refs=list(dict.fromkeys(refs)); assert len(refs)<=4,(s['id'],refs)
    wardrobe=''
    if has:
        wardrobe=('Pipi is exactly the official warm-gray round-faced rabbit with pink nose and naturally drooping long ears. '
          +('He wears his official pale sleepwear and navy star sleep cap with yellow pompom. ' if night else 'He wears the official cream shirt, gray-blue short overalls and blue shoes; no backpack in this story. '))
    if s['id']<=2:
        state='This is a standalone p000 opening image, not a duplicate of a later story action. Show only the particular invitation moment specified. '
    elif s['id']<=21:
        state='Before the move: the pot is in the far-left sill corner close to the hanging curtain corner. The curtain can blow inward and lightly brush only the highest leaf; all four leaves remain attached and unbroken. '
    elif s['id']==22:
        state='During the move: Pipi lifts the whole pot from the far-left sill and slides it horizontally toward the middle-right sunny empty space. Show the pot in a plausible intermediate position; never move the seedling separately. '
    else:
        state='After the move: the pot is stably at the middle-right of the same sill, clearly separated from the curtain. The curtain still hangs on the left and may billow, but must not touch any leaf. '
    if s['id'] in (5,6,7): state+='Keep the puzzle on the small wooden desk on the left; Pipi puts the pieces down before walking to the window. '
    if s['id'] in (8,9,10,11,12): state+='At the original left-corner pot position, show the light patterned curtain and its soft lower cotton corner; never break or crush the plant. '
    if s['id'] in (20,21,22): state+='The yellow watering can shifts only enough to clear space; the green picture album stays on the sill left. Pipi cradles the pot base with both paws, never the leaves. '
    if s['id'] in (23,24,25): state+='The pot is already in the new position. The cloth wipes only a small water mark from the sill; the plant is untouched. The can is eventually beside the pot without crowding leaves. '
    if night: state+='The bedroom furniture and moved pot remain in their established positions. Only pillow moves a little toward Pipi; the same warm yellow blanket and orange carrot plush are present when mentioned. '
    prompt=base+room+plant+wardrobe+state+s['visual_direction']+' Expression, eye direction, ear position and posture should fit this exact line; do not copy the reference default expression. Keep the supplied official character identity and the established room layout.'
    entry={'shot_id':s['id'],'title':s['title'],'prompt':prompt,'references_loaded':refs,'asset_ids':s['continuity_refs']}
    (OUT/'prompts'/f"shot_{s['id']:02}.json").write_text(json.dumps(entry,ensure_ascii=False,indent=2)+'\n')
    manifest={'episode':'ep054','shot_id':s['id'],'referenced_image_paths':refs,'continuity_asset_ids':s['continuity_refs'],'characters':s['characters'],'wardrobe_ids':s['wardrobe_ids'],'composition_status':'planned'}
    (OUT/'references'/f"shot_{s['id']:02}.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    (OUT/'references'/f"cast_shot_{s['id']:02}.json").write_text(json.dumps({'shot_id':s['id'],'characters':s['character_references'],'wardrobe_ids':s['wardrobe_ids']},ensure_ascii=False,indent=2)+'\n')
counts=[len(json.loads((OUT/'prompts'/f"shot_{shot['id']:02}.json").read_text())['references_loaded']) for shot in board['shots']]
print(f"PROMPTS_READY {len(board['shots'])} max refs {max(counts)}")
