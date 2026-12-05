#!/usr/bin/env python3
"""Build EP062's full-coverage storyboard and pre-image continuity ledger."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'episodes/ep062/v001'
source=ROOT/'02_100集剧本/用户长稿v5/结构化JSON/ep062.json'
script=json.loads(source.read_text())
units=json.loads((OUT/'narration-units.json').read_text())
# Consecutive voice-unit index ranges, selected at semantic/action boundaries.
groups=[(0,0),(1,1),(2,2),(3,3),(4,4),(5,6),(7,7),(8,8),(9,10),(11,12),(13,15),(16,16),(17,17),(18,20),(21,21),(22,23),(24,24),(25,25),(26,26),(27,28),(29,30),(31,31),(32,32),(33,33),(34,35),(36,37),(38,39),(40,41),(42,43),(44,44),(45,46),(47,48),(49,50),(51,53)]
meta=[
('准备听故事了吗','opening','独立片头；皮皮温和地面向观众，像邀请小朋友坐下来听故事。','皮皮抬眼看向观众，耳朵自然垂下，微笑轻柔、姿势放松。','独立片头，不改变正文角色与道具状态。','独立片头结束；下一镜仍为独立片头。','pipi',['PUZZLE_GARDEN_100'], 'opening'),
('拼图留到明天','opening','独立片头；一幅未完成的春日花园木拼图作为故事主题画面，缺角清晰可见。','无人入镜，以完整拼图主体与上方小缺角呈现故事名。','独立片头画面，不复用正文图或封面。','主题片头结束，继续独立片头。','',['PUZZLE_GARDEN_100'], 'opening'),
('没有拼完的拼图','opening','独立片头；皮皮坐在铺开的柔软地垫旁，观察春日花园拼图的小小缺角，提出故事悬念。','皮皮目光专注、眉眼带一点思考，不显焦虑；片头专属构图。','独立片头不改变正文状态；不出现文字。','片头结束；正文随后回到几天前的赠礼记忆。','pipi',['PUZZLE_GARDEN_100','FLOOR_MAT_01'],'opening'),
('绒绒送给皮皮的拼图','memory_gift','柔和、略带暖光的回忆画面；绒绒把一盒百片木拼图递给皮皮，不设具体新地点。','皮皮双手接过盒子，惊喜而开心；绒绒温和微笑，角色外形依据各自身份图。','只表现赠礼回忆；没有卧室中的已拼拼图状态。','礼物仍是一盒完整木拼图，切入拼图图案特写。','pipi,rongrong',['PUZZLE_GARDEN_100','PUZZLE_BOX_01'],'memory'),
('开满鲜花的森林小花园','memory_gift','拼图图案特写：春日森林花园、绿色草地、小木桥与花丛；未拼之前的完整图案只作为图样展示。','无角色入镜，平视图案，花园结构和颜色清楚。','记忆画面中的拼图图样；避免呈现一张额外完成的拼图或改变正式拼图缺角。','切入现实的卧室地垫拼图。','',['PUZZLE_GARDEN_100'],'memory'),
('晚饭后铺开百片拼图','bedroom_evening','同一卧室广角：左侧窗与书桌，后墙低木书架，右侧木床，中央柔软椭圆地垫；晚饭后皮皮坐在垫上开始拼。','皮皮端坐在地垫边，专注但轻松；室内灯光温暖，窗外尚是深蓝暮色。','固定卧室家具位置；拼图刚铺开，百片小木片在垫上，木板/小木盒/棉布尚未出现。','皮皮开始拼边框。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_GARDEN_100'],'bedroom_evening'),
('先把直边边框拼好','bedroom_evening','地垫近景：皮皮把有直边的木质拼图片逐片对齐，边框开始成形。','小爪子稳定轻放，眼神专注、眉毛微微收拢，姿势自然。','百片木拼图同一图案；只完成外框，不让草地和桥提前出现。','边框完整，开始连接内部草地与小木桥。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_GARDEN_100'],'bedroom_evening'),
('草地和小木桥连在一起','bedroom_evening','从地垫上方斜俯看，木拼图外框已完成，绿色草地与弯弯小木桥连成一片。','皮皮的一只小爪子轻轻按平接缝，动作细致。','拼图外框、草地和桥连续；右上花丛缺角尚未完全显现为最终状态。','皮皮继续逐片比较拼图。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_GARDEN_100'],'bedroom_evening'),
('一片接一片仔细比对','bedroom_evening','皮皮与地垫上的拼图中景，周围散放未拼的木片，专心比较相近颜色与弯曲卡口。','皮皮身体微微前倾，目光落在爪边的两片木片上，神情认真而平静。','未拼片保持小堆散放；拼图仍只完成边框、草地和桥等部分。','大半花园逐渐完成。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_GARDEN_100'],'bedroom_evening'),
('花园大半成形，花丛旁留着小缺角','bedroom_evening','略俯视大拼图：森林花园大半完成，右上角花丛旁留一个清楚的小角落；手边还有相近颜色的木片。','皮皮在画面边缘静静观察完成进展，不遮挡拼图缺角。','拼图总计100片；当前约八成多已连成一片，唯一缺角在右上花丛旁；余下片散在皮皮手边。','天色已暗；皮皮抬头望窗。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_GARDEN_100'],'bedroom_evening'),
('月亮升起，皮皮觉得眼睛酸','bedroom_night','皮皮从地垫上抬头望向同一扇窗，窗外夜色已深，月亮升到半空；地面拼图和小缺角仍在下方。','皮皮轻轻眨眼、肩膀略疲倦，仍温和，不揉眼夸张；视线由拼图转向窗外月亮。','夜景接在前镜暮色后；拼图位置和缺角不变。','皮皮转回看手边的剩余拼图片。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('手边散着最后十几片花丛拼图','bedroom_night','地垫低角度近景：已拼好的花园占画面一侧，皮皮手边散着十几片粉色和浅绿花丛木片。','可见皮皮一只爪子停在拼图片旁，动作暂缓。','余片仍在地垫上、尚未收纳；唯一缺角位置稳定。','镜头靠近木片卡口形状。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('弯弯卡口像没找着钥匙的小门','bedroom_night','两三片木拼图片的卡口特写，软圆凸起与凹槽彼此错开；背景虚化可见花丛缺角。','不新增角色或隐喻道具，仅用卡口形状表达比喻。','拼图片形状、材质与图案边缘同一套，不出现钥匙或真正的门。','皮皮开始犹豫是否继续熬夜。','',['PUZZLE_GARDEN_100'],'bedroom_night'),
('继续拼完会熬夜、眼睛会累','bedroom_night','皮皮坐在地垫上看着余片和窗外月亮，已完成的花园在他身前。','皮皮一边轻揉眼角一边停住手，表情犹豫、困倦但不悲伤，身体略微蜷缩。','暂不移动拼图和余片；不把角色画成过度疲惫或哭泣。','他想到另一个难题：要不要拆散今天的成果。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('不舍得拆散已经拼好的花园','bedroom_night','从皮皮肩后看见大片已经连好的森林花园和右上小缺角；一只爪子犹豫地靠近，不触碰成品。','皮皮视线留在已拼花园上，眉眼有一点不舍，姿势安静。','拼图仍完整连在地垫上；没有拆散、装盒或想象泡泡。','他看着成果，意识到拆散会很可惜。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('全拆回盒子里太可惜了','bedroom_night','皮皮和完成大半的花园同框，旁边的小木盒仍空着；画面强调已拼成果，盒子仅作容器。','皮皮将爪子从拼图上收回，表情由纠结转成惋惜但仍平和。','不表现拼图被拆开；小缺角和余片在原位。','皮皮坐着安静想办法。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_GARDEN_100','PUZZLE_BOX_01'],'bedroom_night'),
('坐在地垫上想出两全其美的办法','bedroom_night','中景：皮皮坐在同一地垫边，背景可见低木书架、木床和完整连在一起的花园拼图。','皮皮抬起目光，神情由纠结变得有主意，嘴角轻轻放松；不夸张指点。','拼图保持原状；木板还在书架底层，小木盒空置。','皮皮转向书架底层。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_GARDEN_100','PUZZLE_BOX_01'],'bedroom_night'),
('从书架底层取出平整大木板','bedroom_night','同一卧室书架近景，皮皮从底层抽出一块大而平整的浅蜂蜜色木板。','皮皮双手托住木板边缘，动作小心，目光看着板子前缘。','大木板尺寸明显大于整片已拼花园；只在此镜从书架取出。','木板被带到地垫旁，尚未承接拼图。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01'],'bedroom_night'),
('把木板放在地垫旁','bedroom_night','皮皮把平木板稳稳放在地垫旁边的地板上，已拼花园仍平放在垫上。','皮皮屈膝轻放板子，双手确认板面平稳。','木板在地垫外侧；拼图仍完整留在地垫；余片未收。','木板到位，皮皮准备托起整片已拼花园。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_BOARD_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('双手托住已拼好的大块花园','bedroom_night','低视角中景：木板在地垫旁，皮皮双手分别托住已拼花园两侧底缘，准备平移。','皮皮身体稳稳前倾，双爪同步用力，目光仔细看住拼图片边缘。','只托住已连接的整片部分；余下十几片仍散在地垫上，不混入主图。','将完整大块平移到木板。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_BOARD_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('把整片花园轻轻平移到木板上','bedroom_night','皮皮双手把已连接的花园拼图平移到大木板上；展示刚落稳的结果。','动作轻、两手平行承托，皮皮目光确认拼片边缘。','拼图所有已连接木片保持原位和方向，不弯曲、不散开；木板完全承托拼图。','整片已稳稳落在木板上，没有一片散开。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('一片也没有散开','bedroom_night','近景展示木板上的已拼花园，边框、桥、草地和缺角位置保持完整；皮皮的爪子刚刚松开。','皮皮轻轻吐气，神情安心。','拼图仍完整连片并在木板上；余片还在垫上，未入盒。','皮皮开始捡拾余下的小木片。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('把余下木片一枚一枚捡起来','bedroom_night','地垫与木板交界的近景，皮皮逐枚捡起散在地垫上的木拼图片。','爪子动作有序、耐心，身体姿势放松。','已拼花园留在大木板上；散落余片逐渐从垫上减少。','把捡起的木片放进敞口小木盒。','pipi',['BEDROOM_SPRING_01','FLOOR_MAT_01','PUZZLE_BOARD_01','PUZZLE_GARDEN_100','PUZZLE_BOX_01'],'bedroom_night'),
('余片整齐放进敞口小木盒','bedroom_night','小木盒近景：十几片木拼图整齐放在盒内，皮皮最后放下一片。','动作轻柔，盒子敞开、没有盖子。','余片从地垫移入盒内；已拼花园仍在板上，缺角不补。','盒子放到大木板旁边。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('小木盒与大木板摆在一起','bedroom_night','俯视中景：已拼花园在大木板上，装好余片的敞口小木盒摆在旁边，木板和盒子都落在地垫一侧。','皮皮在旁边收回双手，查看摆放是否稳妥。','小木盒中是余片；拼图未拆分；木板不遮挡拼图。','皮皮看着整理好的成果，确认不必熬夜或拆散。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('不用熬夜，也不用拆掉成果','bedroom_night','皮皮与旁边保存好的花园拼图同框；板上拼图连成一片，盒中只放未拼余片。','皮皮表情逐渐松开，肩膀放下，身体不再紧绷。','木板、盒子与余片均已整理就位；无拆散动作。','镜头靠近拼图仍空着的小入口。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('小缺角留着明天继续拼','bedroom_night','拼图上右侧花丛旁的唯一缺角清楚可见，周边相同花色木片边缘等待明天对照；木盒置于板边。','皮皮的爪子指向缺角但不把片子放上去。','缺角保持未完成；所有余片仍在盒中；桌面清洁。','皮皮找来一块轻薄软棉布。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','PUZZLE_GARDEN_100'],'bedroom_night'),
('找来轻薄软棉布','bedroom_night','皮皮从卧室收纳处拿来折好的轻薄米白棉布，木板和拼图安放在地垫旁。','皮皮两爪托着布，表情温和，眼神落在小花园上。','棉布此前未出现；大木板、盒子、拼图位置固定。','准备把布轻轻盖在木板一角。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','PUZZLE_GARDEN_100','COTTON_CLOTH_01'],'bedroom_night'),
('棉布轻盖花园缺角一侧','bedroom_night','皮皮把薄棉布轻轻盖在大木板靠右上花丛缺角的一角，其他拼图区域保持可见。','动作像为花园盖一小块被角，指尖轻放，不拉扯拼图片。','棉布只覆盖木板和缺角边缘的一小角，不盖住整幅拼图；木盒在板边。','缺角安静留在软布下面，像道晚安。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','PUZZLE_GARDEN_100','COTTON_CLOTH_01'],'bedroom_night'),
('给未完成的小花园道晚安','bedroom_night','轻柔近景：软布盖着木板一角，附近可见已拼花园的花丛与木桥；布边贴合但不压碎木片。','皮皮俯身轻声道晚安，目光温柔，嘴角柔和。','只有一个缺角侧被轻覆；完整拼图仍可见；余片盒留在旁边。','皮皮领会未完成也可以稳稳收好。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','PUZZLE_GARDEN_100','COTTON_CLOTH_01'],'bedroom_night'),
('没做完的事也能稳稳收好','bedroom_night','中景展示整洁安放的木板、拼图、余片盒与轻覆棉布，皮皮站在一旁。','皮皮从担心转为轻松，双爪自然垂下，肩膀舒展。','所有关键物件位置固定；拼图保留小缺角待明天。','皮皮站直，觉得小爪子不再忙了。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','PUZZLE_GARDEN_100','COTTON_CLOTH_01'],'bedroom_night'),
('微酸的小肩膀也轻松下来','bedroom_night','皮皮站在床边与收好的拼图之间，木板和软布仍可见于房间另一侧。','肩膀松下来，手爪放松，眼神平静而满意，不夸大伸懒腰。','拼图仍在木板上、余片在盒中；皮皮未把物件带上床。','皮皮转身上床休息。','pipi',['BEDROOM_SPRING_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','PUZZLE_GARDEN_100','COTTON_CLOTH_01'],'bedroom_night'),
('钻进被窝抱好胡萝卜玩偶','bedroom_bedtime','同一木床上，皮皮在暖黄被子里躺好，手臂抱着唯一橙色胡萝卜玩偶。','皮皮身体放松，眼睛半合，长耳自然放在枕边。','木板上的拼图仍留在床外的房间一侧；不把拼图画到床上。','视线转向房间另一侧的拼图板。','pipi',['BEDROOM_SPRING_01','BED_WOOD_01','CARROT_PLUSH_01','PUZZLE_BOARD_01','COTTON_CLOTH_01'],'bedroom_bedtime'),
('拼图在软布下安静等明天','bedroom_bedtime','从床边望向房间另一侧：大木板与覆盖缺角的软布留在地垫旁，旁边小木盒仍敞开装着余片。','皮皮可在前景侧身望向木板，面带安心微笑。','拼图和木盒都留在房间另一侧，明确没有跟到床上；布仍只盖一角。','皮皮慢慢合上眼睛。','pipi',['BEDROOM_SPRING_01','BED_WOOD_01','CARROT_PLUSH_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','COTTON_CLOTH_01'],'bedroom_bedtime'),
('小花园耐心等着明天','bedroom_bedtime','温暖床头灯下，皮皮抱着胡萝卜玩偶安睡；画面深处可见另一侧小木板上的软布角与花园拼图。','皮皮眼睛自然闭合，脸庞平静，耳朵柔软垂在枕边。','拼图留在原位等待明天；缺角未完成，玩偶仍在怀中。','转为温暖的结尾旁白画面。','pipi',['BEDROOM_SPRING_01','BED_WOOD_01','CARROT_PLUSH_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','COTTON_CLOTH_01'],'bedroom_bedtime'),
('没搭完也可以留到明天','bedroom_bedtime','全屋安静中景，床上熟睡的皮皮与另一边保存好的花园拼图同时出现在一个连续空间里。','皮皮安睡，玩偶在怀中；没有其他角色。','房间位置和拼图状态与前镜一致；画面无新增积木或未出现物件。','旁白转为温柔鼓励。','pipi',['BEDROOM_SPRING_01','BED_WOOD_01','CARROT_PLUSH_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','COTTON_CLOTH_01'],'bedroom_bedtime'),
('今晚好好休息，晚安','bedroom_bedtime','安静的床边近景，皮皮睡得安稳；背景中木板仍在房间另一边，软布轻覆缺角，余片盒在板旁。','皮皮轻轻睡着，呼吸平和，胡萝卜玩偶安稳抱在胸前。','最后画面延续约8秒静音尾声；拼图仍待明天，不出现文字。','全片收尾，房间渐暗。','pipi',['BEDROOM_SPRING_01','BED_WOOD_01','CARROT_PLUSH_01','PUZZLE_BOARD_01','PUZZLE_BOX_01','COTTON_CLOTH_01'],'bedroom_bedtime')]
# Consolidate the three adjacent narrative beats that share one indivisible voice unit.
def merge_meta(i, title, direction, after):
 a,b=meta[i],meta[i+1]
 meta[i]=(title,a[1],direction,a[3]+' '+b[3],a[4],after,','.join(dict.fromkeys(filter(None,(a[6]+','+b[6]).split(',')))),list(dict.fromkeys(a[7]+b[7])),a[8])
 del meta[i+1]
merge_meta(7,'草地和小木桥连在一起，皮皮仔细比对','从地垫上方斜俯看，已完成外框的木拼图中，绿草地与弯弯小木桥连成一片；皮皮的小爪子正比较相近形状。','草地、桥和外框连续，散片仍在垫上；大半花园尚未完全出现。')
merge_meta(18,'把木板放在地垫旁，双手托住花园','皮皮把平木板稳稳放在地垫旁，随即双手托住已拼花园两侧底缘，准备平移。','木板在地垫外侧；拼图仍完整留在垫上，余片未收；皮皮正在准备转移。')
merge_meta(19,'整片花园轻轻移上木板，一片也没散开','皮皮把已连接的花园拼图平移到大木板上，展示刚落稳的完整结果。','拼图所有已连接木片保持原位和方向，不弯曲、不散开；木板完全承托拼图。')
# Split long narrated beats at actual sentence/unit boundaries so every frame stays under 15 seconds including fades.
def split_group(index, cut, title2):
 a,b=groups[index]; original=meta[index]
 assert a<=cut<b
 groups[index:index+1]=[(a,cut),(cut+1,b)]
 m=list(original); m[0]=m[0]+'（前半）'; meta[index]=tuple(m)
 m2=list(original); m2[0]=title2; m2[2]=original[2]+' 镜头承接前一画面，节奏舒缓。'; meta.insert(index+1,tuple(m2))
split_group(9,11,'右上角花丛旁留着小小缺角')
split_group(11,14,'月亮升到半空中')
split_group(15,19,'熬到很晚会让眼睛更累')
# Split the last two-unit beat into one shot per spoken sentence.
split_group(34,47,'小花园耐心等着明天')
split_group(37,51,'没关系，没做完的事可以稳稳放好')
split_group(38,52,'今晚好好休息，晚安')
assert len(groups)==len(meta)==40
assert groups[0]==(0,0) and groups[1]==(1,1) and groups[2]==(2,2)
assert groups[-1][1]==len(units)-1
# Compute paragraph-local offsets from exact source strings.
para_offsets={}; cursor=0
for p in script['narration_paragraphs']:
 para_offsets[p['id']]=cursor; cursor+=len(p['text'])
unit_offsets={}; used={p['id']:0 for p in script['narration_paragraphs']}
for u in units:
 start=para_offsets[u['paragraph_id']]+used[u['paragraph_id']]
 unit_offsets[u['id']]=(start,start+len(u['text']))
 used[u['paragraph_id']]+=len(u['text'])
shots=[]
for i,((a,b),m) in enumerate(zip(groups,meta)):
 title,scene,direction,acting,before,after,chars,refs,layer=m
 selected=units[a:b+1]
 text=''.join(u['text'] for u in selected)
 ranges=[]
 for u in selected:
  ps,pe=unit_offsets[u['id']]
  ranges.append({'unit_id':u['id'],'paragraph_id':u['paragraph_id'],'start_char':0,'end_char':len(u['text']),
                 'paragraph_start_char':ps,'paragraph_end_char':pe,'text':u['text']})
 char_ids=[] if not chars else chars.split(',')
 outfits={'pipi':'day_v001'} if 'pipi' in char_ids else {}
 shots.append({'id':i,'episode':'ep062','version':'v001','script_version':'v5','paragraph_id':selected[0]['paragraph_id'],
  'source_ranges':ranges,'text':text,'title':title,'scene_id':scene,
  'setting':{'opening':'独立绘本片头；暖色水彩画面，不改变正文状态。','memory_gift':'几天前的温暖赠礼回忆；不强调具体地点。','bedroom_evening':'同一卧室，窗左、桌左、低书架在后墙、床右，中央椭圆地垫。晚饭后至深夜。','bedroom_night':'同一卧室布局；窗外从暮色渐入月夜，拼图与余片状态按连续性表延续。','bedroom_bedtime':'同一卧室夜晚；床右、地垫和拼图板在房间另一侧。'}[scene],
  'location':{'opening':'独立片头构图','memory_gift':'未指定地点的赠礼回忆','bedroom_evening':'皮皮卧室中央地垫','bedroom_night':'皮皮卧室地垫和窗边','bedroom_bedtime':'皮皮卧室床边'}[scene],
  'time_of_day':{'opening':'绘本片头','memory_gift':'几天前','bedroom_evening':'晚饭后、暮色','bedroom_night':'夜晚、月亮升起','bedroom_bedtime':'睡前夜晚'}[scene],
  'story_layer':{'opening':'standalone_opening','memory_gift':'memory','bedroom_evening':'reality','bedroom_night':'reality','bedroom_bedtime':'reality'}[scene],
  'characters':char_ids,'outfits':outfits,'wardrobe_ids':outfits,'action':direction,'visual_direction':direction,
  'emotional_performance':acting,'visual_constraints':'固定图片，不做镜内缩放、平移或局部微动；不得出现文字、水印、拼贴或未由口播支持的道具。',
  'continuity_refs':refs,'transition_from':None if i==0 else i-1,'state_before':before,'state_after':after,
  'image':f'images/shot_{i:02d}.png','motion':'fixed','timing_status':'awaiting_actual_audio','reference_manifest':f'references/shot_{i:02d}.json',
  'prompt_file':f'prompts/shot_{i:02d}.json','reference_sources':[],'source':'new imagegen illustration for this shot; no historical plot-image reuse','illustration_status':'planned'})
assert ''.join(s['text'] for s in shots)==''.join(u['text'] for u in units)
plan={'episode':'ep062','title':'拼图留到明天','version':'v001','script_version':'v5','cover_title':'皮皮留好拼图','cover_title_lines':['皮皮留好','拼图'],
 'fps':25,'transition_s':0.96,'status':'draft_text_continuity_review_pending','shots':shots,'shot_count':len(shots),
 'source_script':'02_100集剧本/用户长稿v5/结构化JSON/ep062.json','timing_basis':'actual_audio','within_shot_motion':'none','cover_independent':True,'actual_audio_measured':False}
(OUT/'storyboard.draft.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
# Explicit object and action state continuity before image generation.
assets={
 'BEDROOM_SPRING_01':{'asset_id':'BEDROOM_SPRING_01','visual_anchor':'暖蜂蜜色木窗位于画面左侧，左窗下为木书桌；后墙有一架低木书架；木床固定在右侧；中央铺一张浅米色椭圆软地垫。夜间窗外月色自然增强。','first_shot':5,'shots':list(range(5,34)),'standard_reference':'references/bedroom_puzzle_reference.png','reference_status':'generated_and_reviewed_as_episode_scene_reference'},
 'PUZZLE_GARDEN_100':{'asset_id':'PUZZLE_GARDEN_100','visual_anchor':'唯一一幅100片天然木质拼图，图案是绿草森林小花园、弯曲浅木小桥及粉白淡紫花丛；外框先完成，花园大半连成一片；唯一缺角在右上花丛边，约剩十几片。','first_shot':1,'shots':list(range(1,34)),'standard_reference':'references/puzzle_garden_reference.png','reference_status':'generated_and_reviewed'},
 'PUZZLE_BOARD_01':{'asset_id':'PUZZLE_BOARD_01','visual_anchor':'一块平整、薄而硬挺的浅蜂蜜色长方木板，比已拼好的花园略大，边缘圆滑、无把手。','first_shot':16,'shots':list(range(16,34)),'standard_reference':'references/puzzle_props_reference.png','reference_status':'generated_and_reviewed'},
 'PUZZLE_BOX_01':{'asset_id':'PUZZLE_BOX_01','visual_anchor':'小巧的敞口蜂蜜棕木盒，无盖；仅收纳尚未拼上的十几片木拼图。','first_shot':3,'shots':list(range(3,5))+list(range(14,34)),'standard_reference':'references/puzzle_props_reference.png','reference_status':'generated_and_reviewed'},
 'COTTON_CLOTH_01':{'asset_id':'COTTON_CLOTH_01','visual_anchor':'轻薄、柔软、米白色素面棉布，不带花纹；只轻覆木板靠拼图右上缺角的一小角。','first_shot':25,'shots':list(range(25,34)),'standard_reference':'references/puzzle_props_reference.png','reference_status':'generated_and_reviewed'},
 'FLOOR_MAT_01':{'asset_id':'FLOOR_MAT_01','visual_anchor':'卧室中央固定的浅米色椭圆软地垫，细软织纹，无图案。','first_shot':2,'shots':list(range(2,29))+[32,33],'standard_reference':'references/bedroom_puzzle_reference.png','reference_status':'generated_and_reviewed'},
 'BED_WOOD_01':{'asset_id':'BED_WOOD_01','visual_anchor':'暖蜂蜜色木床固定在卧室右侧，米白枕头与暖黄色被子。','first_shot':29,'shots':[29,30,31,32,33],'standard_reference':'references/bedroom_puzzle_reference.png','reference_status':'generated_and_reviewed'},
 'CARROT_PLUSH_01':{'asset_id':'CARROT_PLUSH_01','visual_anchor':'唯一橙色胡萝卜布偶，短深绿色叶柄、黑豆小眼，无文字。','first_shot':29,'shots':[29,30,31,32,33],'standard_reference':'03_素材与参数/角色参考图库/v4/初始化与转场评估_v001/角色原图/props_reference.png','reference_status':'existing_registered_character_prop'},
 'BOOKCASE_LOW_01':{'asset_id':'BOOKCASE_LOW_01','visual_anchor':'一架后墙低矮蜂蜜色木书架，底层可以抽出一块大木板，位置固定。','first_shot':5,'shots':list(range(5,34)),'standard_reference':'references/bedroom_puzzle_reference.png','reference_status':'generated_and_reviewed'},
 'WINDOW_WOOD_DOUBLE_01':{'asset_id':'WINDOW_WOOD_DOUBLE_01','visual_anchor':'左墙固定的双扇蜂蜜色木窗，叶纹浅米色窗帘；夜色由暮蓝渐深，月亮升起。','first_shot':5,'shots':list(range(5,17))+list(range(24,34)),'standard_reference':'references/bedroom_puzzle_reference.png','reference_status':'generated_and_reviewed'}
}
# Note: all narrative shot indexes below are zero-based, matching storyboard shot ids.
continuity={'episode':'ep062','version':'v001','review':{'narrative_order':'p000三幅独立片头；p001赠礼回忆后切回晚饭后卧室；拼图由散片到花园大半完成、缺角不变；深夜皮皮改为保存成果；木板承接整片，余片入敞口盒；棉布仅覆缺角一角；皮皮上床后拼图与盒子仍留在房间另一侧。','asset_state':'固定角色、卧室家具、100片花园拼图、木板、余片盒和棉布均有asset_id及标准参考；逐镜状态标记。','status':'pending_second_text_continuity_review'},'assets':assets,'shots':[]}
for s in shots:
 continuity['shots'].append({'id':s['id'],'location':s['location'],'characters':s['characters'],'continuity_refs':s['continuity_refs'],'transition_from':s['transition_from'],'state_before':s['state_before'],'action':s['action'],'state_after':s['state_after']})
(OUT/'continuity.json').write_text(json.dumps(continuity,ensure_ascii=False,indent=2)+'\n')
print(f'DRAFT {len(shots)} shots; exact source coverage={sum(len(s["text"]) for s in shots)} source chars; groups locked to 54 voice units.')
