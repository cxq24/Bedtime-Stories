import json
from pathlib import Path
root=Path(__file__).resolve().parents[4]; out=root/'episodes/ep061/v001'; units=json.loads((out/'narration-units.json').read_text())
groups=[(0,0),(1,1),(2,2),(3,4),(5,6),(7,8),(9,11),(12,13),(14,15),(16,17),(18,19),(20,21),(22,23),(24,25),(26,27),(28,29),(30,31),(32,33),(34,34),(35,36),(37,38),(39,40),(41,42),(43,44),(45,45),(46,46),(47,47),(48,48),(49,49),(50,50),(51,51),(52,52),(53,53),(54,54)]
meta=[
('邀请听故事','opening','绘本式独立开场：皮皮面向观众温和邀请，独立画面，不复用剧情图或封面。'),
('故事名小画笔洗好澡','opening','独立开场：木桌上的一支小画笔、清水杯与春日水彩画，暖色绘本构图。'),
('画笔画完后怎样收拾','opening','独立开场：皮皮看着画笔和春日画作思考，画面保持简洁，提出温和问题。'),
('美术课学习水彩','school','白天美术教室，皮皮听山羊老师介绍水彩与软毛画笔，黑板不出现文字。'),
('傍晚回家坐到画桌前','bedroom','同一卧室与画桌，左侧关闭的叶纹窗帘窗户、右侧木床；皮皮回家在桌前开始画画。'),
('画一幅春天橡树林','bedroom','桌上水彩纸出现春日橡树林，皮皮用软毛笔继续绘制，画纸平放。'),
('调出三种绿色画完最后叶子','bedroom','三格绿色调色盘、单支浅木柄画笔、画纸；皮皮落下最后一笔。'),
('舒一口气欣赏树林','bedroom','皮皮看着完成的水彩橡树林，神情满足；作品平放在桌上。'),
('准备洗漱时注意画笔','bedroom','皮皮放下画笔，注意到画笔尖上浅绿色残色与黏在一起的细软笔毛。'),
('回想山羊老师的提醒','school_memory','白天课堂回忆，唯一山羊老师温和提醒爱护画笔，皮皮在旁倾听。'),
('山羊老师提醒要给画笔洗澡','school_memory','课堂回忆中山羊老师温和提醒画完要清洗画笔，皮皮认真听讲。'),
('颜料干掉会损坏笔毛','school_memory','同一课堂回忆近景，山羊老师展示软毛笔，解释颜料干了会变硬，不出现文字。'),
('回到家端来清水杯','bedroom','切回傍晚画桌，皮皮拿来透明直筒玻璃杯，杯中清水；其他道具位置固定。'),
('轻轻把绿笔尖放入水中','bedroom','皮皮握浅木柄画笔，只将绿色笔尖轻轻浸入玻璃杯，不触杯底。'),
('顺着水流慢慢转笔','bedroom','透明杯近景，笔尖在水中缓慢旋转，初始一缕绿色扩散。'),
('绿色像小云彩散开','bedroom','水杯特写，柔和绿色颜料像云朵一样扩散，保持水彩绘本真实感。'),
('清水变成浅薄荷色','bedroom','杯中水呈极淡薄荷绿，皮皮专注观察，画笔仍握在手中。'),
('不按杯底也不乱搓','bedroom','皮皮轻柔握笔，笔尖悬在水中，不压杯底、不猛搓，画面表现耐心。'),
('沿着笔毛方向轻柔清洗','bedroom','只沿柔软笔毛方向轻轻晃动，绿色逐渐洗净；手势轻巧。'),
('在干净棉布巾上吸水','bedroom','皮皮把画笔提起，在折叠的白色吸水棉布巾上轻轻按干。'),
('笔尖干净重新聚拢','bedroom','单支水彩笔干净的奶油色笔毛近景，笔尖自然聚拢，不再有绿色。'),
('画笔平放在木笔架上','bedroom','浅木柄画笔平放于专用木笔架，笔尖悬空不被压弯；固定道具清晰。'),
('换清水并将杯放回木托盘','bedroom','透明杯换成清水，放回小木托盘；笔架与画纸位置不变。'),
('未干水彩画不急着收起','bedroom','皮皮望着仍微湿的画纸，没有将它放入画册，双手离开作品。'),
('床头灯照着平静的清水杯','bedroom_evening','床头灯亮起，照着桌角重新换好的清水杯与收好的画笔。'),
('让画作平放桌上晾干','bedroom','春日橡树林画平放在桌面自然晾干，旁边笔架、干净水杯和木托盘各归其位。'),
('床头灯照着桌角清水杯','bedroom_evening','夜晚床头灯温暖照亮画桌一角，干净清水杯静置在木托盘内。'),
('钻进被窝盖好暖黄毛毯','bedroom_evening','皮皮穿日常米色上衣和灰蓝短背带裤，无鞋，在木床上盖好暖黄色毛毯。'),
('洗净小爪子回到床边','wash','皮皮在家中洗手台洗净双爪，随后回到卧室床边，空间转换自然。'),
('盖上暖黄色毛毯','bedroom_evening','皮皮在同一木床躺好，暖黄色毛毯轻轻盖过认真画了一傍晚画的小手臂。'),
('抱好胡萝卜玩偶慢慢闭眼','bedroom_evening','皮皮在同一枕头与毛毯下抱着胡萝卜玩偶，轻轻闭眼。'),
('小小画家终于安心歇着','bedroom_evening','皮皮在暖黄毛毯里安静歇着，画笔留在桌上笔架中。'),
('画笔与小画家一同安歇','bedroom_evening','桌上笔架中的干净画笔与床上熟睡的皮皮同处一幅安静室内景，不做拼贴。'),
('留下好时光轻声晚安','bedroom_evening','皮皮安睡，画作平放晾干，桌上工具安稳收好；构图留出字幕区，静谧结束。')]
assert len(groups)==len(meta)
shots=[]
for i,((a,b),(title,scene,direction)) in enumerate(zip(groups,meta)):
 sel=units[a:b+1]; text=''.join(u['text'] for u in sel)
 ranges=[{'unit_id':u['id'],'paragraph_id':u['paragraph_id'],'start_char':0,'end_char':len(u['text']),'text':u['text']} for u in sel]
 characters=['pipi'] if i not in (1,14,17,19,20,21,23,24,25) else []
 if i in (3,9,10): characters=['pipi','goat_teacher']
 outfits={'pipi':'day_v001'} if 'pipi' in characters else {}
 shots.append({'id':i,'title':title,'paragraph_id':sel[0]['paragraph_id'],'source_ranges':ranges,'text':text,'scene_id':scene,'location':scene,'time_of_day':'白天回忆' if scene=='school_memory' else ('绘本开场' if scene=='opening' else '傍晚至夜晚'),'story_layer':'memory' if scene=='school_memory' else ('standalone_opening' if scene=='opening' else 'reality'),'characters':characters,'wardrobe_ids':outfits,'visual_direction':direction,'acting_direction':'表情和动作克制柔和，状态承接前镜；不添加口播未提及的动作、角色或道具。','continuity_refs':[],'state_before':'参见连续性状态表','state_after':'参见连续性状态表','transition_from':None if i==0 else i-1,'transition_to':None if i==len(groups)-1 else i+1,'image_status':'planned','image':f'images/shot_{i:02d}.png','reference_manifest':f'references/shot_{i:02d}.json','motion':'fixed'})
assert ''.join(s['text'] for s in shots)==''.join(u['text'] for u in units)
plan={'episode':'ep061','title':'小画笔洗好澡','version':'v001','script_version':'v5','cover_title':'皮皮洗画笔','cover_title_lines':['皮皮洗','画笔'],'fps':25,'transition_s':0.96,'status':'draft_text_continuity_review_pending','shots':shots,'shot_count':len(shots),'source_script':'02_100集剧本/用户长稿v5/结构化JSON/ep061.json','timing_basis':'actual_audio','within_shot_motion':'none','cover_independent':True}
(out/'storyboard.draft.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
print('DRAFT',len(shots),'shots; exact source coverage',sum(len(s['text']) for s in shots),'chars')
