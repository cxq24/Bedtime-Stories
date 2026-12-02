"""Make per-shot prompt and reference manifests from the locked continuity."""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parents[1]
REF = OUT / 'references'
board = json.loads((OUT / 'storyboard.json').read_text())
continuity = json.loads((OUT / 'continuity.json').read_text())
asset_refs = {
    'boots_reference.png': 'boots_reference.png',
    'garden_reference.png': 'garden_reference.png',
    'porch_reference.png': 'porch_reference.png',
    'entry_reference.png': 'bedroom_reference.png',
    'bedroom_reference.png': 'bedroom_reference.png',
}
base = (
    'VERTICAL 9:16 portrait aspect ratio, single full-bleed hand-painted watercolor illustration '
    'for a gentle Chinese children’s bedtime picture book, fine paper grain, soft pigment and rounded child-friendly shapes. '
    'New unique composition, one coherent location and instant, no split screen, panels, reference-sheet layout, letters, '
    'numbers, watermark, logo or border. Place all faces and story-critical actions mostly above the bottom quarter, '
    'with a low-detail foreground for future subtitles. Show only characters and props specified in the shot, and do not copy reference sheet poses or faces. '
)
styles = {
    'opening': 'A standalone illustrated preface in its own spring daylight palette, before the narrated events. ',
    'garden': 'Forest school back garden from reference: light timber school upper left, stone path, dark beds to left, small bench right and bamboo at back right. ',
    'porch': 'Same covered wooden porch from reference: deep teal wooden door; pale ventilated wooden shoe rack to its left, low bench on right, open sky to right, same evergreen rounded rectangular mat and pale-blue enamel basin to its left when in frame. ',
    'entry': 'Immediately inside the same teal cottage door: warm wood walls and floor, a little bench. The porch and garden remain outside; use the cream fuzzy slippers from the bedroom reference. ',
    'bedroom': 'Same warm timber bedroom from reference: bed head left, window in rear right, amber lamp, plain warm yellow blanket and orange carrot plush with a small green top and no face. Quiet slate-blue night outside. ',
}
def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
def unique(items):
    return list(dict.fromkeys(items))

