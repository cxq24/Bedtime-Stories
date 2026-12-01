import json
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
units=json.loads((OUT/'narration-units.json').read_text())
U={u['id']:u for u in units}
# title, unit IDs, visual direction, time, characters, state before, state after, continuity IDs
S=[
('片头：邀请听故事',['p000_u01'],'皮皮在卧室的小书桌旁抬头向观众亲切招手，神情开朗温和；窗边春光柔和，画面是独立的故事邀请，不做后文的具体动作。','独立片头暖日光',['pipi'],'独立片头，不接正文动作。','邀请听众进入故事。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_PUZZLE_01']),
('片头：小芽换了位置',['p000_u02'],'独立的窗台花盆特写：红陶盆里的向日葵苗已有四片小真叶；木窗和浅绿花窗帘柔焦在后，不出现角色，构图与正文不同。','独立片头暖日光',[],'独立片头。','片头展示故事核心植物。',['LOC_BEDROOM_01','PROP_POT_01','PLANT_SUNFLOWER_01','PROP_CURTAIN_01']),
('片头：更舒服的阳光',['p000_u03'],'从窗台斜侧面看向宽木窗，四片真叶朝一片明亮温暖的阳光舒展；窗帘尚未接触叶片，无角色，作为独立主题邀请画面。','独立片头暖日光',[],'独立片头。','以阳光引出位置和舒适主题。',['LOC_BEDROOM_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('春风暖了起来',['p001_u04','p001_u05'],'卧室窗台全景，春光柔暖；同一红陶盆在左端，向日葵苗清楚有四片嫩绿真叶，帘角垂在其旁但未吹起。','春日暖光',['pipi'],'盆仍在窗台最左角，苗已有四片真叶。','春日变暖并呈现四片真叶。',['LOC_BEDROOM_01','PROP_POT_01','PLANT_SUNFLOWER_01','PROP_CURTAIN_01']),
('小苗长高了一截',['p001_u06'],'同一小苗与窗台横木作比例对照，四片真叶、短直茎；只显出比刚发芽时高了一点点，不夸张成熟或开花。','春日暖光',[],'苗有四片真叶，仍矮小。','让观众看清苗已稍微长高。',['LOC_BEDROOM_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('傍晚做拼图时起风',['p001_u07','p001_u08'],'皮皮坐在卧室左侧小木桌前拼儿童拼图，几块拼图片在桌面；右侧宽窗微微半开，浅绿花窗帘轻轻鼓起，花盆仍在窗台左角。','傍晚微风',['pipi'],'皮皮在小桌拼图；花盆左靠窗框，窗扇半开。','春风一阵阵从半开窗吹进来。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_PUZZLE_01','PROP_CURTAIN_01','PROP_POT_01']),
('窗台传来沙沙声',['p002_u09'],'皮皮停下手中拼图，耳朵轻轻竖起、眼神转向右边窗台；桌面拼图还在，花盆和帘子在远处。','傍晚微风',['pipi'],'皮皮坐桌边拼图，风吹窗帘。','他听到窗台方向极轻的沙沙声。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_PUZZLE_01','PROP_CURTAIN_01']),
('放下拼图走向窗台',['p002_u10'],'皮皮把一块拼图轻放回桌面，身体刚转向窗台，目光专注而好奇；花盆在远处左窗边，保持空间方位清楚。','傍晚微风',['pipi'],'皮皮在小桌，拼图在手；花盆仍左靠窗。','拼图留在桌上，皮皮离桌走近窗台。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_PUZZLE_01','PROP_POT_01']),
('花盆靠窗框太近',['p002_u11'],'从窗台侧面近景显示红陶盆在木窗最左端，离窗框和帘角很近；四片叶子完好，皮皮从旁俯身查看。','傍晚微风',['pipi'],'花盆处于最左角，叶片靠近帘角。','看清小苗长高后更接近帘角扫动路径。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PLANT_SUNFLOWER_01','PROP_CURTAIN_01']),
('花窗帘向里飘',['p002_u12'],'浅绿小叶花纹棉帘从窗户左侧向室内鼓起，半开窗透进春风；花盆仍在左角，皮皮在旁注视。','傍晚微风',['pipi'],'风从半开窗进入；帘子平垂在窗左，花盆在左角。','帘子随风向屋内飘。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_CURTAIN_01','PROP_POT_01']),
('帘角扫到最上层叶子',['p002_u13'],'特写浅绿棉帘柔软的下角轻轻擦过小苗最上面一片真叶；叶子完整没有折断，其他三片仍在，画面明确展示轻触的路径。','傍晚微风',[],'帘角在风中靠近最高叶片。','帘角一次轻扫到顶叶，没有伤害。',['LOC_BEDROOM_01','PROP_CURTAIN_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('叶尖轻轻晃动',['p003_u14'],'只拍四片真叶中的最上方叶尖轻晃的近景；帘角刚从旁边掠过，不增加叶片或额外植物。','傍晚微风',[],'帘角刚刚轻碰顶叶，四片叶子完整。','叶尖因帘角轻轻晃动。',['LOC_BEDROOM_01','PROP_POT_01','PLANT_SUNFLOWER_01','PROP_CURTAIN_01']),
('细茎也站不稳',['p003_u15'],'低角度窗台近景，细嫩的绿色茎带四片叶子微微摇晃，土面稳定，盆没有倾倒；不使用夸张弯折。','傍晚微风',[],'叶尖在帘角扫动后摇晃。','细茎跟着轻微不稳但没有受伤。',['LOC_BEDROOM_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('皮皮替小苗难过',['p003_u16'],'皮皮蹲在窗台边，眉眼柔和地露出一点担心和同情，目光落在小苗上；用小苗和被帘角挤到的窗边表现比喻，不画座椅或拟人脸。','傍晚微风',['pipi'],'皮皮看见小苗被帘角扫到。','他体会到小苗似乎被挤着、觉得委屈。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PLANT_SUNFLOWER_01','PROP_CURTAIN_01']),
('皮皮觉得窗台太小',['p003_u17'],'皮皮略微皱眉环顾窗台，视线从花盆移向窗沿，表情是认真思考而非夸张难过；花盆仍在左角。','傍晚微风',['pipi'],'小苗仍靠近飘动的帘角。','皮皮开始怀疑窗台空间不够。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PROP_CURTAIN_01']),
('想过把小苗搬远',['p003_u18'],'皮皮站在窗边低头想办法，目光先看向窗外远处再回到窗台；不出现院子、客厅、大桌或想象气泡，维持本室连续场景。','傍晚微风',['pipi'],'皮皮在卧室窗台旁思考。','暂时想到搬到远处，但尚未动盆。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01']),
('重新打量整段窗台',['p004_u19'],'宽幅室内构图，皮皮从左端向右仔细观察整条长木窗台；盆在左端，水壶和合上的画册靠右，中间空间部分可见。','傍晚微风',['pipi'],'所有物件保持原位，皮皮站在窗前。','皮皮开始重新检查可用空间。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PROP_WATERING_CAN_01','PROP_ALBUM_01']),
('发现窗台其实不小',['p004_u20'],'皮皮顺着窗台看去，发现右侧有空处；画册和水壶分别占据两端但中间仍有空隙，表情由困惑转为发现。','傍晚微风',['pipi'],'盆在左端，水壶和画册占着部分位置。','皮皮看见窗台空间充足，不必换房间。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PROP_WATERING_CAN_01','PROP_ALBUM_01']),
('花盆挤在最左角',['p004_u21'],'从上方斜看左端窗台：红陶花盆几乎贴近左窗框，四叶苗靠近帘角；右侧仍有一大片空木窗台。','傍晚微风',[],'花盆在左端，周围紧靠窗框。','确认盆的位置才造成局促感。',['LOC_BEDROOM_01','PROP_POT_01','PLANT_SUNFLOWER_01','PROP_CURTAIN_01']),
('中间偏右有阳光空位',['p004_u22'],'窗台横向构图突出中间偏右一大片平整受光空位；左边是原花盆，右边有水壶，帘子固定在窗口左侧。','傍晚暖阳',[],'原盆仍在最左角，空位清楚可辨。','找到适合将整盆平移的新位置。',['LOC_BEDROOM_01','PROP_POT_01','PROP_WATERING_CAN_01','PROP_CURTAIN_01']),
('先挪开小水壶',['p004_u23'],'皮皮用一只手轻轻把浅黄小水壶往窗台右边移出一点，另一手未碰植物；原画册留在左侧，盆仍在原处。','傍晚暖阳',['pipi'],'花盆还在左角，水壶靠窗台右边。','水壶暂时向右腾开空间。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_WATERING_CAN_01','PROP_POT_01','PROP_ALBUM_01']),
('双爪托住红陶盆底',['p004_u24'],'皮皮弯腰，两只小爪稳稳托住红陶盆底座两侧，动作谨慎；不抓茎叶、不倾斜花盆，盆仍靠近原左侧位置。','傍晚暖阳',['pipi'],'水壶已移开，盆仍在原处。','准备平移整盆，植物未被触碰。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('慢慢平移到新空位',['p004_u25'],'皮皮双爪托盆底，正沿窗台水平、平稳地把花盆从左端移向中间偏右空处；画面让旧位置与目标位置关系清楚。','傍晚暖阳',['pipi'],'盆在左端，右侧已有腾出的空间。','整盆向右平移，未抬高到别处或搬出窗台。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('擦净盆底水渍',['p005_u26'],'新位置上的花盆已放稳，皮皮用干净浅米色棉布擦掉盆底旁一小块水渍，抹布只触木窗台，不擦植物。','傍晚暖阳',['pipi'],'花盆已在中右位置，底下有小水印。','水印被擦干，幼苗和盆没有移动。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PLANT_SUNFLOWER_01','PROP_CLOTH_01']),
('检查四个盆底角',['p005_u27'],'皮皮蹲着从侧面确认红陶盆四个底角都平稳贴在木窗台上，手停在盆旁不摇盆；苗的四片叶完整。','傍晚暖阳',['pipi'],'盆在中右新位置，水渍已擦净。','确认盆放得平稳。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('水壶摆在叶片之外',['p005_u28'],'皮皮将浅黄小水壶放在红陶盆右侧，保持壶嘴、把手和四片叶子之间有空隙；左侧画册留在原位。','傍晚暖阳',['pipi'],'盆在中右位置，水壶暂放更右。','水壶回到盆旁顺手处但不挤叶片。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PROP_WATERING_CAN_01','PROP_ALBUM_01']),
('春风又从窗外吹来',['p005_u29'],'半开的木窗外绿树被春风轻拂，室内窗台上盆、苗、水壶、画册全处于新稳定布局；皮皮在一旁观察。','傍晚微风',['pipi'],'新位置已安定，窗帘仍在左侧。','另一阵春风进入卧室。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PROP_CURTAIN_01','PROP_WATERING_CAN_01']),
('窗帘依然欢快鼓起',['p005_u30'],'浅绿花窗帘从左向屋内鼓起，布料有轻柔弧线；新位置的花盆在中右，叶片距离帘角明显很远。','傍晚微风',[],'风吹来，窗帘向内。','帘子继续摇动，位置不变。',['LOC_BEDROOM_01','PROP_CURTAIN_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('新位置隔开安全距离',['p005_u31'],'从侧面看窗帘与新位置的四叶幼苗之间保留明显空隙，皮皮在后景满意地观察；没有任何帘布接触叶片。','傍晚微风',['pipi'],'窗帘在左，盆已在中右。','新位置形成安全距离，植物没有再被扫到。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_CURTAIN_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('帘角够不到叶片了',['p005_u32'],'近景呈现叶片安稳静立，浅绿帘角在远处吹动；四片叶子无擦碰、无折损。','傍晚微风',[],'帘角依旧摇晃但离幼苗有距离。','小苗不再被帘角扫到。',['LOC_BEDROOM_01','PROP_CURTAIN_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('微风里稳稳站着',['p006_u33'],'四叶小苗在中右窗台的柔和风里直立，红陶盆稳稳落在窗台；茎没有倾倒，房间暮色柔和。','夕阳时分',[],'苗已安全移到中右位置，窗帘仍在左。','风里幼苗稳定站立。',['LOC_BEDROOM_01','PROP_POT_01','PLANT_SUNFLOWER_01','PROP_CURTAIN_01']),
('最上面的叶子朝夕阳伸展',['p006_u34'],'对着窗外金色夕阳，四叶苗中最上方一片嫩叶稍稍朝光展开；其他三片叶不变，皮皮温柔地看着。','夕阳时分',['pipi'],'幼苗稳定无触碰，四叶清楚。','顶叶向夕阳舒展一点点。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('皮皮也觉得畅快',['p006_u35'],'皮皮在窗边看着稳稳的小苗，眉眼舒展开、嘴角轻轻扬起，耳朵自然放松；开心但克制。','夕阳时分',['pipi'],'小苗稳定，皮皮一直观察。','皮皮感到轻松、畅快。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PLANT_SUNFLOWER_01']),
('不一定要搬去很远',['p006_u36'],'皮皮和卧室窗台同框；他从窗外远处的树影收回目光，转而看向刚调整好的窗台，画面仍完全在原卧室。','夕阳时分',['pipi'],'刚完成一个小小的位置改变。','理解不舒服时未必需要远距离搬家。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01']),
('身边挪一点就合适',['p006_u37'],'窗台横向全景显示盆只从最左角挪至中右空处；皮皮温和满意地站在旁边，房间依然如常。','夕阳时分',['pipi'],'盆已在安全新位置。','发现轻轻调整身边环境就能舒服。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PROP_CURTAIN_01']),
('夜里想起白天的发现',['p007_u38'],'同一卧室夜景，皮皮洗漱后换浅色睡衣和深蓝星星睡帽，躺回木床；远处窗台植物还在新位置。','安静夜晚',['pipi'],'盆留在中右窗台，皮皮从窗边回到床。','皮皮躺下想起白天的小调整。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PROP_PILLOW_01']),
('脖子下有一点空',['p007_u39'],'侧面床上近景，皮皮安静感受米白大枕头和肩颈间的小空隙，神情平静专注，不苦恼。','安静夜晚',['pipi'],'皮皮已躺下，头在大枕头上。','注意到颈下略有空隙。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_PILLOW_01']),
('把枕头挪松一寸',['p007_u40'],'皮皮用一只小爪把大枕头往肩膀方向轻轻挪近一点点；动作小而清楚，头部和床保持原位。','安静夜晚',['pipi'],'颈下有小空隙，枕头稍远。','枕头向肩侧挪松约一寸。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_PILLOW_01']),
('长耳朵顺顺垂下',['p007_u41'],'调整后皮皮两只长耳朵顺势舒适地垂落在枕边，眉眼放松；枕头位置保持刚调整后的状态。','安静夜晚',['pipi'],'枕头已经轻轻挪近。','耳朵舒适垂下，身体放松。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_PILLOW_01']),
('毛毯盖好玩偶抱好',['p007_u42'],'皮皮躺在原床上，暖黄色毛毯盖好身体，双臂抱着橙色胡萝卜玩偶；睡帽和睡衣保持一致。','安静夜晚',['pipi'],'皮皮躺床，枕头已调好。','毛毯盖好，玩偶抱稳。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_BLANKET_01','PROP_CARROT_PLUSH_01']),
('还是原来的房间',['p007_u43'],'从床侧望向全景，家具、宽木窗、帘、窗台花盆和夜灯都在原位；皮皮在床上安静休息。','安静夜晚',['pipi'],'夜间卧室与白天相同，只有天色变化。','确认房间没有改变。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PROP_PILLOW_01','PROP_BLANKET_01']),
('找到今晚新的舒服',['p007_u44'],'皮皮抱着胡萝卜玩偶露出安心的微笑，枕头、毛毯在刚才的位置，窗台小苗远处安静可见。','安静夜晚',['pipi'],'房间不变，枕头只挪近一寸。','皮皮通过小调整感到舒适。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_PILLOW_01','PROP_BLANKET_01','PROP_CARROT_PLUSH_01']),
('给小朋友的轻声邀请',['p008_u45'],'皮皮在床上平静地看向自己的枕头和脚尖，表情温和放松；画面留出低部字幕空间，不增加第二个孩子。','安静夜晚',['pipi'],'皮皮安然躺在床上。','为听众提供温和的身体感受邀请。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_PILLOW_01']),
('轻轻挪一挪枕头或脚丫',['p008_u46'],'皮皮只微微移动一只脚趾并把爪子放在枕边，姿态自然，不离开床、不改变房间和窗台。','安静夜晚',['pipi'],'皮皮已躺好，枕头位置适宜。','画面表现一个很小的舒适调整。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_PILLOW_01']),
('找到舒服的位置',['p008_u47'],'安静夜景收尾，皮皮在同一床上安睡，暖黄毯子和胡萝卜玩偶在怀中；窗台红陶盆与四片叶子远处可见，温柔渐静。','安静夜晚',['pipi'],'睡前安排已完成。','结束在安全、安稳的卧室睡眠状态。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PROP_PLANT_01','PROP_BLANKET_01','PROP_CARROT_PLUSH_01']),
('晚安收尾',['p008_u48'],'更安静的卧室夜景，皮皮已经闭眼安睡，枕头与毯子保持刚才位置；远处窗台上的四叶小苗安稳停在新位置。','安静夜晚',['pipi'],'皮皮已找到舒服姿势。','晚安结束，画面平静留白。',['LOC_BEDROOM_01','CHAR_PIPI_01','PROP_POT_01','PROP_PLANT_01','PROP_BLANKET_01','PROP_CARROT_PLUSH_01'])
]
shots=[]
for i,(title,ids,visual,tod,chars,before,after,assets) in enumerate(S):
    ranges=[]
    for uid in ids:
        u=U[uid]; ranges.append({'unit_id':uid,'start_char':0,'end_char':len(u['text'])})
    text=''.join(U[x]['text'] for x in ids)
    pid=U[ids[0]]['paragraph_id']
    sleep=pid in {'p007','p008'}
    outfits={'pipi':'sleep_v001' if sleep else 'day_v001'} if 'pipi' in chars else {}
    shots.append({'id':i,'title':title,'paragraph_id':pid,'source_ranges':ranges,'text':text,
      'location':'皮皮卧室窗台与小木桌' if pid not in {'p007','p008'} else '皮皮卧室床边',
      'time_of_day':tod,'layer':'reality','characters':chars,
      'character_reference_manifest':'references/episode_cast.json',
      'character_references':({'pipi':['references/pipi_identity_v001.png','references/pipi_sleep_wardrobe.png' if sleep else 'references/pipi_wardrobe_v001.png']} if 'pipi' in chars else {}),
      'wardrobe_ids':outfits,'visual_direction':visual,'action':visual,'continuity_refs':assets,
      'state_before':before,'state_after':after,'transition_from':None if i==0 else i-1,'image_status':'planned',
      'image_path':f'images/shot_{i:02}.png','image':f'images/shot_{i:02}.png','motion':'fixed',
      'reference_manifest':f'references/shot_{i:02}.json','transition_to':i+1 if i+1<len(S) else None})
plan={'episode':'ep054','title':'小芽换了个位置','cover_title':'皮皮挪好小花盆','cover_title_lines':['皮皮挪好','小花盆'],'theme':'舒服可以通过细小调整找到',
      'version':'v001','script_version':'v5','status':'audio_locked_pending','shots':shots,
      'total_duration_s':None,'actual_audio_measured':False,'max_visible_duration_s':None}
assert ''.join(s['text'] for s in shots)==''.join(u['text'] for u in units)
(OUT/'storyboard.draft.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
print('DRAFT',len(shots),'shots, complete text',sum(len(u['text']) for u in units),'chars')
