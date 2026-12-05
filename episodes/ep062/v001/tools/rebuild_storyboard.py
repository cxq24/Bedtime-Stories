import json
from pathlib import Path
root = Path(__file__).resolve().parents[4]
out = root / 'episodes/ep062/v001'
units = json.loads((out / 'narration-units.json').read_text())
script = json.loads((out / 'script.snapshot.json').read_text())
groups = [[0, 0], [1, 1], [2, 2], [3, 3], [4, 4], [5, 6], [7, 8], [9, 9], [10, 10], [11, 11], [12, 12], [13, 14], [15, 15], [16, 16], [17, 17], [18, 19], [20, 20], [21, 21], [22, 23], [24, 24], [25, 25], [26, 26], [27, 28], [29, 30], [31, 31], [32, 32], [33, 33], [34, 34], [35, 35], [36, 37], [38, 39], [40, 41], [42, 43], [44, 44], [45, 46], [47, 47], [48, 48], [49, 50], [51, 52], [53, 53]]
titles = ['准备听故事了吗', '拼图留到明天', '没有拼完的拼图', '绒绒送来一盒拼图', '开满鲜花的森林小花园', '晚饭后铺开拼图，开始尝试', '先把直边边框拼起来', '绿草地和小木桥连在一起', '一片一片仔细比对', '花园大半显现出来', '花丛旁还留着一个小角落', '夜深了，皮皮眼睛有点酸', '月亮已经升到半空', '手边还剩十几片花丛拼图', '弯曲卡口像没找到钥匙的小门', '继续拼完要熬夜，眼睛会累', '肯定要熬很晚，眼睛会累', '要把大半花园拆散吗', '已经拼好的成果太可惜', '坐着想出两全其美的办法', '从书架底层抽出平整木板', '把木板放在地垫旁', '托起整片花园，轻轻移到木板', '把剩下的木片捡起来', '余片整齐放进小木盒', '盒子摆在大木板旁边', '不用熬夜也不用拆掉成果', '花园入口留到明天继续', '放学回来还能接着拼', '找来软棉布，轻轻盖住一角', '给未完成的小花园道晚安', '没做完的事情也能稳稳收好', '小爪子不忙了，肩膀也放松', '钻进被窝抱好胡萝卜玩偶', '缺角在软布下安静等明天', '小花园耐心等待明天', '床温柔地接住皮皮', '今天没做完的事可以留到明天', '把喜欢的事稳稳放好，今晚好好休息', '晚安']
assert len(groups) == len(titles) == 40
off = {}
pcur = {p['id']: 0 for p in script['narration_paragraphs']}
bases = {}
n = 0
for p in script['narration_paragraphs']:
    bases[p['id']] = n
    n += len(p['text'])
for u in units:
    a = bases[u['paragraph_id']] + pcur[u['paragraph_id']]
    off[u['id']] = (a, a + len(u['text']))
    pcur[u['paragraph_id']] += len(u['text'])
