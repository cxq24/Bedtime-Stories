#!/usr/bin/env python3
"""Build ep059's complete text storyboard draft from exact v5 narration units."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[4]; OUT=ROOT/'episodes/ep059/v001'
units=json.loads((OUT/'narration-units.json').read_text())
# start/end are inclusive unit IDs, selected around actions and semantic changes.
beats=[
('邀请听故事','p000_u01','p000_u02','standalone_opening','独立开场插画：绘本式暮春门廊意象，皮皮面向观众温和邀请，耳朵自然抬起、目光明亮；不复用封面或后续剧情图。','皮皮表情友好期待，听众正要进入故事。','opening'),
('听见屋檐小叫声','p000_u03','p000_u03','standalone_opening','独立开场插画：从温暖门廊仰看屋檐，皮皮侧耳听见轻叫并抬头寻找；用小小黑白身影暗示小鸟，不复用后续剧情图。','片头中的皮皮好奇而安静，预告小鸟寻找休息处。','opening'),
('暮春傍晚门廊','p001_u01','p001_u01','reality','暮春傍晚同一木屋门廊的中近景，暖斜阳落在屋檐和木门上；竹垫仍挂在晒处，皮皮站在门边准备开始收拾。画面不展示门廊左墙地面角落，以免提前呈现尚未搬动的木凳。','皮皮神情平和，站在门廊内准备做事；用构图让凳子的原始位置看不见，母亲只在口播中被提及、不入镜。','porch'),
('收起竹垫并安顿木凳','p001_u02','p001_u03','reality','皮皮已把浅麦色编织小竹垫从晒处取下并折好拿在爪边，刚把同一矮木凳搬到左墙角落放稳；小竹垫与凳子两个结果都清楚可见。','皮皮专注平静，目光从竹垫落到刚放稳的凳子；凳子此后留在角落，竹垫随后带入屋内。','porch'),
('拍爪准备回屋','p001_u04','p001_u04','reality','竹垫已收起、木凳已在靠墙角落，皮皮直起腰拍拍小爪子，准备回屋；物件状态承接上一镜。','皮皮由做事转为准备离开，神情平和；不再次移动凳子或竹垫。','porch'),
('夕阳中的燕子飞来','p001_u05','p001_u05','reality','门廊屋檐下方的仰角，黑白小燕子从夕阳方向轻捷掠过，皮皮在下方听见叫声并抬眼；燕子尚未落梁。','燕子飞行迅捷，皮皮惊喜但克制，目光追随。','porch'),
('燕子落在高屋檐','p001_u06','p001_u06','reality','同一门廊木檐和横梁，小燕子第一次稳稳落到梁上；巢在梁的固定位置，皮皮仍在门下仰望。','燕子双翅刚收平衡，皮皮好奇仰头；保持燕子尺度小于皮皮头部。','porch'),
('认出新邻居燕子','p002_u01','p002_u01','reality','皮皮仰起圆圆小脑袋，看见春天搬来此处筑巢的小燕子；燕巢是同一泥与干草编成的浅碗形巢，固定在门檐横梁内侧。','皮皮眉眼微亮、神情认出后的欣喜；燕子停在梁边。','porch'),
('白天在学堂见过它','p002_u02','p002_u03','memory','清楚标示为白天回忆：学堂操场远景，皮皮穿灰蓝短背带裤和米色上衣，远远看见同一黑白小燕子张开尖翅。','皮皮带着回想的专注，燕子处于飞翔状态；不出现门廊夜景。','school_memory'),
('掠过草地和小溪','p002_u04','p002_u05','memory','回忆中的白天小燕子贴近绿草地和小溪飞掠，再高高飞起；连续自然景深，不做分格或拼贴。','燕子轻快高飞，翅尖舒展；水面与草地留出字幕低细节区。','school_memory'),
('燕子回到泥草小巢','p003_u01','p003_u01','reality','转回同一门廊黄昏，燕子从远处飞回固定泥草巢旁；屋檐横梁与巢的相对位置明确。','燕子速度变缓，目光落向巢；皮皮在门下安静看着。','porch'),
('小脚抓稳熟悉横梁','p003_u02','p003_u02','reality','燕子细小有力的双脚抓住同一根木横梁；巢在旁边原位。','燕子专注调整脚步，皮皮在下方不打扰。','porch'),
('翅膀安稳收在身侧','p003_u03','p003_u04','reality','同一横梁近景，燕子把白天张开的两片黑白尖翅顺势完全平贴身体两侧，站姿稳；巢仍在画面旁侧。','燕子动作由舒展转为安定，不拟人微笑；皮皮可在下方虚化但保持原位。','porch'),
('皮皮准备拉开木门','p003_u05','p003_u06','reality','门下的皮皮一只爪已伸向同一木门，另一侧门廊角落可见一只小工具箱；表现他原本准备把门拉大并搬箱的瞬间。','皮皮动作积极但尚未发出声响，目光在门和工具箱之间。','porch'),
('注意到燕子收羽','p004_u01','p004_u02','reality','皮皮抬眼看见高处燕子正在整理羽毛、准备睡觉，伸向门的爪子立刻停在半空。','皮皮由动作中的专注转为体贴克制，目光轻柔望向燕子；燕子安静理羽。','porch'),
('门只留一条窄缝','p004_u03','p004_u03','reality','皮皮轻轻把同一木门推开一条仅够自己侧身通过的窄缝，门仍基本关闭，屋檐下燕子不受惊。','皮皮屏息侧身，耳朵放低，动作轻柔；燕子仍留在梁上。','porch'),
('工具箱留在有顶棚处','p004_u04','p004_u05','reality','门廊角落的同一小工具箱留在屋檐遮挡处，木凳继续靠墙、竹垫已收起；皮皮没有伸手搬动。','画面表现安全安静的因果结果，不画工具箱进入屋内。','porch'),
('不惊扰刚落脚的小邻居','p004_u06','p004_u06','reality','由角落工具箱自然抬到屋檐上安静的小燕子，展示它仍留在巢旁、没有被惊起。','燕子平稳收翼，皮皮只在画面下缘轻轻退开。','porch'),
('轻步溜进屋内','p005_u01','p005_u01','reality','皮皮侧身穿过窄门缝进入同一木屋内侧，轻轻把木门合上；门外凳子和工具箱没有移动。','皮皮脚步放轻、神情温柔；角色地点由门廊转为室内，燕子仍在室外。','interior'),
('木屋檐替小燕子挡风','p005_u02','p005_u02','reality','黄昏至入夜，同一屋檐和泥草巢构成遮风处，燕子安稳伏在巢边，外面微风掠过叶梢。','燕子缩颈靠近巢，神态平静；不加雨露或暴风等原文没有的天气。','porch_night'),
('小木屋亮着床头灯','p005_u03','p005_u03','reality','室内同一小木屋，床头灯暖亮、柔软木床安静等待；皮皮已回到屋中。','温暖静谧，皮皮可在前景放轻脚步；床和灯位置固定。','interior'),
('飞鸟与小兔各有归处','p005_u04','p005_u04','reality','从门廊外侧看同一木屋的连贯空间：上方屋檐燕巢、下方窗内暖灯，皮皮已回到屋中；一幅连贯透视，不做拼贴。','鸟在室外、兔在室内，彼此互不打扰。','house_exterior'),
('回到熟悉安心的地方','p005_u05','p005_u05','reality','同一木屋在暮色中安定下来，燕子靠着屋檐下的巢，窗内灯光照着皮皮回家的身影；保持房屋、屋檐和窗的同一方向关系。','两者各回熟悉空间，神情安定。','house_exterior'),
('洗漱后从窗内望檐下','p005_u06','p005_u07','reality','转入同一卧室夜景，皮皮已洗漱并换浅色睡衣，站在室内窗边，悄悄望向能看见门廊屋檐的方向。','皮皮专注、轻声惊扰顾虑，身体靠近窗但窗户保持关闭。','bedroom'),
('燕子把翅尖贴好','p005_u08','p005_u09','reality','从窗内望向屋檐的视角，小燕子翅尖平整贴身，脑袋缩进羽毛，安静在原巢旁休息。','燕子眼睛半闭、身体松弛；不画成白天飞翔状态。','porch_night'),
('把叶子花窗帘拉近','p006_u01','p006_u02','reality','皮皮在同一卧室窗边轻轻拉近叶子花窗帘一点，为床边留下柔柔夜色；窗不打开，屋檐仍在窗外。','皮皮带着安心的小微笑，目光看着窗帘边缘，动作轻缓。','bedroom'),
('暖毯盖到肩头','p006_u03','p006_u03','reality','同一木床上皮皮躺好，暖黄色毛毯盖到肩头，两只长耳朵舒适放在米白枕边；窗帘位置连续。','皮皮神情柔和放松、眼睛仍微睁，身体自然躺卧。','bedroom'),
('小爪子在被窝里停稳','p006_u04','p006_u05','reality','被窝内皮皮的小爪子慢慢放松，停在暖毯下；以安静姿态呼应窗外燕子收起的翅膀，不把翅膀变成皮皮身上的道具。','皮皮从忙碌转为完全放松，爪子不再活动。','bedroom'),
('皮皮慢慢闭上眼睛','p007_u01','p007_u01','reality','同一枕头和暖毯位置，皮皮眼皮缓缓合上，特写自然安睡表情。','皮皮平静入睡，不夸张微笑；姿势保持连续。','bedroom'),
('屋檐下与屋里都在休息','p007_u02','p007_u03','reality','从屋檐外沿望入室内的同一纵深视角：近处屋檐燕巢，透过窗内可见皮皮在床上安静休息；鸟在室外、兔在室内，空间分隔清楚。','燕子与皮皮都保持熟睡姿态，构图为单一场景而非双格画面。','house_exterior'),
('一天的奔跑与飞行结束','p007_u04','p007_u04','reality','卧室安静夜景中皮皮已休息，窗外屋檐和夜空低调可见；画面温柔地结束忙碌一天。','无新动作，氛围安心，适合对听众轻声邀请。','bedroom'),
('邀请回到温暖被窝','p007_u05','p007_u05','reality','皮皮在暖黄色毛毯下安稳睡着，木窗与叶子花窗帘位置固定；以他的安睡回应听众回到被窝的邀请。','皮皮闭眼，长耳自然靠枕；身体安稳，情绪柔和。','bedroom_final'),
('轻声道晚安','p007_u06','p007_u06','reality','最后保持同一床、窗帘、屋檐与燕巢的关系，窗外燕子仍在巢旁；皮皮在暖毯下安睡，画面下方留字幕空间，末句后维持宁静夜色。','不增加动作或角色；两处休息都稳定，安静收尾。','bedroom_final'),
]
lookup={u['id']:u for u in units}; shots=[]
for i,(title,a,b,layer,direction,acting,scene) in enumerate(beats):
    # Select inclusive contiguous units by list position.
    ia=next(j for j,u in enumerate(units) if u['id']==a); ib=next(j for j,u in enumerate(units) if u['id']==b)
    selected=units[ia:ib+1]; assert selected[0]['id']==a and selected[-1]['id']==b
    text=''.join(u['text'] for u in selected)
    ranges=[{'unit_id':u['id'],'paragraph_id':u['paragraph_id'],'start_char':0,'end_char':len(u['text']),'text':u['text']} for u in selected]
    characters=[]; outfits={}
    # Explicit visual presence by frame; mentioned characters remain off-screen unless shown.
    visible_pipi={0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,18,21,22,23,25,26,27,28,29,30,31,32}
    visible_swallow={1,5,6,7,8,9,10,11,12,13,14,15,17,19,21,22,23,24,25,29,32}
    if i in visible_pipi: characters.append('pipi')
    if i in visible_swallow: characters.append('swallow_ep059')
    if 'pipi' in characters:
        outfits['pipi']='sleep_v001' if i in {23,25,26,27,28,29,30,31,32} else 'day_v001'
    shot={'id':i,'title':title,'paragraph_id':selected[0]['paragraph_id'],'source_ranges':ranges,'text':text,
          'scene_id':scene,'location':scene,'time_of_day':'白天回忆' if scene=='school_memory' else ('绘本开场' if scene=='opening' else '暮春黄昏至夜晚'),'story_layer':layer,
          'characters':characters,'wardrobe_ids':outfits,'visual_direction':direction,'acting_direction':acting,
          'continuity_refs':[],'state_before':'详见continuity.json逐镜状态表','state_after':'详见continuity.json逐镜状态表',
          'transition_from':None if i==0 else i-1,'transition_to':None if i==len(beats)-1 else i+1,
          'image_status':'planned','image':f'images/shot_{i:02d}.png','reference_manifest':f'references/shot_{i:02d}.json','motion':'fixed'}
    shots.append(shot)
assert ''.join(s['text'] for s in shots)==''.join(u['text'] for u in units)
plan={'episode':'ep059','title':'屋檐下的小翅膀','version':'v001','script_version':'v5','cover_title':'皮皮看见燕子','cover_title_lines':['皮皮看见','燕子'],
      'fps':25,'transition_s':0.96,'status':'draft_text_continuity_review_pending','shots':shots,'shot_count':len(shots),
      'source_script':'02_100集剧本/用户长稿v5/结构化JSON/ep059.json','timing_basis':'actual_audio','within_shot_motion':'none','cover_independent':True}
(OUT/'storyboard.draft.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
print(f'DRAFT {len(shots)} shots, exact source coverage {sum(len(s["text"]) for s in shots)} chars')
