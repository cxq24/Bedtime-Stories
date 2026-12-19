"""仅用于复现 FR002–005 v001。新制作从 workbench/README.md 和 local/picturebook/ 进入。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
source = ROOT / 'docs/story-development/forest-residents/结构化JSON/series_v001.json'
data = json.loads(source.read_text(encoding='utf-8'))
manifest = json.loads((ROOT / '03_素材与参数/角色库/manifest.json').read_text(encoding='utf-8'))
roles = manifest['characters']

plans = {
    'FR002': [
        ('u001','u003','爸爸刚接班，挪动身体适应树枝，低头确认巢里始终是两颗相邻的白蛋。'),
        ('u004','u006','爸爸试着伸展翅膀又收回；圆圆停在邻枝上，探问他在找什么。'),
        ('u007','u008','爸爸揉着发麻的左腿，圆圆关心蛋挪到哪里，爸爸看着两颗蛋。'),
        ('u009','u010','爸爸看圆圆又看两颗蛋，意识到蛋不能自己换位置。'),
        ('u011','u012','天色转深，月亮穿过枝杈；圆圆离开回树洞，爸爸仍在巢里听见摩擦声。'),
        ('u013','u014','声音只是爸爸的爪子蹭到树枝；他放慢动作，重新把两颗蛋安稳护在胸前羽毛下。'),
        ('u015','u018','妈妈回到巢边先停下询问；爸爸动着僵腿回答，妈妈露出理解的笑。'),
        ('u019','u020','父母隔着两颗蛋交谈；妈妈解释守巢时也要换姿势、惦记着蛋。'),
        ('u021','u022','爸爸站起让出位置，妈妈接替护住两颗蛋；爸爸先把翘枝拨平，再承诺早些回来。'),
        ('u023','u024','妈妈提醒爸爸别在外面答应后飞远；爸爸站在巢边确认交接后才离开。'),
        ('u025','u028','爸爸在近旁枝上舒展双腿和脚趾，妈妈从巢里问候，两人轻松回应。')],
    'FR003': [
        ('u001','u004','小乌鸦站在树桩上挺胸自夸；栗栗把篮子挪到草地，平静解释是在让路。'),
        ('u005','u006','树荫下皮皮挑豆子，正想请小乌鸦帮找滚走的豆子，小乌鸦已飞向另一树桩。'),
        ('u007','u009','小乌鸦来到倒扣的空木桶旁，先轻啄两下，又准备使劲敲。'),
        ('u010','u010','空木桶歪倒滚下小坡，沿途发出连续闷响。'),
        ('u011','u012','小乌鸦惊飞上高枝，皮皮扶住筛子，篮子被撞倒，几颗豆子散进草缝；木桶停下，众人安静。'),
        ('u013','u018','栗栗指出小乌鸦也飞走了；他迟疑承认桶突然滚来；皮皮解释大家没准备好，随后大家发现豆子散落。'),
        ('u019','u020','小乌鸦从高处找到卷叶下和石缝边的豆子，皮皮和栗栗照着指引捡回；灰灰赶来扶桶。'),
        ('u021','u023','灰灰询问是谁敲桶，小乌鸦坦白想展示本领；灰灰建议先放稳、先询问。'),
        ('u024','u026','小乌鸦用翅膀帮忙推桶；大家重新坐好，栗栗把空小碟递给他，请他分拣豆子。'),
        ('u027','u029','小乌鸦收起翅膀安静帮忙；轻轻一颗豆子滚开，他发现并捡回来。')],
    'FR004': [
        ('u001','u004','小啄木鸟问头顶红羽是否歪斜，转身对着水洼照看，皮皮还没来得及看。'),
        ('u005','u006','米米在树根边抱着本子准备画叶形，皮皮陪她找不同落叶；小啄木鸟自告奋勇飞去。'),
        ('u007','u009','小啄木鸟在水洼旁整理新羽，再叼来红叶；连续送回三片相似的红叶。'),
        ('u010','u011','米米说明需要不同形状；三片叶片排开，边缘和轮廓确实很相似。'),
        ('u012','u015','小啄木鸟发现自己没有听见要求，回望水洼后停下，请米米再说一次并认真听。'),
        ('u016','u017','米米把叶片压在本子上描边，说明还想找圆叶和细长叶，颜色不必都红。'),
        ('u018','u020','皮皮和小啄木鸟沿矮枝找叶；摊开的卷叶原来很宽，附近有平边、锯齿边和缺半边的叶子。'),
        ('u021','u022','米米挑出多种叶片画出轮廓；小啄木鸟重新观察最初三片，发现细微差别。'),
        ('u023','u026','经过水洼时皮皮询问是否再照镜子；小啄木鸟整理羽毛后注意到一片细长黄叶飘落。'),
        ('u027','u027','黄叶落地，小啄木鸟轻轻衔起，决定不再去找第二片红叶。')],
    'FR005': [
        ('u001','u005','小棕蛾盯着小夜蛾一根弯曲的触角，提出帮忙掰直；小夜蛾清楚拒绝。'),
        ('u006','u008','栗栗在树根边铺平小布，等皮皮来一起看白花；小棕蛾站到叶尖摆动两根直触角，提议挪到一边。'),
        ('u009','u010','小夜蛾坚持留在能看见花的位置；两只蛾挤到一起，叶子下沉，小夜蛾及时飞回树皮。'),
        ('u011','u014','小棕蛾道歉，小夜蛾指出自己原本站稳；栗栗铺平小布，给他们宽敞位置并邀请各自选择。'),
        ('u015','u018','小棕蛾迟疑后承认总看触角；小夜蛾说出感受，小棕蛾放下纠正念头并礼貌询问能否并坐。'),
        ('u019','u020','小夜蛾飞回叶片，在留有间距的位置落稳；皮皮提着小凳子到场坐下。'),
        ('u021','u022','白花最外层花瓣慢慢打开，伙伴安静观看花心显露，不挡住对方视线。'),
        ('u023','u027','两只蛾各自商量让出一点视野并各挪半步，最后都能看清花朵。'),
        ('u028','u030','回程时栗栗收起小布；两只蛾前后飞过矮枝，小夜蛾停下邀请下次由小棕蛾挑花。')]
}

anchors = {
    'FR002': [
        ('fr002_nest','同一处枝杈间的紧凑编织巢，巢沿和朝向固定。','始终在同一树枝分叉；两位猫头鹰交接守护。'),
        ('fr002_eggs','始终恰好两颗相邻、完整、白色微斑蛋。','全片不增减、破损或离巢；随守巢者交接改变覆盖者。'),
        ('fr002_twig','一根细弯、略微翘起的巢边枝条。','爸爸爪子轻蹭；随后由爸爸拨平，此后保持平整。')],
    'FR003': [
        ('fr003_bucket','同一只空棕灰木桶，圆桶、木板竖纹、无盖。','先倒扣树桩，受敲后滚至坡底，最终推回平地。'),
        ('fr003_basket','栗栗的浅棕藤编单柄小篮。','起初正放；被桶撞倒、豆子散出；后续直至扶正保持倾覆。'),
        ('fr003_beans','一小把褐绿色豆子；画面数量按首次插画固定。','散入草缝、卷叶下和石缝边，逐颗找回；不虚构台词未给的数量。'),
        ('fr003_dish','一只空的浅米色圆形低边小碟。','后段栗栗交给小乌鸦，用来装挑好的豆子。')],
    'FR004': [
        ('fr004_book','米米的浅奶油色封面小本子，无文字。','先由米米抱持，之后放在树根旁；用来压住叶片并描画轮廓。'),
        ('fr004_red_leaves','恰好三片尖形红叶，形状相似、细节略异。','小啄木鸟逐片送来；保持为同一组三片，后来对照观察。'),
        ('fr004_puddle','森林地面一处浅圆水洼，边缘泥土与苔痕固定。','小啄木鸟先照倒影整理羽毛；之后与皮皮经过，不换位置和轮廓。'),
        ('fr004_leaf_collection','后续找到的自然落叶，轮廓有圆、细长、缺口、锯齿等差异。','沿用已收集种类；黄叶最后单独飘落并由小啄木鸟拾起。')],
    'FR005': [
        ('fr005_leaf_seat','栗栗门前宽大、柔软的绿色叶片停留处。','两蛾先分开，挤近时叶片下沉；之后各自选择并留有间距。'),
        ('fr005_night_moth_antennae','小夜蛾一根直伸、一根向旁弯成小钩的触角。','左右关系固定；不被掰直、不换侧；不把触角差异等同于情绪。'),
        ('fr005_cloth','栗栗带来的浅色小布，四角轻微卷起。','起初卷边，栗栗压平并留出空间；回程时收起。'),
        ('fr005_white_flower','一朵矮枝旁的小白花，花瓣与花心结构固定。','由花苞逐渐开放；伙伴观察期间始终在同一位置。')]
}
cast_ids = {
    'FR002':['owl_father','owl_mother','yuanyuan'],
    'FR003':['young_crow','lili','pipi','huihui'],
    'FR004':['young_woodpecker','pipi','mimi'],
    'FR005':['brown_moth','night_moth','lili','pipi']}

for item, shot_defs in plans.items():
    episode = next(e for e in data['episodes'] if e['id'] == item)
    out = ROOT / 'episodes' / item.lower() / 'v001'
    (out/'series_v001.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    (out/'script.snapshot.json').write_text(json.dumps(episode, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    shots=[]
    for n,(a,b,action) in enumerate(shot_defs,1):
        shots.append({'id':f'S{n:02d}','start_unit':f'{item.lower()}_{a}','end_unit':f'{item.lower()}_{b}','action':action,'image':f'S{n:02d}.png','status':'to_generate'})
    plan={'episode_id':item,'title':episode['title'],'source_path':str(source.relative_to(ROOT)),'script_policy':'沿用series_v001.json原句进行完整成片制作，不改写正文。','timing_policy':'先按实测音频校准镜头起点；按动作/视角/情绪节点切换，检查含转场的可见时长。','shots':shots}
    (out/'storyboard_plan.json').write_text(json.dumps(plan, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    anchor_rows=[{'element_id':i,'appearance':a,'states':s} for i,a,s in anchors[item]]
    continuity={'episode_id':item,'status':'anchor_plan_pending_image_review','anchors':anchor_rows,'shot_state':[{'shot_id':sh['id'],'continuity_refs':[a['element_id'] for a in anchor_rows],'state_before':'延续前镜并按该镜口播核对','state_after':sh['action'],'transition_from':shots[n-2]['id'] if n>1 else None} for n,sh in enumerate(shots,1)]}
    (out/'continuity.json').write_text(json.dumps(continuity, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    voice_cast=[]
    for rid in cast_ids[item]:
        r=next(x for x in roles if x['id']==rid)
        voice_cast.append({'role_id':rid,'name':r['name'],'voice':r['voice'],'image_path':r['identity']['reference']['path']})
    r=next(x for x in roles if x['id']=='narrator')
    voice_cast.insert(0,{'role_id':'narrator','name':r['name'],'voice':r['voice'],'image_path':None})
    (out/'voice_cast.json').write_text(json.dumps({'episode_id':item,'status':'candidate_for_user_review','voice_cast':voice_cast}, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    for font in ['NotoSansCJKsc-Regular.otf','NotoSans-Regular.ttf','Noto-CJK-copyright.txt','Noto-Sans-copyright.txt']:
        src=ROOT/'episodes/fr001/v001/fonts'/font
        if src.exists(): (out/'fonts'/font).write_bytes(src.read_bytes())
