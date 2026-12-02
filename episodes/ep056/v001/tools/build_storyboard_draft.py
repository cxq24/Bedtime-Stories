"""Build feasible shot ranges and per-shot continuity from the adopted v5 text."""
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parents[2]
sys.path.insert(0, str(ROOT / 'local'))
from character_references import resolve

def load(name):
    return json.loads((OUT / name).read_text())

def write(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

units = load('narration-units.json')
manifest = load('script.snapshot.json')
asset_specs = {
    '靴': ('BOOTS_YELLOW_01', '一双明黄色哑光橡胶儿童短雨靴；筒口为厚黄圆沿，无字无扣；圆靴头、略深赭黄色橡胶底，底面三组横向圆角波纹，鞋跟外缘同一小沟留浅褐印。', 'boots_reference.png'),
    '园': ('LOC_SCHOOL_GARDEN_01', '学堂后的小菜园，浅木学堂在后、入口矮木凳在右、中央碎石小径、左侧润泥土垄，右后侧立豆角竹架；春雨后晨光。', 'garden_reference.png'),
    '竹': ('BEAN_FRAME_01', '两侧斜竹竿撑起横杆的豆角架，浅蜂蜜色细竹、绿色绑绳，菜园右后固定；筹备时零散、劳作后立稳。', 'garden_reference.png'),
    '桶': ('WATER_BUCKET_01', '小号浅灰蓝镀锌桶，圆口、单拱提环，容量适合孩子，未添花纹；点点交给皮皮。', 'garden_reference.png'),
    '廊': ('LOC_HOME_PORCH_01', '同一家木门廊，浅木屋檐与矮凳，深青灰木门后通内廊；门左有通风鞋架，右侧开口看天。从傍晚转暖灯夜色。', 'porch_reference.png'),
    '盆': ('WASH_BASIN_01', '矮圆浅蓝搪瓷盆，细白盆沿；放在绿垫左侧，先清水后洗过泥布。', 'porch_reference.png'),
    '布': ('SHOE_CLOTH_01', '浅米灰方形棉鞋布，单条灰蓝织边；起初湿润，擦去厚泥，搓净后平晾。', 'porch_reference.png'),
    '垫': ('WATERPROOF_MAT_01', '矩形暗墨绿色防水软垫，四角微圆，放在短凳旁；简单素面，无复杂花纹。', 'porch_reference.png'),
    '架': ('VENTED_SHOE_RACK_01', '门左通风浅木架，顶端一根横杆晾巾，下面开放一层鞋格。', 'porch_reference.png'),
    '拖': ('SOFT_SLIPPERS_01', '一双浅奶油毛绒软拖鞋，圆头、低帮、无兔耳或文字；前段留室内，后放床脚。', 'entry_reference.png'),
    '寝': ('LOC_BEDROOM_01', '暖木卧室，床头靠左墙，右后低窗，床头小暖灯，枕在左上，床脚有留放软拖的位置。', 'bedroom_reference.png'),
    '毯': ('BLANKET_WARM_YELLOW_01', '同一条暖黄色软毛毯，平整简单无印花，床上覆盖皮皮双脚。', 'bedroom_reference.png'),
    '玩': ('CARROT_PLUSH_01', '橙色小胡萝卜布偶，顶端短绿叶，朴素无脸，始终贴皮皮近画面一侧的臂弯。', 'bedroom_reference.png'),
}
locations = {
    'opening': ('独立片头／绘本式门廊意象', '温柔春日光', 'standalone_opening'),
    'garden': ('森林学堂后的小菜园', '春雨刚过的上午', 'reality'),
    'porch': ('皮皮家的木门廊', '傍晚渐至夜间', 'reality'),
    'entry': ('皮皮家门槛内及通向卧室的内走道', '晚饭后、暖室内灯', 'reality'),
    'bedroom': ('皮皮家的卧室', '夜晚、暖灯和灰蓝夜窗', 'reality'),
}
# Unit number and local offset form a cursor. Each planned boundary is the
# beginning of a real phrase, keeping punctuation attached to its spoken clause.
shots = []
unit_number, offset = 1, 0
for row in (OUT / 'tools/shot-plan.tsv').read_text().splitlines():
    span, boundary, title, scene, cast, prop_keys, visual = row.split('|')
    first, last = map(int, (span.split('-') if '-' in span else [span, span]))
    assert first == unit_number, (row, unit_number, offset)
    u = units[last - 1]
    end = len(u['text']) if boundary == '-' else u['text'].index(boundary, offset if first == last else 0)
    ranges = []
    for no in range(first, last + 1):
        unit = units[no - 1]
        a = offset if no == first else 0
        b = end if no == last else len(unit['text'])
        assert a < b, (row, a, b)
        ranges.append(dict(unit_id=unit['id'], paragraph_id=unit['paragraph_id'], start_char=a, end_char=b,
                           paragraph_start_char=unit['start_in_paragraph'] + a,
                           paragraph_end_char=unit['start_in_paragraph'] + b, text=unit['text'][a:b]))
    unit_number, offset = (last + 1, 0) if boundary == '-' else (last, end)
    chars = [] if cast == '-' else cast.split(',')
    # Pipi's day-outfit reference remains stable. Its shoes are deliberately
    # replaced by the script-specific rain boots, then socked feet and slippers.
    outfits = {'pipi': 'sleep_v001' if scene == 'bedroom' else 'day_v001'} if 'pipi' in chars else {}
    refs = resolve(chars, outfits)
    number = len(shots)
    place, period, layer = locations[scene]
    if number == 3:
        period = '昨夜春雨'
    if number == 6:
        layer = 'reality_insert_prior_to_garden_work'
    if scene == 'porch' and number >= 14:
        period = '晚饭后'
    shot = dict(id=number, episode='ep056', script_version='v5', paragraph_id=ranges[0]['paragraph_id'],
                source_ranges=ranges, text=''.join(v['text'] for v in ranges), title=title, scene_id=scene,
                location=place, time_of_day=period, story_layer=layer, characters=chars,
                wardrobe_ids=outfits, character_references=refs['characters'],
                identity_and_wardrobe_paths=refs['referenced_image_paths'],
                continuity_refs=[asset_specs[k][0] for k in prop_keys.split(',')],
                visual_direction=visual, camera_motion='none',
                transition_from=number - 1 if number else None, timing_status='awaiting_measured_audio',
                actual_start_s=None, actual_end_s=None, visible_duration_s=None, image_status='not_generated',
                planned_image=f'images/shot_{number:02}.png')
    shots.append(shot)
assert unit_number == len(units) + 1 and offset == 0
assert ''.join(s['text'] for s in shots) == ''.join(u['text'] for u in units)
assert len(re.findall(r'[\u3400-\u9fff]', ''.join(s['text'] for s in shots))) == manifest['cn_characters']
assert all(s['story_layer'] == 'standalone_opening' for s in shots if s['paragraph_id'] == 'p000')
write('storyboard.draft.json', dict(episode='ep056', title=manifest['title'], version='v001', script_version='v5',
                                    cover_title='皮皮洗雨靴', cover_title_lines=['皮皮', '洗雨靴'], fps=25,
                                    transition_s=0.96, status='draft_complete', shots=shots))
objects = {}
for prop_id, anchor, ref in asset_specs.values():
    appearances = [s['id'] for s in shots if prop_id in s['continuity_refs']]
    objects[prop_id] = dict(asset_id=prop_id, visual_anchor=anchor, first_shot=appearances[0], shots=appearances,
                            standard_reference=f'references/{ref}', reference_status='planned')
write('continuity.assets.draft.json', objects)
print('Full draft:', len(shots), 'shots')
for s in shots:
    print(f"{s['id']:02}", s['title'], s['text'])
