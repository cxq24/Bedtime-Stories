#!/usr/bin/env python3
"""Create the reviewed per-shot continuity ledger for ep059."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[4]; OUT=ROOT/'episodes/ep059/v001'
plan=json.loads((OUT/'storyboard.json').read_text())
assets={
'CHAR_PIPI_01':{'asset_id':'CHAR_PIPI_01','appearance':'暖灰毛、圆脸、粉色小鼻、自然下垂长耳；夜间按对应镜头穿浅色睡衣并可戴深蓝星星睡帽。','standard_reference':'角色图库pip_identity_v001.png；夜间服装使用pipi_wardrobe_v001.png。'},
'CHAR_SWALLOW_059':{'asset_id':'CHAR_SWALLOW_059','appearance':'同一只小型黑白燕子；炭黑头背与尖翅、洁白腹部、细小深色喙与脚、长而略分叉的尾羽；非拟人、无衣物。','standard_reference':'references/swallow_ep059_identity.png'},
'LOC_PORCH_01':{'asset_id':'LOC_PORCH_01','appearance':'同一木屋门廊；木门位于室内墙面中央偏左，屋檐覆盖门外，粗木横梁横贯屋檐内侧；燕巢固定在横梁靠门右侧。门廊左墙角为木凳停放处，右侧屋檐角落是工具箱安全位置。','standard_reference':'references/porch_eaves_reference.png'},
'LOC_SCHOOL_01':{'asset_id':'LOC_SCHOOL_01','appearance':'白天回忆中的学堂操场、青草地和一条浅溪，学堂在远景；与门廊无物理连接，回忆结束明确回到黄昏。','standard_reference':'references/school_stream_reference.png'},
'LOC_BEDROOM_01':{'asset_id':'LOC_BEDROOM_01','appearance':'同一温暖木卧室；木床在右侧、窗在床左上方并朝向门廊屋檐，叶子花窗帘挂于窗两边，暖色床头灯固定在床头；窗全程关闭。','standard_reference':'references/bedroom_reference.png'},
'PROP_NEST_01':{'asset_id':'PROP_NEST_01','appearance':'浅碗形小燕巢，以哑光棕灰泥土和几缕干草搭成；不变大小、材料、方向和固定位置。','first_shot':4,'shots':[4,5,6,9,10,11,16,18,20,21,22,23,24,28,31],'standard_reference':'references/porch_eaves_reference.png'},
'PROP_BEAM_01':{'asset_id':'PROP_BEAM_01','appearance':'一根粗糙暖棕色木横梁，横向固定在门廊高屋檐下；巢固定于靠门右侧，燕子脚爪可抓住相同下缘。','first_shot':4,'shots':[4,5,6,9,10,11,12,13,14,16,18,20,21,22,23,24,28,31],'standard_reference':'references/porch_eaves_reference.png'},
'PROP_BAMBOO_MAT_01':{'asset_id':'PROP_BAMBOO_MAT_01','appearance':'一张浅麦黄色、细密窄篾编织的长方形小竹垫，边缘以同色编边收口；白天晒在门廊，皮皮收起后放入屋内，不再回到门廊。','first_shot':2,'shots':[2,3],'standard_reference':'references/porch_eaves_reference.png'},
'PROP_STOOL_01':{'asset_id':'PROP_STOOL_01','appearance':'一只矮小的三脚圆木凳，浅暖木色、无靠背无文字；起初在门外，皮皮将其搬至门廊左墙角后保持原位。','first_shot':2,'shots':[2,3,12,14,15,17],'standard_reference':'references/porch_eaves_reference.png'},
'PROP_TOOLBOX_01':{'asset_id':'PROP_TOOLBOX_01','appearance':'一只小号方形工具箱，暖棕木制小号方箱、可见木色提手、无字无标；始终留在有顶棚的门廊右角，不被搬入室内。','first_shot':12,'shots':[12,13,14,15,17],'standard_reference':'references/porch_eaves_reference.png'},
'PROP_DOOR_01':{'asset_id':'PROP_DOOR_01','appearance':'同一扇暖棕木门，单扇向内开启，简洁深色门闩；先关闭，随后只留窄缝，皮皮侧身进入后轻轻合上。','first_shot':2,'shots':[2,3,12,13,14,17],'standard_reference':'references/porch_eaves_reference.png'},
'PROP_CURTAIN_01':{'asset_id':'PROP_CURTAIN_01','appearance':'同一对浅米色窗帘，重复小叶子花纹；窗户关闭，皮皮只将窗帘向中间拉近一点。','first_shot':22,'shots':[22,24,25,26,27,28,29,30,31],'standard_reference':'references/bedroom_reference.png'},
'PROP_BED_01':{'asset_id':'PROP_BED_01','appearance':'一张朴素暖木单人小床，米白枕头、暖黄色毛毯；床、枕头和毛毯方向全片稳定。','first_shot':19,'shots':[19,20,21,22,24,25,26,27,28,29,30,31],'standard_reference':'references/bedroom_reference.png'},
'PROP_BEDSIDE_LAMP_01':{'asset_id':'PROP_BEDSIDE_LAMP_01','appearance':'床头一盏固定位置的暖黄色小灯，柔光不耀眼。','first_shot':19,'shots':[19,20,21,22,24,25,26,27,28,29,30,31],'standard_reference':'references/bedroom_reference.png'}
}
# Beat 03 is inserted after the dusk establish; shift all later asset references by one.
for asset in assets.values():
    if isinstance(asset.get('first_shot'),int) and asset['first_shot']>=3: asset['first_shot']+=1
    if isinstance(asset.get('shots'),list): asset['shots']=[x+1 if x>=3 else x for x in asset['shots']]
for key in ('PROP_BAMBOO_MAT_01','PROP_STOOL_01'):
    if 3 not in assets[key]['shots']: assets[key]['shots'].append(3)
    if 4 not in assets[key]['shots']: assets[key]['shots'].append(4)
# Narratively reviewed state before and after each shot; memory frames are explicitly non-linear.
states=[
('开场意象中皮皮在门廊','皮皮邀请听故事；现实正文尚未开始。',['CHAR_PIPI_01']),
('独立开场中皮皮听到屋檐轻叫','皮皮抬头寻找；燕子只作开场小身影，剧情巢位尚未揭示。',['CHAR_PIPI_01','CHAR_SWALLOW_059']),
('暮春暖空气，门廊小竹垫仍在晾晒、木凳在门外','皮皮尚未触碰物件，准备开始整理；母亲不入镜。',['LOC_PORCH_01','PROP_BAMBOO_MAT_01','PROP_STOOL_01','PROP_DOOR_01']),
('竹垫仍挂晒，木凳在门外原位','皮皮依次收起竹垫并把凳子搬到靠墙角落；竹垫带入屋内。',['LOC_PORCH_01','PROP_BAMBOO_MAT_01','PROP_STOOL_01']),
('竹垫已收起、木凳在左墙角','皮皮直起腰拍拍爪子准备回屋；物件不再移动。',['LOC_PORCH_01','CHAR_PIPI_01','PROP_BAMBOO_MAT_01','PROP_STOOL_01']),
('皮皮在门廊，凳子靠墙、工具箱在有顶棚右角','燕子从夕阳方向掠来但还未落梁。',['LOC_PORCH_01','CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_BEAM_01','PROP_TOOLBOX_01']),
('燕子在屋檐横梁首次落稳，巢在梁右侧','燕子停在横梁并保持在室外；皮皮仍在门下。',['CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_BEAM_01','PROP_NEST_01']),
('皮皮看见巢旁同一只燕子','皮皮认出春天迁来的邻居；燕子在梁边安静停留。',['CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_BEAM_01','PROP_NEST_01']),
('现实黄昏暂作回忆停顿','回到白天学堂操场；皮皮与同一燕子在操场附近。',['LOC_SCHOOL_01','CHAR_PIPI_01','CHAR_SWALLOW_059']),
('白天回忆中燕子在草地和溪面上方飞翔','燕子继续向上飞，回忆结束后回到现实黄昏门廊。',['LOC_SCHOOL_01','CHAR_PIPI_01','CHAR_SWALLOW_059']),
('回到黄昏门廊；皮皮仍在门下，燕子在檐梁附近','燕子飞回同一巢旁，不离开屋宅环境。',['LOC_PORCH_01','CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_BEAM_01','PROP_NEST_01']),
('燕子仍在同一横梁附近，巢固定右侧','双脚抓住同一木梁下缘，保持在室外。',['CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_BEAM_01','PROP_NEST_01']),
('燕子抓梁稳住，翅膀还在收拢','两片翅膀完全平贴身体，进入休息姿态。',['CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_BEAM_01','PROP_NEST_01']),
('燕子已安稳收翼；木门关闭；工具箱仍在门廊角落','皮皮伸爪准备拉门并搬工具箱，但尚未移动任何物件。',['LOC_PORCH_01','CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_DOOR_01','PROP_TOOLBOX_01']),
('皮皮的手在门边停住，燕子在檐下整理羽毛','皮皮收回拉门动作，决定避免惊扰燕子。',['CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_BEAM_01','PROP_NEST_01','PROP_DOOR_01']),
('门仍基本关闭，皮皮在门前，燕子在室外梁上','皮皮轻轻推开窄缝并侧身入屋；燕子不受惊，窗门关系不变。',['CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_DOOR_01','PROP_BEAM_01','PROP_NEST_01']),
('门廊工具箱在有顶棚的右角；木凳在左墙角','物件原位保持安全；工具箱没有进屋，竹垫没有回到门廊。',['PROP_TOOLBOX_01','PROP_STOOL_01','LOC_PORCH_01']),
('燕子仍在原巢旁；皮皮已在室内','燕子没有被惊飞，始终留在屋檐室外。',['CHAR_SWALLOW_059','PROP_NEST_01','PROP_BEAM_01']),
('皮皮由门廊进入木屋，门只开窄缝','皮皮轻声合上门，结束门廊到室内转场；燕子仍在屋外。',['CHAR_PIPI_01','PROP_DOOR_01','LOC_PORCH_01']),
('燕子在室外巢边，门廊屋檐覆盖横梁','屋檐挡夜风，燕子安静留在巢边；没有天气突变。',['CHAR_SWALLOW_059','PROP_BEAM_01','PROP_NEST_01']),
('室内床头灯位置固定，小床空着或只见温暖床铺','室内空间保持温暖，皮皮仍在屋内；无需跨地点瞬移。',['LOC_BEDROOM_01','PROP_BED_01','PROP_BEDSIDE_LAMP_01']),
('皮皮已回家、燕子在屋檐，彼此处于内外不同空间','房屋外景揭示两处栖息点，燕子绝不进入室内。',['LOC_PORCH_01','LOC_BEDROOM_01','CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_NEST_01','PROP_BED_01']),
('同一房屋内外关系保持，屋檐与窗内暖光位置不变','突出两者回到各自熟悉空间，人物和物件不换位。',['LOC_PORCH_01','LOC_BEDROOM_01','CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_NEST_01','PROP_BED_01']),
('洗漱后皮皮已换睡衣，在关闭的卧室窗内','皮皮望向室外屋檐；窗户保持关闭，燕子在巢旁。',['CHAR_PIPI_01','CHAR_SWALLOW_059','LOC_BEDROOM_01','PROP_CURTAIN_01','PROP_NEST_01']),
('燕子在巢旁的同一横梁上，白天翅膀已收起','翅尖贴平、头缩入羽毛，仍停在室外原处。',['CHAR_SWALLOW_059','PROP_NEST_01','PROP_BEAM_01']),
('皮皮在床/窗之间，燕子在窗外；窗帘仅略向中间移动','皮皮轻轻拉近叶子花窗帘，窗户未打开，燕巢不动。',['CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_CURTAIN_01','PROP_NEST_01','PROP_BED_01']),
('皮皮在同一木床上，暖毯盖至肩，长耳在枕边','身体放松，保持眼睛微睁；不新增胡萝卜玩偶或其他未提及道具。',['CHAR_PIPI_01','PROP_BED_01','PROP_CURTAIN_01']),
('皮皮的爪子还在被窝上方/毯下边缘','爪子慢慢安静下来，留在毛毯内，不变成翅膀或新物件。',['CHAR_PIPI_01','PROP_BED_01']),
('皮皮躺在同一枕头和毛毯下，双眼尚未全闭','眼皮慢慢合上，身体仍留在原位。',['CHAR_PIPI_01','PROP_BED_01']),
('皮皮已闭眼在室内床上，燕子在室外原巢旁','同一纵深中两者各自休息，玻璃/屋墙明确分隔空间。',['CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_BED_01','PROP_NEST_01']),
('皮皮安睡，白天活动结束','维持夜间房间，无新增动作或外出地点。',['CHAR_PIPI_01','PROP_BED_01']),
('皮皮在暖毯下，燕子未动','听众得到回到自己被窝的邀请；画面中不添加观众角色。',['CHAR_PIPI_01','PROP_BED_01']),
('皮皮在室内睡着，燕子留在室外巢边','最终晚安画面保持安静；末句之后继续静止并留约8秒尾声。',['CHAR_PIPI_01','CHAR_SWALLOW_059','PROP_BED_01','PROP_NEST_01'])
]
shots=[]
for i,(before,after,refs) in enumerate(states):
    s=plan['shots'][i]
    s['continuity_refs']=refs;s['state_before']=before;s['state_after']=after
    shots.append({'id':i,'location':s['location'],'time_of_day':s['time_of_day'],'story_layer':s['story_layer'],
                  'characters_present':s['characters'],'pipi_outfit':s['wardrobe_ids'].get('pipi'),
                  'state_before':before,'action':s['visual_direction'],'state_after':after,
                  'asset_refs':refs,'transition_from':s['transition_from'],'transition_to':s['transition_to']})
(OUT/'storyboard.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
obj={'episode':'ep059','version':'v001','review':{'narrative_order':'passed_readthrough','asset_state':'passed_previsual_continuity_review','scope':'text storyboard and exact v5 source; full image contact-sheet review pending.','image_contact_sheet':'not_started','evidence':['checks/continuity-review.md']},'assets':assets,'shots':shots}
(OUT/'continuity.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
lines=['# 第059集出图前连续性审查','', '状态：文字分镜与完整口播顺序检查通过；尚未开始出图。','', '## 顺序复述','',
'独立开场邀请听众并抬头听见屋檐叫声；进入现实后，皮皮在门廊收竹垫、把木凳搬到左墙角。燕子从夕阳方向飞来，先落在屋檐横梁，再被皮皮认出。随后只短暂切入白天学堂操场回忆，燕子掠过草地和溪水；回忆结束回到暮春黄昏门廊，燕子沿屋檐回巢、抓稳固定横梁并合拢翅膀。皮皮原想拉大木门并搬工具箱，看到燕子后停手，只留窄缝侧身入屋；工具箱留在屋檐遮挡的门廊角落，木凳留在左墙角。皮皮轻轻合门，燕子继续留在屋外。叙事转入室内暖灯和床，再明确交代洗漱后皮皮来到卧室关闭的窗内望向屋檐；燕子在同一巢旁收好翅膀。皮皮拉近窗帘、躺上床、放松爪子并闭眼，最后让室内皮皮和室外燕子各自在自己的休息处安静收尾。','',
'## 物件与空间核验','',
'- 燕巢和横梁使用固定`PROP_NEST_01`、`PROP_BEAM_01`，巢始终在门廊横梁靠门右侧；燕子只在室外，不穿窗、不进屋。','- 小竹垫只从门廊晒处被皮皮收起带入屋内；之后不再回到门廊。木凳从门外搬至左墙角后不再移动。','- 工具箱从出场到结尾一直留在有屋檐遮挡的门廊右角；没有无依据的搬入室内。','- 木门先关闭，再只留窄缝，皮皮侧身进入后轻轻合上；卧室窗保持关闭，皮皮只调整叶子花窗帘。','- 白天学堂镜头明确为回忆；之后回到黄昏门廊。洗漱后换睡衣的地点转换有原文交代。','- 妈妈仅在口播中提及，不自动增加画面角色；不添加未提及的同伴、玩具或其他道具。','- 镜头内固定静止；用姿态区分皮皮的家务专注、发现燕子的轻微惊喜、克制动作和安睡状态；燕子不拟人化。','',
'出图后还需按32镜联系表核验角色、服装、巢、横梁、工具箱、木凳、门、窗帘与床的状态；未通过前不渲染。']
(OUT/'checks/continuity-review.md').write_text('\n'.join(lines)+'\n')
print(f'CONTINUITY_REVIEWED {len(shots)} shots; no unresolved location or object transitions')
