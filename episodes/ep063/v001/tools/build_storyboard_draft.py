#!/usr/bin/env python3
"""Create ep063's complete pre-image storyboard from exact v5 narration units."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[4]; OUT=ROOT/'episodes/ep063/v001'
units=json.loads((OUT/'narration-units.json').read_text())
# Inclusive indices over the exact, ordered narration units. Every action change is retained.
groups=[(0,0),(1,1),(2,2),(3,3),(4,4),(5,5),(6,6),(7,8),(9,10),(11,12),(13,14),(15,16),(17,19),(20,21),(22,23),(24,24),(25,25),(26,26),(27,27),(28,28),(29,29),(30,30),(31,32),(33,33),(34,34),(35,35),(36,37),(38,39),(40,40),(41,42),(43,44),(45,45),(46,46),(47,48),(49,50),(51,51)]
meta=[
('邀请听故事','opening','独立片头：皮皮站在家门边面向听众，神情温和好奇，爪边只出现小挎包轮廓；不复用封面或剧情图。',['pipi'],'opening'),
('故事名圆纽扣的小位置','opening','独立片头静物：一只浅帆布挎包、一枚暖棕圆木纽扣和柔软扣环，构图如绘本标题意象，不复用后续画面。',[],'opening'),
('纽扣松了会放在哪里','opening','独立片头：皮皮低头看着桌上一只袋口未扣的小挎包，表情疑惑、耳朵微微抬起，预告谜题；独立绘本画面。',['pipi'],'opening'),
('皮皮最喜欢的小挎包','home_main','温暖木屋主屋，固定木桌在画面中央、门与矮木架在左后方。皮皮身旁放着帆布小挎包，神情喜爱、目光看包。',['pipi'],'reality'),
('挎包装着探索课用品','home_main','同一主屋木桌，皮皮介绍小挎包平时装放大镜和标本夹，是去森林学堂自然探索课最喜欢的装备；物品可整齐露在袋口。',['pipi'],'reality'),
('昨天圆木纽扣松脱','home_main','同一小挎包放在木桌上，暖棕圆木纽扣已从袋口脱开、松放在旁边；袋口对侧的软布环仍完整，明确呈现问题起点。',['pipi'],'reality'),
('米米下午来到皮皮家','home_main','同一主屋与木桌，米米小田鼠刚来到皮皮家，与皮皮相对站在桌边；皮皮略显担心，米米带着专注的友善神情。',['pipi','mimi'],'reality'),
('米米用麻线重新缝纽扣','home_main','同一桌位近景，米米用结实麻线把原来那枚暖棕圆木纽扣缝回同一袋口；皮皮在旁认真看着，纽扣位置与袋口正中锚点一致。',['pipi','mimi'],'reality'),
('纽扣缝稳后皮皮接过挎包','home_main','米米刚完成缝补、同一木纽扣端正牢靠。皮皮开心接过包，把干净方巾和小本子放入袋口，米米留在桌边。',['pipi','mimi'],'reality'),
('试着把软布扣环套上纽扣','home_main','皮皮捏住同一袋口另一侧的软布环，轻轻往木纽扣方向试套；包在桌前，米米在旁看着，皮皮神情期待。',['pipi','mimi'],'reality'),
('袋口被往下拉得紧紧的','home_main','皮皮试扣不顺，手仍拉着柔软扣环往下，帆布袋口明显绷紧；圆木纽扣的麻线仍牢固。皮皮眉眼转为疑惑。',['pipi','mimi'],'reality'),
('扣环勉强够到纽扣边沿','home_main','同一袋口特写：扣环紧绷地碰到纽扣边沿但未扣上，布口过鼓、线缝完好；不要画纽扣脱落。',['pipi'],'reality'),
('皮皮停手问米米','home_main','皮皮停止下拉，奇怪地眨眼并转向米米发问；手指松开拉力但仍靠近扣环，米米在旁耐心听。',['pipi','mimi'],'reality'),
('米米摸摸挎包肚子','home_main','米米凑近同一挎包，轻轻摸袋身检查，含笑摇头，温和解释不是扣环变小；皮皮看着她。',['pipi','mimi'],'reality'),
('方巾和小本子堆在袋口附近','home_main','从袋口略俯视：干净方巾与小本子被放在帆布袋内靠近开口的上层，撑得袋口鼓起；米米用眼神指出原因。',['pipi','mimi'],'reality'),
('鼓起的袋口挤住扣环','home_main','同一内装状态侧近景，方巾和小本子仍堆在袋口下方，袋口轮廓被顶得圆鼓；皮皮恍然看懂原因。',['pipi','mimi'],'reality'),
('把小挎包平放在桌面','home_main','米米示范将同一帆布挎包平平放到同一桌面；皮皮配合让袋口朝向自己和镜头，内容物仍在上层。',['pipi','mimi'],'reality'),
('把方巾和小本子轻轻往下推','home_main','米米一只小爪伸入同一袋口，把方巾和小本子沿袋身轻轻向包底推；皮皮扶稳包身，动作轻柔不拉扯纽扣。',['pipi','mimi'],'reality'),
('东西平整地坐到包底','home_main','同一袋内俯视，干净方巾和小本子现在平整叠放在宽敞包底，上方袋口不再被撑起；两人看着整理结果。',['pipi','mimi'],'reality'),
('包内物品坐稳','home_main','同一袋内俯视，方巾与小本子已经在宽敞包底坐稳，上方袋口留出空间。',['pipi','mimi'],'reality'),
('袋口自然而然松弛下来','home_main','切回同一桌面袋口近景，内容物留在底部，原本绷鼓的帆布袋口自然松弛，扣环恢复平缓弧度。',['pipi','mimi'],'reality'),
('扣环轻轻套上圆木纽扣','home_main','皮皮不再用力，只把同一软布扣环轻轻向下送，扣环自然套过同一暖棕木纽扣；米米在旁露出安心神情。',['pipi','mimi'],'reality'),
('小布环稳稳扣住纽扣','home_main','袋口正面清晰呈现扣环完整坐在纽扣上，帆布平整、麻线牢固，皮皮满意但克制地看着结果。',['pipi'],'reality'),
('皮皮摸摸光滑温润的纽扣','home_main','皮皮伸爪轻轻触摸同一圆木纽扣，神情满足，手指动作柔和；构图保留修好的扣环与袋口。',['pipi'],'reality'),
('暖棕纽扣映着傍晚灯光','home_evening','傍晚灯光落在同一暖棕圆木纽扣上，表面温润发亮；挎包安静在桌前，不出现真实月亮或新物件。',[],'reality'),
('小纽扣安静守着袋口','home_evening','继续同一挎包与纽扣，柔和傍晚光下纽扣如小小圆月亮，安静守着挎包入口。',[],'reality'),
('收拾桌面并在门廊道别','porch','从主屋连续转到门廊：皮皮和米米已把桌面整理干净，站在门前轻声道别；米米朝门外离开，皮皮留在门边。',['pipi','mimi'],'reality'),
('修补好的挎包挂在矮木架','entry','同一挎包保持闭合，挂在家门旁固定的矮木架上；米米已离开，皮皮仍在门内看着收好的包。',['pipi'],'reality'),
('洗漱后皮皮回到小木床','bedroom','夜间卧室，皮皮洗漱后回到固定木床边，床与暖黄毛毯位置稳定；人物已与米米分开。',['pipi'],'reality'),
('想起窍门把身体往下顺','bedroom','皮皮躺在同一床上，想起袋口变松的窍门，身体从绷着转为向床垫下方舒展，眼神安静思考。',['pipi'],'reality'),
('把暖黄毛毯被角理松','bedroom','皮皮轻轻理松同一暖黄毛毯的被角，不再拉紧；身体舒展，卧室光线安静温暖。',['pipi'],'reality'),
('胡萝卜玩偶与长耳朵放妥','bedroom','皮皮躺好，胡萝卜玩偶抱在怀里，两只长耳朵舒适地放在枕边，动作细致、神情放松。',['pipi'],'reality'),
('慢慢闭眼爪子松开','bedroom','皮皮在同一毛毯与枕头位置慢慢闭上眼睛，小爪子自然松开，不再抓握；安稳入睡。',['pipi'],'reality'),
('不必用力硬拽','bedroom','皮皮安静躺在床上，柔软松开的被角形成平顺舒适的线条；画面克制呈现放松主题，不出现字幕文字或新角色。',['pipi'],'reality'),
('把身体放平放软暖暖睡','bedroom','同一床上皮皮身体平顺放软，被角宽松，胡萝卜玩偶在怀里；温暖而安定的睡前画面。',['pipi'],'reality'),
('轻声道晚安','bedroom','最终镜头继续保持皮皮安睡、耳朵放稳、胡萝卜玩偶抱好，卧室宁静；末句后留静止尾声与字幕安全区。',['pipi'],'reality')]
assert len(groups)==len(meta),(len(groups),len(meta))
shots=[]
for i,((a,b),(title,scene,direction,characters,layer)) in enumerate(zip(groups,meta)):
    sel=units[a:b+1]
    text=''.join(u['text'] for u in sel)
    ranges=[{'unit_id':u['id'],'paragraph_id':u['paragraph_id'],'start_char':0,'end_char':len(u['text']),'text':u['text']} for u in sel]
    wards={}
    if 'pipi' in characters: wards['pipi']='day_v001' if scene not in ('bedroom',) else 'sleep_v001'
    if 'mimi' in characters: wards['mimi']='default_v001'
    shots.append({'id':i,'title':title,'paragraph_id':sel[0]['paragraph_id'],'source_ranges':ranges,'text':text,'scene_id':scene,'location':scene,'time_of_day':'独立片头' if scene=='opening' else ('夜晚' if scene=='bedroom' else ('傍晚' if scene=='home_evening' else '下午至傍晚')),'story_layer':layer,'characters':characters,'wardrobe_ids':wards,'visual_direction':direction,'acting_direction':'情绪与动作按本镜写实克制地表现；皮皮、米米各自视线和反应清晰，沿用固定角色外形，不复制参考图默认表情。','continuity_refs':[],'state_before':'参见continuity.json该镜状态','state_after':'参见continuity.json该镜状态','transition_from':None if i==0 else i-1,'transition_to':None if i==len(groups)-1 else i+1,'image_status':'planned','image':f'images/shot_{i:02d}.png','reference_manifest':f'references/shot_{i:02d}.json','motion':'fixed'})
assert ''.join(s['text'] for s in shots)==''.join(u['text'] for u in units)
plan={'episode':'ep063','title':'圆纽扣的小位置','version':'v001','script_version':'v5','cover_title':'皮皮扣好挎包','cover_title_lines':['皮皮扣好','挎包'],'fps':25,'transition_s':.96,'status':'draft_full_narration_coverage_continuity_review_pending','shots':shots,'shot_count':len(shots),'source_script':'02_100集剧本/用户长稿v5/结构化JSON/ep063.json','timing_basis':'actual_audio','within_shot_motion':'none','cover_independent':True}
(OUT/'storyboard.draft.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
print(f'DRAFT {len(shots)} shots; exact coverage {sum(len(s["text"]) for s in shots)} source chars; {sum(len(re.findall(r"[\u3400-\u9fff]",s["text"])) for s in shots)} Hanzi')
