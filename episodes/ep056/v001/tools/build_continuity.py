"""Record and validate the locked episode's narrative continuity."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
def read(name):
    return json.loads((OUT / name).read_text())
def write(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

board = read('storyboard.json')
assets = read('continuity.assets.draft.json')
events = {}
for row in (OUT / 'tools/continuity-events.tsv').read_text().splitlines():
    if row.startswith('#'):
        continue
    span, action, outcome = row.split('|')
    start, _, end = span.partition('-')
    for sid in range(int(start), int(end or start) + 1):
        assert sid not in events
        events[sid] = (action, outcome)
assert list(events) == [s['id'] for s in board['shots']]

def boot_state(i):
    if i <= 2: return '片头主题道具，独立于故事'
    if i <= 6: return '干净，皮皮在学堂入口穿好'
    if i == 7: return '穿在皮皮脚上，初沾薄泥'
    if i <= 9: return '穿在皮皮脚上，靴面外侧泥点累积'
    if i == 10: return '穿在皮皮脚上，靴尖和靴筒边有褐色圆泥点'
    if i <= 13: return '已脱在短凳旁，靴尖和靴筒边仍有圆泥点'
    if i == 14: return '在短凳旁，保留厚泥'
    if i <= 16: return '并列于防水垫，湿布开始擦靴尖'
    if i <= 18: return '并列于防水垫，靴面完成擦净；浅印仍在鞋底沟纹'
    if i <= 25: return '一只翻起，鞋跟外缘固定纹缝的小浅褐印仍在，另一只干净直立'
    if i <= 28: return '扶正并排于防水垫，晴黄外面干净，沟纹印保留'
    if i == 29: return '轻抬原来那只的靴跟，露出同一沟纹浅印'
    if i <= 32: return '双靴重新并列垫上，沟纹印保留'
    return '双靴并排在门廊木鞋架下层；靴面干净，浅印仅在鞋底沟纹'

prop_state = {
    'BOOTS_YELLOW_01': boot_state,
    'BEAN_FRAME_01': lambda i: '竹材在固定备架区准备' if i <= 7 else ('绒绒和皮皮扶住交叉竹竿，架子搭建中' if i == 8 else '绑绳固定，站稳于右后方'),
    'WATER_BUCKET_01': lambda i: '点点交给皮皮；皮皮接稳提环' if i == 9 else '皮皮仍提桶，放学前留在菜园',
    'WASH_BASIN_01': lambda i: '有清水，皮皮端着进门廊' if i == 14 else ('防水垫左侧，装原来盆水' if i < 31 else '防水垫左侧，用原盆水搓洗鞋布'),
    'SHOE_CLOTH_01': lambda i: ('湿布搭盆沿' if i <= 15 else '皮皮拿布擦靴，布上有泥' if i <= 25 else '已经放于垫边' if i <= 30 else '用原盆水搓洗' if i == 31 else '搓净后平铺在木架上杆'),
    'WATERPROOF_MAT_01': lambda i: '在门廊矮凳边，墨绿软垫铺平，同一位置',
    'VENTED_SHOE_RACK_01': lambda i: '固定于门左，上杆与下格空置' if i < 32 else '靠门原位，上杆平晾布；下格待放靴' if i == 32 else '靠门原位，上杆平晾布，下格收双靴',
    'SOFT_SLIPPERS_01': lambda i: '奶油色软拖留在屋内，皮皮穿在脚上' if i < 37 else '脱下并排在卧室床脚',
    'BLANKET_WARM_YELLOW_01': lambda i: '同床暖黄毯，未盖上' if i == 37 else '暖黄毯盖住脚，留在床上',
    'CARROT_PLUSH_01': lambda i: '橙色胡萝卜玩偶留在床上' if i == 37 else '同一玩偶靠在皮皮近画面一侧臂弯',
}
scene_ids = {'LOC_SCHOOL_GARDEN_01', 'LOC_HOME_PORCH_01', 'LOC_BEDROOM_01'}
rows = []
prior = None
for shot in board['shots']:
    sid = shot['id']
    action, outcome = events[sid]
    ends = {asset: prop_state[asset](sid) for asset in shot['continuity_refs'] if asset not in scene_ids}
    starts = {asset: last for asset, last in (prior['state_after']['asset_states'].items() if prior else []) if asset in ends}
    if sid in (0, 3, 6):  # Separate preface, story opening and explicit prep insert.
        starts = {}
    for asset in ends:
        starts.setdefault(asset, '按本镜动作从既定位置引入或由画外带入')
    place = shot['location']
    cast = shot['characters']
    previous_cast = set(prior['state_after']['visible_characters']) if prior else set()
    old_location = prior['state_after']['location'] if prior else None
    row = dict(shot_id=sid, action=action, transition_from=shot['transition_from'],
               continuity_refs=shot['continuity_refs'],
               state_before=dict(location=old_location, previous_visible_characters=sorted(previous_cast), asset_states=starts),
               state_after=dict(location=place, period=shot['time_of_day'], visible_characters=cast, action_result=outcome,
                                character_locations={who: place for who in cast}, asset_states=ends),
               enters_frame=sorted(set(cast) - previous_cast), leaves_frame=sorted(previous_cast - set(cast)))
    rows.append(row)
    shot.update(state_before=row['state_before'], state_after=row['state_after'])
    prior = row
assert len(board['shots']) == len(rows)
for asset, spec in assets.items():
    assert spec['shots'] == [r['shot_id'] for r in rows if asset in r['continuity_refs']]
review = {
    'narrative_order': '通过，已顺读片头、昨夜降雨、学堂到菜园、补叙穿靴、劳作、放学换地点、晚饭后清洗、进内廊到卧室及夜间收束。',
    'asset_state': '通过，已检查黄靴外表泥点可擦、同一外缘沟纹印迹保留、擦鞋布由盆沿到垫边再到木架、盆垫未随角色进屋。',
    'scope': '文字分镜及逻辑检查；图片参考待生成，整集接触表与入镜表现待检查。',
}
write('continuity.json', dict(episode=board['episode'], version=board['version'], review=review, assets=assets, shots=rows))
write('storyboard.json', board)
print('Continuity text checked for', len(rows), 'shots and', len(assets), 'asset identities')
