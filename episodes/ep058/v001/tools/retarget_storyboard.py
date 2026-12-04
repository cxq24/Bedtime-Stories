"""Apply episode-specific staging and prop states to all locked frames."""
import json
from pathlib import Path
OUT = Path(__file__).resolve().parents[1]
board_path = OUT / 'storyboard.json'
board = json.loads(board_path.read_text())

card_empty = '唯一一张干净的暖米色竖版卡纸仍完全空白，不可出现叶印、房子、字或多余卡片。'
one_light = '卡纸左下仅有一枚很浅的草绿色三角枫叶印，其他位置保持干净米白。'
two_leaves = '唯一卡纸左下有两枚相邻草绿色三角枫叶印，左边较浅、右边较深；右上方大面积留白，不能多印。'
final_card = '唯一卡纸左下是相邻的一浅一深两枚草绿色三角枫叶印，旁边边缘有一幅很小的棕色弯顶树洞教室画；右上方大面积保持干净米白，无文字。'
scenes = {
  'opening': ('卧室书桌的独立片头构图', '傍晚'),
  'courtyard': ('皮皮家有矮木围栏、石径和圆形陶花盆的小院', '傍晚'),
  'bathroom': ('温暖整洁的家庭洗手间小洗手池', '傍晚'),
  'bedroom': ('皮皮卧室木书桌，右侧木窗、左侧木床与暖色灯', '傍晚至夜间'),
  'bedroom_night': ('同一卧室床边，木床与暖色床头灯', '夜晚'),
}
directions = {
  0: '独立开场。皮皮坐在小书桌旁看着一张空白卡纸，抬眼朝观众露出温和邀请的微笑。桌上没有制作结果。',
  1: '独立标题静物：空白米色卡纸与一片天然红橙三角枫叶并排放在桌上，周围留白，不出现最终成品。',
  2: '独立问题静物近景：空白卡纸左下边放一片天然红橙三角枫叶，整张卡纸仍空白，画面安静好奇。',
  3: '书桌边的皮皮听说山羊老师明天生日，神情想到要准备礼物，桌上只有空白卡纸与文具。',
  4: '皮皮把一张空白卡纸轻轻摆在书桌中央，认真准备亲手做礼物，尚未开始作画。',
  5: '傍晚的卧室书桌全景，皮皮刚坐到椅子上，面前是空卡纸、空调色盘和天然枫叶。',
  6: '皮皮坐定后望向桌上的卡纸，准备开始制作；卡纸完全空白。',
  7: '皮皮在小院石径边弯腰捡起一片红橙三角枫叶，神情好奇，花盆在旁。',
  8: '手与叶子的近景，皮皮仔细观察被托起的枫叶背面，清晰凸起的叶脉可见。',
  9: '皮皮在白色调色盘里挤入一点柔和草绿色水彩，旁边空卡纸仍未使用。',
 10: '皮皮用小号圆头画笔蘸少许清水和草绿颜料，轻涂在枫叶背面；卡纸仍空白。',
 11: '皮皮把已经薄涂草绿色的枫叶翻面，准备拓印，动作轻柔。',
 12: '皮皮把涂色枫叶平放在空卡纸左下角，卡纸其他部分留白。',
 13: '皮皮用小爪子轻轻按住枫叶，再小心揭起，卡纸只出现刚形成的一枚浅绿叶印。',
 14: '卡纸左下显出第一枚浅浅的草绿色叶脉印，皮皮俯身观察。',
 15: '近景强调左下只有一枚朦胧浅绿三角枫叶印，像晨雾中的小树，其他纸面空白。',
 16: '皮皮没有失望，微笑着给叶背再添一点点草绿颜料；卡纸仍只有一枚浅印。',
 17: '皮皮把补过颜料的枫叶按在第一枚浅印旁边，专注拓印第二次。',
 18: '卡纸左下出现两枚相邻草绿叶印：一浅一深，皮皮欣喜观察；不出现房子。',
 19: '两枚相邻叶印的深浅层次清楚，空白纸面宽敞，皮皮露出惊喜赞赏的神情。',
 20: '皮皮欣赏两枚漂亮的叶印，神情兴奋，卡纸右上保持大片干净空白。',
 21: '皮皮再次举起天然枫叶，眼神期待，桌上卡纸左下为两片叶印。',
 22: '皮皮举着叶片打量整张大卡纸，像在想要不要继续拓印，纸面仍只在左下有两片叶印。',
 23: '皮皮想象把纸面铺满许多绿色叶子，构图仍只呈现真实卡纸上的两枚叶印，不额外生成印迹。',
 24: '皮皮举叶的爪子停在半空，低头望向卡纸右上大片留白，表情开始思考。',
 25: '皮皮俯视左下两枚叶印和它们右上方空白的关系，神情安静专注。',
 26: '卡纸细节：左下两枚草绿叶印，右上大片干净米白空白；皮皮的视线落在空白处。',
 27: '暖床头灯照亮卡纸留白，像安静的阳光草地；左下两枚叶印清晰，纸面不可添画。',
 28: '柔和灯光下，左下两片绿叶显得清新突出，右上米白空白宽阔。',
 29: '皮皮望着两枚叶印与大片空白，克制地没有继续盖印；桌面整洁。',
 30: '卡纸留白仍完整，两枚叶印清晰；画面用少量虚化的杂乱色彩作远处想象，不得覆盖卡纸。',
 31: '皮皮立刻停下举叶的小爪子，表情从兴奋转为领悟，卡纸保持两片叶印与大片空白。',
 32: '皮皮把枫叶放回桌上，拿起另一支细棕色画笔；绿色画笔留在一旁，卡纸尚无房子。',
 33: '皮皮用细棕画笔在空白边缘画一座小小弯顶树洞教室，两枚叶印仍在左下。',
 34: '成品卡片近景：两片绿叶守在小小树洞教室门前，上方宽阔明亮米白留白。',
 35: '皮皮看着完整的小卡片露出满意微笑；卡面只有一浅一深两片绿叶与小树洞教室，大片留白。',
 36: '皮皮轻轻放下画笔，卡片没有添满图案或文字，画面表现懂得适时停下。',
 37: '皮皮安静欣赏留白和简洁小画，神情温柔真诚；卡片保持最终状态。',
 38: '完成的卡片平放桌面，皮皮轻轻点头；构图清爽克制，绝不添加文字。',
 39: '皮皮在洗手间小洗手池前洗净爪子上的水彩，神情轻松，水槽与毛巾简洁。',
 40: '小院花盆旁，皮皮用软布擦净天然枫叶并把它放回陶花盆边，傍晚柔光。',
 41: '最终贺卡安静平放在卧室书桌上晾干，左下两片绿叶与小树洞教室，右上留白。',
 42: '夜晚皮皮爬上床，穿浅色睡衣和深蓝星星睡帽，盖好暖黄色毛毯，抱住胡萝卜玩偶。',
 43: '夜晚皮皮已躺好抱着胡萝卜玩偶，满足安宁，背景书桌上的小卡片仍平放晾干。',
 44: '皮皮闭上眼睛准备入睡，安稳抱着胡萝卜玩偶；远处书桌上的卡片隐约可见。',
 45: '安睡近景，皮皮闭眼微笑，画面留出柔和空白，暗示脑海里小屋旁开阔的空白。',
 46: '皮皮安静熟睡，暖黄色毛毯覆盖身体，房间简洁温暖。',
 47: '同一夜晚静谧卧室，皮皮平稳呼吸熟睡，暖灯柔和，画面开阔安静。',
 48: '皮皮抱着胡萝卜玩偶进入香甜睡眠，耳朵自然放松，夜色宁静。',
 49: '晚安结尾定格：皮皮安睡在暖黄色毛毯下，窗外深蓝夜色与柔和灯光。',
}