shots = []
for i, ((a, b), title) in enumerate(zip(groups, titles)):
    sel = units[a:b + 1]
    text = ''.join((u['text'] for u in sel))
    pid = sel[0]['paragraph_id']
    ranges = []
    for u in sel:
        x, y = off[u['id']]
        ranges.append({'unit_id': u['id'], 'paragraph_id': u['paragraph_id'], 'start_char': 0, 'end_char': len(u['text']), 'paragraph_start_char': x, 'paragraph_end_char': y, 'text': u['text']})
    chars = [] if i in (1, 4, 8, 9, 10, 13, 14, 23, 33) else ['pipi']
    if i == 3:
        chars = ['pipi', 'rongrong']
    if i in [0, 2]:
        chars = ['pipi']
    scene = 'opening' if i < 3 else 'memory_gift' if i in [3, 4] else 'bedroom_bedtime' if i >= 34 else 'bedroom_night'
    visuals = ['暖色绘本片头，皮皮温柔看向小朋友，姿势放松。', '春日森林花园木拼图特写，花桥草地与右上小缺角。', '皮皮坐在拼图旁，温柔好奇地看向尚未拼完的小角落。', '几天前绒绒把一盒百片木拼图递给皮皮，暖光回忆。', '花园图案特写：绿草、小木桥和花丛，右上留小缺角。', '同一卧室晚饭后广角：皮皮坐在地垫边，百片散开，尚无木板、盒子或棉布。', '地垫近景，皮皮找出直边木片拼起外框。', '外框内绿草与小木桥逐渐接好。', '皮皮专注比较两片相近木拼图片。', '俯视大半拼好的花园，右上花丛旁有小缺角。', '对准右上角花丛旁尚未拼上的小角落。', '皮皮停手轻眨眼，望向深蓝夜色窗外。', '月亮升高，卧室渐入深夜，皮皮还坐在地垫边。', '皮皮手边散着十几片颜色相近的花丛木片。', '木拼图弯曲卡口微距特写，不出现真实门或钥匙。', '皮皮看着余片和夜色，犹豫是否继续，神情平静。', '皮皮想到继续硬拼会熬到很晚，眼睛已经酸了。', '从皮皮肩后看连片花园，他停手没有拆动。', '皮皮把爪子从拼图边收回来，舍不得拆散成果。', '皮皮安静思考，神情渐渐有了主意，拼图仍连在地垫上。', '皮皮从书架底层抽出平整大木板。', '皮皮将平整木板放在地垫旁，拼图仍在垫上。', '皮皮双手托住连成一片的大花园并平移到木板上。', '皮皮逐片拾起地垫上的花丛余片。', '十几片余片整齐放进敞口小木盒。', '装着余片的盒子摆在承载花园的木板旁。', '皮皮看着保存好的拼图，肩膀慢慢放松。', '木板上的花园小缺角清楚可见，余片盒在旁边。', '花园入口留白等待明天，皮皮轻轻指向小缺角。', '皮皮找来轻薄素面米白棉布，木板和拼图仍安放在地垫旁。', '皮皮把软棉布轻轻盖在木板靠小缺角的一角。', '皮皮俯身给未完成的小花园道晚安。', '整齐安放的木板、拼图和余片盒；皮皮理解未完成也能收好。', '皮皮站起身，小爪子不忙了，肩膀也轻松下来。', '皮皮钻进温暖被窝，抱住胡萝卜玩偶。', '从床边望向房间另一侧：拼图板与余片盒仍留在地垫旁。', '皮皮眼睛慢慢闭合，背景里的小花园安静等待明天。', '木床温柔承托熟睡的皮皮，房间另一侧物件保持原位。', '皮皮温柔面对听众，邀请他们把没做完的事留到明天。', '床边安静近景，皮皮安稳睡着。', '安静收尾，皮皮闭眼睡着，夜色柔和。']
    refs = ['PUZZLE_GARDEN_100'] if i in (1, 2, 4, 8, 9, 10, 13, 14) else ['BEDROOM_SPRING_01', 'PUZZLE_GARDEN_100']
    if i >= 19:
        refs += ['PUZZLE_BOARD_01']
    if i >= 25:
        refs += ['PUZZLE_BOX_01']
    if i >= 30:
        refs += ['COTTON_CLOTH_01']
    if i >= 34:
        refs += ['BED_WOOD_01', 'CARROT_PLUSH_01']
    refs = list(dict.fromkeys(refs))
    shots.append({'id': i, 'episode': 'ep062', 'version': 'v001', 'script_version': 'v5', 'paragraph_id': pid, 'source_ranges': ranges, 'text': text, 'title': title, 'scene_id': scene, 'setting': '独立暖色绘本片头' if i < 3 else '几天前的礼物回忆' if i in [3, 4] else '同一卧室；窗左书桌左、低书架后墙、木床右、椭圆地垫中央；夜色按连续性推进。', 'location': '片头构图' if i < 3 else '未指定地点的回忆' if i in [3, 4] else '皮皮卧室', 'time_of_day': '片头' if i < 3 else '几天前' if i in [3, 4] else '睡前夜晚' if i >= 34 else '夜晚', 'story_layer': 'standalone_opening' if i < 3 else 'memory' if i in [3, 4] else 'reality', 'characters': chars, 'outfits': {'pipi': 'day_v001'} if 'pipi' in chars else {}, 'wardrobe_ids': {'pipi': 'day_v001'} if 'pipi' in chars else {}, 'action': visuals[i], 'visual_direction': visuals[i], 'emotional_performance': '温和、克制、真实；不夸张悲伤或焦虑。', 'visual_constraints': '9:16绘本水彩；无字、无水印；固定画面；下方约25%保持清爽以放字幕；不得提前出现后续道具。', 'continuity_refs': refs, 'transition_from': None if i == 0 else i - 1, 'state_before': '承接前镜；按连续性清单保持人物、拼图、家具和道具状态。', 'state_after': visuals[i], 'image': f'images/shot_{i:02d}.png', 'motion': 'fixed', 'timing_status': 'awaiting_actual_audio', 'reference_manifest': f'references/shot_{i:02d}.json', 'prompt_file': f'prompts/shot_{i:02d}.json', 'reference_sources': [], 'source': 'new episode illustration', 'illustration_status': 'planned'})
