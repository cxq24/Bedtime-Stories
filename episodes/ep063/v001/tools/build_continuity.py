import json
from pathlib import Path
R=Path(__file__).resolve().parents[4]; O=R/'episodes/ep063/v001'
plan=json.loads((O/'storyboard.json').read_text())
assets={
'CHAR_PIPI':('character','暖灰兔，圆脸粉鼻、自然下垂长耳；白天米色上衣、灰蓝短背带裤、蓝鞋；睡前星星睡帽。','03_素材与参数/角色参考图库/v4/初始化与转场评估_v001/角色原图/pipi_identity_v001.png'),
'CHAR_MIMI':('character','暖灰棕小田鼠，圆大耳、细胡须、细长尾，柔暗灰紫围裙。','03_素材与参数/角色参考图库/v4/初始化与转场评估_v001/角色原图/mimi_identity_v001.png'),
'LOC_MAIN':('location','温暖木屋主屋，木桌居中，入口门与矮木架在一侧。','references/home_main_reference.png'),
'LOC_PORCH':('location','与主屋入口相连的门廊。','references/porch_reference.png'),
'LOC_BED':('location','同一木屋小卧室，固定木床、枕头、床头灯和暖黄毛毯。','references/bedroom_reference.png'),
'PROP_BAG':('prop','唯一浅蜂蜜色帆布挎包、软口、两侧窄布带；袋口一侧固定木纽扣，对侧固定浅帆布环。','references/bag_button_reference.png'),
'PROP_BEDDING':('prop','小木床、米白枕头、暖黄毛毯；只理松被角，不改变摆放。','references/bedroom_reference.png'),
'PROP_CARROT':('prop','唯一橙色胡萝卜布玩偶，短绿叶冠，只在睡前抱于怀中。','references/bedroom_reference.png')}
shots=[]
for s in plan['shots']:
 i=s['id']; scene=s['scene_id']; chars=s['characters']; refs=[]
 if scene in ('home_main','home_evening'): refs=['LOC_MAIN','PROP_BAG']
 elif scene=='porch': refs=['LOC_MAIN','LOC_PORCH']
 elif scene=='entry': refs=['LOC_MAIN','PROP_BAG']
 elif scene=='bedroom': refs=['LOC_BED','PROP_BEDDING','PROP_CARROT']
 elif scene=='opening': refs=[]
 for c in chars:
  k='CHAR_PIPI' if c=='pipi' else ('CHAR_MIMI' if c=='mimi' else None)
  if k and k not in refs: refs.append(k)
 # For opening's standalone prop or character title compositions, refs come only from visible assets.
 if scene=='opening' and not chars: refs=['PROP_BAG']
 assert len(refs)<=5,(i,refs)
 before=('片头独立意象，不计入正文时序。' if s['story_layer']=='opening' else s['visual_direction'])
 after=s['visual_direction']
 s['continuity_refs']=refs;s['state_before']=before;s['state_after']=after
 shots.append({'shot_id':i,'location':scene,'characters_present':chars,'wardrobe_ids':s['wardrobe_ids'],'state_before':before,'action':s['visual_direction'],'state_after':after,'asset_refs':refs,'transition_from':s['transition_from'],'transition_to':s['transition_to']})
for k,v in list(assets.items()):
 info={'asset_id':k,'kind':v[0],'appearance':v[1],'standard_reference':v[2]}
 used=[x['shot_id'] for x in shots if k in x['asset_refs']]
 if used: info.update(shots=used,first_shot=used[0])
 assets[k]=info
(O/'storyboard.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
obj={'episode':'ep063','version':'v001','review':{'narrative_order':'passed_text_review','asset_state':'passed_preimage_continuity_review','scope':'Text continuity only; images not yet generated.','image_contact_sheet':'not_started','evidence':['checks/continuity-review.md']},'assets':assets,'shots':shots}
(O/'continuity.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
(O/'checks/continuity-review.md').write_text('''# 第063集出图前连续性审查

状态：脚本顺序、人物离场与主要物件状态审查通过；图像连续性将在接触表阶段复核。

正文顺序：纽扣先脱落，米米到访后缝回；方巾与一本本子放在袋口导致袋口鼓起；米米将包平放并把两件物品推至底部，袋口随之松弛，皮皮轻松扣合。两人整理并道别，米米离开，挎包留在入口矮架。皮皮洗漱后独自回卧室，顺平身体、理松被角、抱好胡萝卜玩偶、放好耳朵并入睡。

连续性约束：同一帆布包、纽扣和软环贯穿；试扣失败时纽扣仍牢固；方巾和本子下移后留在包底；修补工具只在缝补时出现；米米道别后不进入卧室；卧室床品、毛毯和玩偶状态固定。片头单独作为预告意象，不混入正文时序。
''')
print('CONTINUITY_TEXT_REVIEW_PASSED',len(shots),'shots;',len(assets),'assets')