for shot in board['shots']:
    i = shot['id']
    scene = ('opening' if i <= 2 else 'courtyard' if i in {7, 8, 40}
             else 'bathroom' if i == 39 else 'bedroom_night' if i >= 42
             else 'bedroom')
    shot['scene_id'] = scene
    shot['location'], shot['time_of_day'] = scenes[scene]
    shot['visual_direction'] = directions[i]
    shot['wardrobe_ids'] = {'pipi': 'sleep_v001' if scene == 'bedroom_night' else 'day_v001'} if shot['characters'] else {}
    if i in range(0, 7):
        state = card_empty
    elif i in range(7, 14):
        state = card_empty
    elif i in {14, 15, 16, 17}:
        state = one_light
    elif i in range(18, 33):
        state = two_leaves
    elif i in range(33, 40):
        state = final_card
    elif i >= 41:
        state = final_card
    else:
        state = two_leaves
    shot['prop_state'] = state
    if i == 39:
        shot['prop_state'] = '贺卡留在卧室书桌晾干，本镜洗手间不出现卡片。'
    elif i == 40:
        shot['prop_state'] = '贺卡留在卧室书桌晾干，本镜只出现擦干净后放回花盆旁的同一片枫叶。'
    if scene in {'bedroom', 'bedroom_night'}:
        shot['continuity_refs'] = ['LOC_PIPI_BEDROOM_01', 'CARD_IVORY_01']
        if i in range(7, 34): shot['continuity_refs'] += ['MAPLE_LEAF_01', 'BRUSH_GREEN_01', 'PALETTE_GRASS_GREEN_01']
        if 32 <= i <= 38: shot['continuity_refs'] += ['BRUSH_BROWN_01']
        if i >= 42: shot['continuity_refs'] += ['BLANKET_YELLOW_01', 'CARROT_PLUSH_01']
    elif scene == 'courtyard':
        shot['continuity_refs'] = ['LOC_HOME_COURTYARD_01', 'MAPLE_LEAF_01']
    elif scene == 'bathroom':
        shot['continuity_refs'] = ['LOC_BATHROOM_01']
    else:
        shot['continuity_refs'] = ['CARD_IVORY_01', 'MAPLE_LEAF_01']
    shot['story_layer'] = 'standalone_opening' if i <= 2 else 'reality'

payload = json.dumps(board, ensure_ascii=False, indent=2) + '\n'
board_path.write_text(payload)
(OUT / 'storyboard.draft.json').write_text(payload)
assets_path = OUT / 'continuity.assets.draft.json'
assets = json.loads(assets_path.read_text())
assets['LOC_BATHROOM_01'] = {
  'asset_id': 'LOC_BATHROOM_01',
  'visual_anchor': '整洁温暖的家庭小洗手间，固定一只白色陶瓷洗手池与素色毛巾架。',
  'first_shot': 39, 'shots': [39],
  'standard_reference': None, 'reference_status': 'planned'
}
assets_path.write_text(json.dumps(assets, ensure_ascii=False, indent=2) + '\n')
print('Retargeted 50 shots with episode-specific staging and card states.')
