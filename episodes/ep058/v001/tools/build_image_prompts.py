import json
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
board=json.loads((OUT/'storyboard.json').read_text())
refs=OUT/'references'
identity=Path('03_素材与参数/角色参考图库/v4/初始化与转场评估_v001/角色原图/pipi_identity_v001.png')
day=Path('03_素材与参数/角色参考图库/v4/初始化与转场评估_v001/角色原图/pipi_wardrobe_v001.png')
sleep=Path('03_素材与角色参考图库/v4/初始化与转场评估_v001/角色原图/pipi_sleep_v001.png')
sleep=refs/'pipi_sleep_reference.png'
def dump(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
for s in board['shots']:
    scene=s['scene_id']; has=bool(s['characters'])
    paths=[]
    if has: paths += [str(identity.resolve()),str((sleep if scene=='bedroom_night' else day).resolve())]
    if scene=='courtyard': paths += [str((refs/'yard_reference.png').resolve()),str((refs/'cardprops_reference.png').resolve())]
    elif scene=='bathroom': paths += []
    elif scene=='bedroom_night': paths += [str((refs/'bedroom_reference.png').resolve()),str((refs/'cardprops_reference.png').resolve())]
    elif scene=='bedroom':
        paths += [str((refs/'bedroom_reference.png').resolve()),str((refs/'cardprops_reference.png').resolve())]
        if s['id'] >= 33: paths += [str((refs/'cardprint_reference.png').resolve())]
    else: paths += [str((refs/'bedroom_reference.png').resolve()),str((refs/'leafschool_reference.png').resolve())]
    paths=list(dict.fromkeys(paths))[:5]
    if has:
        wardrobe=('浅色睡衣与深蓝星星睡帽、黄帽球。' if scene=='bedroom_night' else '米色上衣、灰蓝短背带裤、蓝布鞋；不要帽子或书包。')
        character='皮皮严格保持身份参考里的暖灰色圆脸小兔、粉鼻、自然下垂长耳和比例。'+wardrobe+' 本镜的视线、眉眼、嘴角、耳姿和身体姿态按当前台词描述单独表演。'
    else: character='本镜不出现角色。'
    prop='天然枫叶是红橙色，拓印颜色始终是草绿色；参考图中任何其他卡片上的图案颜色都不适用于本镜。'
    if s.get('prop_state'):
        prop+=' 道具连续状态：'+s['prop_state']
    if scene=='bedroom_night':
        prop+=' 已完成小卡片只作为卧室远处书桌上的小背景物，最多占画面宽度四分之一；不得出现在床上、床单上或前景，不得放大成画面主体。画面主体必须是床上穿睡衣的皮皮、毛毯和胡萝卜玩偶。'
    if scene=='opening':
        prop+=' 本镜是独立片头，不可复制封面，也不要展示最终完成的小屋画。'
    prompt=('一张竖屏9:16、温柔水彩绘本插画，细纸纹、柔和笔触。'+
            character+prop+
            f'地点：{s["location"]}。时段：{s["time_of_day"]}。本镜对应旁白：{s["text"]}。画面与动作：{s["visual_direction"]}'+
            '严格遵循同镜前后物件状态，画面单一时刻、静止构图。脸和主要道具安排在画面中上部，底部保留低细节字幕区。图片中不得出现文字、字母、logo、边框或拼贴。')
    entry={'shot_id':s['id'],'title':s['title'],'prompt':prompt,'reference_paths':paths,'references_loaded':[],'continuity_asset_ids':s['continuity_refs']}
    dump(OUT/'prompts'/f'shot_{s["id"]:02}.json',entry)
    dump(refs/f'shot_{s["id"]:02}.json',{'shot_id':s['id'],'character_references':s['character_references'],'wardrobe_ids':s['wardrobe_ids'],'planned_reference_paths':paths,'status':'planned'})
cover_refs=[str(identity.resolve()),str(day.resolve()),str((refs/'cardprint_reference.png').resolve()),str((refs/'bedroom_reference.png').resolve())]
prompt=('9:16竖屏，绘本水彩。封面独立场景，皮皮在卧室木书桌旁微微举起一张米色卡片，卡片左下印有一浅一深两片绿色三角枫叶，边缘小小弯顶树洞教室。皮皮暖灰兔、米色上衣灰蓝背带裤，眼神满意但平静。人物、卡片都置于画面上半部，底部一半留素雅木桌与背景，后期添加标题；不要在图里生成汉字、字母或印刷文字。')
dump(OUT/'prompts/cover.json',{'prompt':prompt,'reference_paths':cover_refs,'references_loaded':[]})
