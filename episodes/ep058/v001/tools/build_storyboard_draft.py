"""Build the episode 058 storyboard from measured narration boundaries."""
import json
import re
import sys
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]
ROOT=OUT.parents[2]
sys.path.insert(0,str(ROOT/'local'))
from character_references import resolve

def read(name): return json.loads((OUT/name).read_text())
def write(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
voice=read('voice-timeline.json')
units=voice['units']
script=read('script.snapshot.json')
# Expand actual TTS word boundaries to character times, matching the production locker's interpolation.
sync={}
for unit in units:
    positions=[i for i,ch in enumerate(unit['text']) if re.fullmatch(r'[\u3400-\u9fff]',ch)]
    cursor=0; aligned={}; atoms=[]
    for word in unit['word_boundaries']:
        visible=''.join(re.findall(r'[\u3400-\u9fff]',word['text']))
        if not visible: continue
        for k in range(len(visible)):
            pos=positions[cursor+k]
            a=word['start_s']+(word['end_s']-word['start_s'])*k/len(visible)
            b=word['start_s']+(word['end_s']-word['start_s'])*(k+1)/len(visible)
            aligned[pos]={'start_s':a,'end_s':b,'word':word['text']}
        atoms.append({'start_char':positions[cursor],'end_char':positions[cursor+len(visible)-1]+1,
                      'start_s':word['start_s'],'end_s':word['end_s'],'text':word['text']})
        cursor+=len(visible)
    for idx,atom in enumerate(atoms):
        atom['start_char']=0 if idx==0 else atoms[idx-1]['end_char']
        if idx+1<len(atoms):
            atom['end_char']=atoms[idx+1]['start_char']
        else:
            atom['end_char']=len(unit['text'])
        atom['text']=unit['text'][atom['start_char']:atom['end_char']]
    sync[unit['id']]={'text':unit['text'],'characters':aligned,'word_atoms':atoms}
write('character-alignment.json',sync)
# Semantic progression controls setting, props, and performance descriptions.
assets={
'CARD':('CARD_IVORY_01','唯一一张厚实、暖米色、竖版矩形卡纸。左下方依次出现浅草绿色三角枫叶印、旁边一片较深的同形叶影，最后树洞教室小图紧邻叶影，右上大面积留白；纸始终平展于书桌。','references/cardprint_reference.png'),
'LEAF':('MAPLE_LEAF_01','唯一一片红橙色三角枫叶，三裂轮廓清楚，背面叶脉凸起明显。先从院子捡起，再涂草绿颜料、印卡、擦干净后放回同一花盆旁。','references/cardprops_reference.png'),
'BRUSH_GREEN':('BRUSH_GREEN_01','一支小号普通圆头细画笔，木柄浅棕、刷毛细小；在调色盘沾清水和草绿色颜料，仅用于枫叶拓印，之后放回桌面。','references/cardprops_reference.png'),
'BRUSH_BROWN':('BRUSH_BROWN_01','一支细细的棕色画笔，与草绿拓印刷分开；只在卡纸空白边缘绘制树洞教室，最后归还桌面。','references/cardprops_reference.png'),
'PALETTE':('PALETTE_GRASS_GREEN_01','小椭圆形白色调色盘，浅浅草绿水彩颜料和水痕。挤入少量草绿色颜料后留在桌面，作为唯一调色盘。','references/cardprops_reference.png'),
'ROOM':('LOC_PIPI_BEDROOM_01','皮皮卧室空间固定：木床靠左侧墙，床头小灯在床左侧，右侧木窗下方是小书桌和一把椅子。傍晚至晚上同一室内，窗外从暮蓝转夜蓝。','references/bedroom_reference.png'),
'COURTYARD':('LOC_HOME_COURTYARD_01','皮皮家的小院落，矮木围栏、窄石径，书桌旁能看见靠墙的一只圆形陶花盆。傍晚暖色柔光。只出现剧本要求的枫叶或花盆，不添加人物。','references/yard_reference.png'),
'BLANKET':('BLANKET_YELLOW_01','同一条素暖黄色软毛毯，简单不印花，最后在床上盖住皮皮的脚。','references/bedroom_reference.png'),
'CARROT':('CARROT_PLUSH_01','同一橙色胡萝卜布偶，顶端短绿叶，无文字，最后靠皮皮臂弯。','references/bedroom_reference.png'),
}
refs={}
def character(sleep=False):
    return resolve(['pipi'],{'pipi':'sleep_v001' if sleep else 'day_v001'})['characters']
style='温柔绘本水彩与细纸纹。单幅静止画面、竖屏9:16，无字、无拼贴、无边框。重要角色与物件位于画面上方，底部留给字幕。'
shots=[]
for unit in units:
    timeline=sync[unit['id']]
    atoms=timeline['word_atoms']
    groups=[]
    pending=[]
    start_s=None
    for atom in atoms:
        pending.append(atom)
        if start_s is None: start_s=atom['start_s']
        dur=atom['end_s']-start_s
        complete=bool(re.search(r'[，。！？：；]$',atom['text']))
        if complete and dur>=4.5 or dur>=10.5:
            groups.append(pending); pending=[]; start_s=None
    if pending: groups.append(pending)
    for group in groups:
        a,b=group[0]['start_char'],group[-1]['end_char']
        text=unit['text'][a:b]
        pid=unit['paragraph_id']
        scene='opening' if pid=='p000' else ('courtyard' if pid=='p002' and ('捡' in text or '叶背' in text and len(shots)<10) else 'bedroom')
        if pid in {'p007','p008'} and ('毯' in text or '床' in text or '闭上' in text or '睡觉' in text or '晚安' in text or '臂弯' in text):
            scene='bedroom_night'
        ids=[]
        if scene.startswith('bedroom'): ids.append('ROOM')
        elif scene=='courtyard': ids.extend(['COURTYARD','LEAF'])
        else: ids.extend(['CARD','LEAF'])
        if pid in {'p002','p003','p004','p005'} and scene=='bedroom':
            ids += ['CARD','LEAF','PALETTE','BRUSH_GREEN']
        if pid in {'p005','p006'} and scene=='bedroom':
            ids += ['BRUSH_BROWN']
        if pid in {'p007','p008'} and scene=='bedroom_night': ids += ['BLANKET','CARROT','CARD']
        ids=list(dict.fromkeys(ids))
        cid=len(shots)
        if scene=='opening':
            direction=('独立片头，不复用封面或正文画面。皮皮坐在书桌前看着一张尚未开始的空白米色卡纸，神情温和好奇，视线落在卡纸上。' if cid==0 else
                       '独立片头静物近景：一张米色小卡片与一片三角枫叶放在桌面，留白充足，暗示怎样表达祝福的问题；不展示后续制作结果。')
            location='卧室书桌的片头独立构图'
        elif scene=='courtyard':
            direction='皮皮穿米色上衣和灰蓝短背带裤，在傍晚院落弯腰从石径边捡起一片漂亮三角枫叶。目光落在清晰叶脉上，眉眼专注好奇，耳朵自然垂下。'
            location='皮皮家小院'
        elif scene=='bedroom_night':
            direction='同一卧室夜景，皮皮已换浅色睡衣并戴深蓝星星睡帽。动作安静，表情逐句从满足转为安心，暖黄毛毯与胡萝卜玩偶位置连续。'
            location='卧室床边夜晚'
        else:
            direction='同一卧室书桌，皮皮保持米色上衣和灰蓝短背带裤。依据本镜台词表现拓印卡片的一个明确瞬间，目光跟随叶片、卡纸或画笔，眉眼自然专注；不复制图库默认表情。'
            location='卧室书桌傍晚至夜间'
        if pid=='p003' and ('浅' in text or '深' in text):
            direction='桌面近景展示同一米色卡纸左下角一浅一深两枚相邻三角枫叶印，皮皮在边上满意观察。'
        if pid in {'p004','p005','p006'} and ('空白' in text or '印满' in text or '停下' in text):
            direction='同一张卡纸始终平放桌面左下方保留一浅一深枫叶印，右上大片米白空白清晰可见。皮皮举叶欲继续拓印又停住，视线从枫叶转向留白，神情由兴奋转为安静领会。'
        if '树洞教室' in text or '小屋' in text:
            direction='同一张卡片左下两片绿叶和右上大块留白保持不变，皮皮只用另一支细棕色画笔，在留白的左边缘画小小弯顶树洞教室，表情专注愉快。'
        chars=['pipi'] if scene!='opening' or cid==0 else []
        outfits={'pipi':'sleep_v001' if scene=='bedroom_night' else 'day_v001'} if chars else {}
        cmeta=character(scene=='bedroom_night') if chars else []
        ranges=[{'unit_id':unit['id'],'paragraph_id':pid,'start_char':a,'end_char':b,
                 'paragraph_start_char':unit['start_in_paragraph']+a,'paragraph_end_char':unit['start_in_paragraph']+b,'text':text}]
        shots.append({'id':cid,'episode':'ep058','version':'v001','script_version':'v5','paragraph_id':pid,
                      'source_ranges':ranges,'text':text,'title':text[:16],'scene_id':scene,'location':location,
                      'time_of_day':'夜晚' if scene=='bedroom_night' else '傍晚', 'story_layer':'standalone_opening' if pid=='p000' else 'reality',
                      'characters':chars,'wardrobe_ids':outfits,'character_references':cmeta,
                      'continuity_refs':[assets[k][0] for k in ids],'visual_direction':direction,
                      'timing_status':'actual_word_boundaries_available','transition_from':cid-1 if cid else None,
                      'image_status':'not_generated','planned_image':f'images/shot_{cid:02}.png'})
assert ''.join(s['text'] for s in shots)==''.join(u['text'] for u in units)
assert sum(len(re.findall(r'[\u3400-\u9fff]',s['text'])) for s in shots)==script['cn_characters']
write('storyboard.draft.json',{'episode':'ep058','title':script['title'],'version':'v001','script_version':'v5','cover_title':'皮皮印枫叶卡','cover_title_lines':['皮皮印','枫叶卡'],'fps':25,'transition_s':.96,'status':'draft_complete','shots':shots})
obj={}
for key,(asset,anchor,ref) in assets.items():
    appearances=[s['id'] for s in shots if asset in s['continuity_refs']]
    obj[asset]={'asset_id':asset,'visual_anchor':anchor,'first_shot':appearances[0] if appearances else None,'shots':appearances,'standard_reference':ref,'reference_status':'planned'}
write('continuity.assets.draft.json',obj)
print('Storyboard draft',len(shots),'shots')