group = board['shots'][4]['identity_and_wardrobe_paths']
sheet = Image.new('RGB', (1250, 450), '#f9eedb')
for i, filename in enumerate(group):
    im = ImageOps.contain(Image.open(filename).convert('RGB'), (246, 440))
    sheet.paste(im, (250 * i + (250 - im.width) // 2, (450 - im.height) // 2))
group_ref = REF / 'group_character_reference.png'
sheet.save(group_ref)
dump(group_ref.with_suffix('.source.json'), {'identity_and_wardrobe_sources': group, 'use': '仅供第04镜同时加载四个角色身份及皮皮白天服装'})

for s in board['shots']:
    i = s['id']
    sources = {a: continuity['assets'][a] for a in s['continuity_refs']}
    references = [str(group_ref)] if i == 4 else s['identity_and_wardrobe_paths'].copy()
    references += [str(REF / asset_refs[Path(obj['standard_reference']).name]) for obj in sources.values()]
    if s['scene_id'] == 'entry':
        references += [str(REF / 'porch_reference.png')]
    references = unique(references)
    assert len(references) <= 5 and all(Path(f).is_file() for f in references), (i, references)
    character_cues = ''
    if 'pipi' in s['characters']:
        character_cues += (
            'Pipi is the reference round-faced little warm-gray floppy-eared rabbit, pink nose, naturally long drooping ears, '
            'same gentle childlike proportions. Keep identity; follow this specific scene’s emotion, eyes, mouth, ears, posture and paw gesture. '
        )
        if s['scene_id'] == 'bedroom':
            character_cues += 'Pipi wears the reference navy star nightcap with yellow pompom and softly pale nightwear. '
        else:
            character_cues += 'Pipi wears the day-reference cream shirt and muted blue denim short overalls, no backpack and no sleep cap. '
            if s['scene_id'] == 'garden':
                character_cues += 'Use the episode reference yellow rubber rain boots replacing the reference blue shoes. '
            elif s['scene_id'] == 'porch':
                character_cues += 'After removing his boots Pipi has pale socked feet; the day-reference blue shoes are absent. '
            elif s['scene_id'] == 'entry':
                character_cues += 'The only slippers in the scene are Pipi’s cream fuzzy slippers, with rounded toes and no ears. '
    if 'goat_teacher' in s['characters']:
        character_cues += 'Adult goat teacher from reference: pale cream hair and muzzle, small curved horns, olive jacket, calm brows and gentle expression. '
    if 'rongrong' in s['characters']:
        character_cues += 'Rongrong is the reference round little light-brown bear with rounded ears and cream muzzle, dark olive vest. '
    if 'diandian' in s['characters']:
        character_cues += 'Diandian is the reference little warm gray-brown mole, low rounded body, tiny eyes, faint pink nose, light apron. '
    boot = ''
    if 'BOOTS_YELLOW_01' in sources:
        boot = (
            'Exactly one matching pair of child-size sunflower-yellow matte rubber rain boots, using the dedicated prop reference: '
            'thick round yellow rim, round toe, slightly deeper golden-ochre sole with three sets of chevron waves, '
            'no labels, buckles, handles or lining. A close view may crop one boot. '
        )
        if i in [1,2] or 11 <= i <= 16:
            boot += 'Several distinct small rounded brown splashes on the yellow toes and beside the outer top edge, never evenly patterned decorations. '
        elif 18 <= i <= 33 or i == 43:
            boot += 'The yellow upper surfaces are now clean. When the underside is actually facing us, only one subtle pale brown spot remains in one specific groove on the OUTER EDGE OF THE HEEL, everything else clean. '
    state = '画面严格按该时刻处理。' + s['state_after']['action_result']
    added = {
        3: 'Dark blue-gray soft rainy previous night; no daytime sunshine, no characters. Leave future trellis at planning stage.',
        4: 'Group sheet corresponds to one rabbit child, one goat adult, one little bear and one mole only; arrange them separately in the school approach. No duplicate poses or other characters.',
        6: 'Visual time insert before working. One clean boot already on a foot, one being donned; no spare boots.',
        11: 'Exactly two boots total, one still being removed and the other on the porch. No extra footwear.',
        20: 'The one tiny pale brown trace is visible as a narrow muted brown fragment lodged in a single groove at the heel edge, small but discernible. The matching other boot stands on the green mat.',
        32: 'Open wooden rack has a narrow horizontal rod at TOP for the cloth and one lower shelf, no solid upper shelf. One cloth alone, same cotton square and colored hem.',
        33: 'Exactly a pair of matching clean yellow boots stand neatly on the lower open shelf, and one pale thin cloth lies flat over the stretched top rail above.',
        34: 'No rain boots are worn or carried into the house. At the open threshold, Pipi slips feet into the same pale fuzzy slippers.',
        37: 'Slippers neatly together on the floor near the foot of the bed. Pipi is already in a nightcap as he climbs aboard.',
        43: 'No animal, only the covered porch at night. Exactly two matching clean yellow rain boots on the lower shelf, one cloth laid over the rail above. Do not duplicate the basin, cloth, or footwear.',
    }.get(i, '')
    prompt = ' '.join([base, styles[s['scene_id']], character_cues, boot,
                       'Shot composition and character performance in Chinese: ' + s['visual_direction'], state, added])
    dump(OUT / 'prompts' / f'shot_{i:02}.json',
         {'shot_id': i, 'title': s['title'], 'prompt': prompt, 'reference_paths': references,
          'references_loaded': [], 'continuity_asset_ids': s['continuity_refs']})
    dump(REF / f'shot_{i:02}.json',
         {'shot_id': i, 'identity_references': s['character_references'],
          'outfits': s['wardrobe_ids'], 'planned_reference_paths': references, 'state': 'planned'})
cover_refs = [*board['shots'][12]['identity_and_wardrobe_paths'],
              str(REF / 'boots_reference.png'), str(REF / 'porch_reference.png')]
cover_prompt = (
    base + styles['porch'] +
    'Distinct cover illustration. In a beautiful slightly diagonal medium close composition, child rabbit Pipi from identity ref '
    'in cream shirt and muted blue overalls is gently wiping the muddy toe of one of his bright yellow rain boots with '
    'a pale gray-beige damp cloth while the other yellow boot stands beside it. Two yellow boots total, '
    'a few round brown mud dots, warm light. His curious and focused eyes are on the boot, with a gentle tiny smile, '
    'naturally soft downward warm-gray ears and pink nose. Compose rabbit face and boots well above 55% height, '
    'and leave the lower half quiet to overlay a separately typeset cover title. No text in the illustration. No nightcap.'
)
dump(OUT / 'prompts/cover.json', {'prompt': cover_prompt, 'reference_paths': cover_refs, 'references_loaded': []})
for asset in continuity['assets'].values():
    actual = REF / asset_refs[Path(asset['standard_reference']).name]
    asset.update(standard_reference=str(actual.relative_to(OUT)), reference_status='reviewed',
                 standard_reference_sha256=hashlib.sha256(actual.read_bytes()).hexdigest())
dump(OUT / 'continuity.json', continuity)