assert ''.join((s['text'] for s in shots)) == ''.join((u['text'] for u in units))
plan = {'episode': 'ep062', 'title': '拼图留到明天', 'version': 'v001', 'script_version': 'v5', 'cover_title': '拼图留到明天', 'cover_title_lines': ['拼图留到', '明天'], 'fps': 25, 'transition_s': 0.96, 'status': 'draft_text_continuity_review_pending', 'shots': shots, 'shot_count': 40, 'source_script': '02_100集剧本/用户长稿v5/结构化JSON/ep062.json', 'timing_basis': 'actual_audio', 'within_shot_motion': 'none', 'cover_independent': True, 'actual_audio_measured': False}
(out / 'storyboard.draft.json').write_text(json.dumps(plan, ensure_ascii=False, indent=2) + '\n')
assets = {a: {'asset_id': a, 'visual_anchor': v, 'standard_reference': r, 'reference_status': 'reviewed'} for a, v, r in [('BEDROOM_SPRING_01', '蜂蜜木窗和书桌在左，低木书架后墙，木床右侧，中央浅米色椭圆地垫。', 'references/bedroom_puzzle_reference.png'), ('PUZZLE_GARDEN_100', '100片木拼图，森林花园、绿草、小桥、花丛；唯一小缺角固定在右上花丛边，余片约十几片。', 'references/puzzle_garden_reference.png'), ('PUZZLE_BOARD_01', '平整浅蜂蜜色长木板，比已拼好部分略大，无把手。', 'references/puzzle_props_reference.png'), ('PUZZLE_BOX_01', '小巧敞口蜂蜜棕木盒，仅装十几片未拼木片。', 'references/puzzle_props_reference.png'), ('COTTON_CLOTH_01', '轻薄素面米白软棉布，只盖木板靠右上缺角的一小角。', 'references/puzzle_props_reference.png'), ('BED_WOOD_01', '卧室右侧暖蜂蜜色木床，米白枕头与暖黄色被子。', 'references/bedroom_puzzle_reference.png'), ('CARROT_PLUSH_01', '唯一橙色胡萝卜布偶，深绿短叶柄，黑豆小眼。', '03_素材与参数/角色参考图库/v4/初始化与转场评估_v001/角色原图/props_reference.png')]}
cont = {'episode': 'ep062', 'version': 'v001', 'review': {'status': 'text_continuity_reviewed', 'narrative_order': '片头三镜独立；赠礼回忆后进卧室；花园拼图逐步完成并保留右上缺角；夜深时不拆成果；木板托起连片拼图；余片入盒；软布只盖一角；皮皮上床后所有拼图物件留在卧室另一侧。'}, 'assets': assets, 'shots': [{'id': s['id'], 'location': s['location'], 'characters': s['characters'], 'continuity_refs': s['continuity_refs'], 'transition_from': s['transition_from'], 'state_before': s['state_before'], 'action': s['action'], 'state_after': s['state_after']} for s in shots]}
(out / 'continuity.json').write_text(json.dumps(cont, ensure_ascii=False, indent=2) + '\n')
print('rebuilt', len(shots), 'shots; chars', sum((len(s['text']) for s in shots)))
