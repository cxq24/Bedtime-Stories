"""Create the mandatory per-shot continuity state record for episode 058."""
import json
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
def read(name): return json.loads((OUT/name).read_text())
def write(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
board=read('storyboard.json')
assets=read('continuity.assets.draft.json')
texts={
'CARD_IVORY_01':'空白卡纸 → 左下第一道浅绿叶印 → 邻近第二道深绿印 → 空白上留树洞教室小画 → 平放桌上晾干。',
'MAPLE_LEAF_01':'院中地上 → 皮皮捡起 → 叶背涂草绿 → 翻面拓印 → 放下不用后擦干净 → 花盆旁。',
'BRUSH_GREEN_01':'桌面 → 轻蘸水和草绿颜料 → 涂叶背与补色拓印 → 放回书桌。',
'BRUSH_BROWN_01':'桌上备用 → 皮皮在留白边缘画树洞教室 → 放回桌面。',
'PALETTE_GRASS_GREEN_01':'书桌上空调色盘 → 少量挤入草绿颜料 → 保持原位直到叶片拓印完成。',
'LOC_PIPI_BEDROOM_01':'同一卧室同一书桌、右窗、左床和暖灯。皮皮傍晚制作卡片后，在同一卧室进入夜晚安睡。',
'LOC_HOME_COURTYARD_01':'傍晚同一小院，低篱、石径和靠墙陶花盆。皮皮只来此处捡叶，然后回卧室。',
'BLANKET_YELLOW_01':'卧室床上的同一条素暖黄色毛毯，最后盖到皮皮脚上。',
'CARROT_PLUSH_01':'胡萝卜玩偶起初在床上，最后被皮皮抱在臂弯。',
'LOC_BATHROOM_01':'整洁温暖的家庭小洗手间，白色陶瓷洗手池和素色毛巾架；只用于洗净颜料。'
}
for key,asset in assets.items():
    asset['visual_anchor']=texts[key]
    asset['reference_status']='planned'
rows=[]; previous=None
for s in board['shots']:
    i=s['id']; refs=s['continuity_refs']
    location=s['location']
    before={}
    after={}
    for aid in refs:
        if aid.startswith('LOC_'):
            after[aid]=location
        elif aid=='CARD_IVORY_01':
            after[aid]=('尚未绘制的厚米色卡纸在书桌右侧工作区' if i<7 else
                        '同一米色卡纸平放桌面，左下浅深两片绿叶印，右上保持米白留白' if i<25 else
                        '同一张卡片左下双叶印、边缘小树洞图，大块空白保留，桌面晾干')
        elif aid=='MAPLE_LEAF_01':
            after[aid]=('院中地上的一片红橙三角枫叶' if s['scene_id']=='courtyard' else
                        '皮皮手中或桌上的同一片三角枫叶，叶脉面用于涂色拓印' if i<30 else
                        '擦干后放在院落花盆旁')
        elif aid=='BRUSH_GREEN_01': after[aid]='细小浅棕柄绿颜料拓印刷，书桌上，必要时皮皮持用'
        elif aid=='BRUSH_BROWN_01': after[aid]='独立细棕柄画笔，只用于卡纸树洞画，使用后放回桌面'
        elif aid=='PALETTE_GRASS_GREEN_01': after[aid]='唯一白色小调色盘，少量草绿颜料留在盘中'
        elif aid=='BLANKET_YELLOW_01': after[aid]='暖黄色毛毯固定在床上，盖住皮皮脚'
        elif aid=='CARROT_PLUSH_01': after[aid]='橙色胡萝卜玩偶靠近皮皮臂弯'
        if previous and aid in previous['state_after']['assets']:
            before[aid]=previous['state_after']['assets'][aid]
        else: before[aid]='按本镜首个明确出现的剧本状态进入画面'
    row={'shot_id':i,'transition_from':s['transition_from'],'continuity_refs':refs,
         'state_before':{'location':previous['state_after']['location'] if previous else '独立片头',
                         'visible_characters':previous['state_after']['visible_characters'] if previous else [],
                         'assets':before},
         'state_after':{'location':location,'time_of_day':s['time_of_day'],
                        'visible_characters':s['characters'],'character_locations':{c:location for c in s['characters']},
                        'action_result':s['visual_direction'],'assets':after}}
    rows.append(row); s['state_before']=row['state_before']; s['state_after']=row['state_after']; previous=row
assert all(s['state_after']['assets'] for s in rows)
write('storyboard.json',board)
write('continuity.json',{'episode':'ep058','version':'v001','review':{
'narrative_order':'文字草案沿完整v5口播推进，片头独立，院落只用于拾叶，随后回到同一卧室书桌制作卡片并于夜间入睡。',
'asset_state':'文字状态草案核对同一卡纸和三角枫叶从捡取、拓印、停笔、完成小屋画到晾干归位；草绿画笔与棕色画笔分开登记。',
'image_contact_sheet':'待生成插画后逐镜复核。'},'assets':assets,'shots':rows})
print('CONTINUITY_READY',len(rows),'shots',len(assets),'assets')
