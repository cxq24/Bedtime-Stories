from pathlib import Path
import json, shutil, hashlib

REPO=Path(__file__).resolve().parents[4]
OUT=REPO/'episodes/fable001/v001'
OUT.mkdir(parents=True,exist_ok=True)
for sub in ['audio/source','images','references','prompts','checks','tools','fonts']:
    (OUT/sub).mkdir(parents=True,exist_ok=True)
rows=[
('pipi','“你退一点！”',.12,0),('lili','“你先退！”',.18,0),('narrator','皮皮和栗栗堵在小桥中间，谁也过不去。',.22,0),
('pipi','“我先上桥的！”',.12,1),('narrator','皮皮说。',.10,1),
('lili','“我也是！”',.12,2),('narrator','栗栗抱紧了篮子。',.18,2),
('narrator','皮皮侧过身，想从旁边挤过去。栗栗也往那边让。',.18,3),
('narrator','咚！两只篮子撞在了一起。',.18,4),('pipi','“你别跟着我动呀！”',.12,4),('lili','“我是在给你让路！”',.18,4),
('narrator','他们又往另一边挪。',.15,5),('narrator','咚！还是过不去。',.22,5),
('narrator','皮皮低头一看，自己的篮子已经挤歪了。栗栗那边，一颗苹果被挤出了篮沿。',.12,6),
('lili','“哎，苹果！”',.10,7),('narrator','栗栗赶紧把它按了回去。',.15,7),('narrator','两个人这才停下来。',.28,7),
('narrator','皮皮看看栗栗，又回头看看身后。',.16,8),('pipi','“这样吧，我先退回去。你过去以后，再换我。”',.26,8),
('narrator','他试着往后退了一步。',.12,9),('lili','“后面还有地方。”',.12,9),('narrator','栗栗说，',.10,9),('lili','“再退一点……好啦！”',.24,9),
('narrator','皮皮退到了岸边。',.10,10),('narrator','栗栗抱着篮子走下桥，站到一旁。',.12,10),('lili','“这回轮到你。”',.22,10),
('narrator','皮皮刚走上桥，又回过头。',.15,11),('narrator','栗栗一愣：',.08,11),('lili','“怎么了？”',.12,11),('pipi','“刚才撞疼你没有？”',.24,11),
('lili','“我没事。”',.12,12),('narrator','栗栗低头摸摸篮子，',.10,12),('lili','“苹果可能有点疼。”',.28,12),
('narrator','皮皮笑了。',.10,13),('pipi','“下次让它先过。”',.15,13),('lili','“那得我抱着它呀！”',.20,13),
('narrator','这回，两个人都笑了。',1.4,14)]
units=[{'id':f'u{i:03}','paragraph_id':f'p{s:03}','speaker':sp,'text':tx,'pause_after_s':pa,'shot_id':s} for i,(sp,tx,pa,s) in enumerate(rows)]
script={'id':'fable001','series':'皮皮森林寓言','version':'v001','title':'你先退，还是我先退？','cover_title':'皮皮小桥让路','source':{'work':'The Two Goats','url':'https://read.gov/aesop/013.html','adaptation':'保留窄桥相遇争路，改为皮皮与栗栗自行协作、幽默收尾。'},'authorization':'用户于2026-12-06要求按已审阅试改稿开始制作视频；替代旧长稿、慢速配音与通用口播开场规则，仅适用于本试片。','script_version':'fable_pilot_v001','narration_paragraphs':[{'id':u['id'],'text':u['text'],'speaker':u['speaker']} for u in units],'cn_characters':sum('\u4e00'<=c<='\u9fff' for u in units for c in u['text']),'voice':{'voice':'zh-CN-XiaoxiaoNeural','baseline_rate':'0%','baseline_pitch':'-2Hz','role_prosody':'same voice, mild role-specific pitch and timing; no dedicated emotional-style API','human_full_listen':'not_certified'}}
(OUT/'script.snapshot.json').write_text(json.dumps(script,ensure_ascii=False,indent=2))
(OUT/'narration-units.json').write_text(json.dumps(units,ensure_ascii=False,indent=2))
(OUT/'剧本.md').write_text('# '+script['title']+'\n\n'+'\n\n'.join(u['text'] for u in units)+'\n')
reg=json.loads((REPO/'03_素材与参数/用户长稿v4角色图库.json').read_text())
for rid in ['pipi','lili']:
    c=next(c for c in reg['characters'] if c['id']==rid)
    f=c['identity_reference']['files'][0]
    p=REPO/f['path']; assert hashlib.sha256(p.read_bytes()).hexdigest()==f['sha256']
    shutil.copyfile(p,OUT/'references'/p.name)

beats=[
('桥中央争路','Wide establishing view, Pipi rabbit stands at LEFT on bridge facing RIGHT, Lili hedgehog at RIGHT facing LEFT; both gripping their own baskets in front, mildly indignant, mouths arguing, big awake attentive eyes. Their noses near each other; impossible to pass. Two grassy banks visible at ends.'),
('皮皮争辩','Medium close view of Pipi at left bridge center facing right, one paw pointing toward LEFT bank behind him while other supports his own oval basket with dusty blue lining and TWO orange carrots. Insistent raised eyebrows, no angry screaming. Lili at right edge listening, his round apple basket partly visible.'),
('栗栗抱紧篮子','Medium close view of Lili at right bridge center facing left, clutches his round dark wicker basket with cream lining and THREE red apples to chest, earnest stubborn expression, sage green vest, compact soft brown spines. Pipi at left edge facing him, long ears attentive.'),
('第一次侧身','Wide medium shot on same bridge center. Both attempt to turn sideways into the NEAR side of bridge simultaneously, facing each other, their bulky baskets almost touching; compressed awkward shoulders and determined faces. Pipi stays physically left and Lili right, both on bridge.'),
('篮子撞上','Medium shot of the TWO baskets contacting side by side at bridge center, Pipi left startled and Lili right exasperated, their paws firmly holding the basket handles. Basket contents remain TWO carrots left and THREE red apples right. No duplicate baskets, no flying fruit.'),
('另一边仍挤住','Slightly wider shot: both now sidle to the FAR side rail instead, but baskets again meet at center. Their shoulder angles differ from previous near-side attempt. Both puzzled and embarrassed, bridge steady, no one falling.'),
('篮子与苹果险情','Close three-quarter detail of the two held baskets and faces looking down. Pipi oval carrot basket tilted slightly but carrots stay inside. At RIGHT Lili round apple basket tilted; exactly ONE red apple sits precariously just above its rim, still touching basket, other TWO red apples inside. Lili alarmed, Pipi concerned. Important rim and apple high in composition, not behind subtitles.'),
('栗栗按回苹果','Medium close view RIGHT Lili quickly pressing the same red apple DOWN INTO his round basket using one paw, basket still supported by other paw. All THREE apples now secure. Pipi at left freezes sympathetically; both stop pushing. No fallen apple in water.'),
('皮皮想到办法','Medium two-character shot on bridge center: Pipi remains at LEFT, turns head over shoulder to look at empty LEFT bank behind him, one paw slightly indicating backward, thoughtful soft eyebrows; Lili right listens and relaxes, holding apples securely. Both baskets upright.'),
('皮皮退后栗栗指路','Wide view: Pipi backing toward LEFT bank, now halfway between bridge center and left end, facing RIGHT toward Lili; Pipi holds own blue-lined carrot basket. Lili remains at bridge center-right facing LEFT and gently gestures toward the free left bank, helpful attentive smile, holding his round apple basket. Never swap their positions.'),
('栗栗下桥让出路','Wide view of LEFT bridge entrance: Pipi is standing safely on LEFT grassy bank slightly farther left, holding carrot basket; Lili has just walked off bridge onto LEFT bank and stands to SIDE of entrance, carrying apple basket. Entire bridge to RIGHT now clear, nobody blocks entrance, both relieved. Right bank in distance.'),
('皮皮回头关心','Medium view at LEFT bridge entrance: Pipi has stepped one or two planks onto bridge heading RIGHT, but turns his head LEFT back toward Lili to ask with gentle concern. Lili stays on LEFT grassy bank beside entrance, surprised questioning eyebrows, holding same apples. Pipi basket upright and unchanged.'),
('栗栗看苹果开玩笑','Medium close Lili safely on LEFT grass beside bridge, looking into his round basket at THREE red apples, lightly touching one apple, playful reassuring smile. Pipi visible on bridge at right foreground turned toward Lili, amused. Apples have no faces and no bandages.'),
('皮皮栗栗互相逗笑','Medium two shot near LEFT bridge entrance: Pipi on first bridge planks at RIGHT of Lili, turned back smiling with naturally bright eyes and gently drooping ears. Lili on LEFT grass lifts his own round apple basket slightly as if answering a joke, wide friendly smile. Two separate baskets still carried by respective owners.'),
('笑着结束','Warm wide closing scene, same bridge and left bank, no sunset time jump: Pipi on bridge near LEFT entrance smiles back at Lili standing on LEFT bank to side. Quietly joyful relaxed body language, same baskets. Plenty of fresh forest space, stable bridge stretching to right bank. No new characters.')]
shots=[{'id':i,'title':title,'action':action,'image':f'images/shot_{i:02}.png','characters':['pipi','lili'],'unit_ids':[u['id'] for u in units if u['shot_id']==i],'actual_start_s':None,'actual_end_s':None} for i,(title,action) in enumerate(beats)]
(OUT/'storyboard.draft.json').write_text(json.dumps({'episode':'fable001','version':'v001','shots':shots,'actual_audio_measured':False},ensure_ascii=False,indent=2))
continuity={'assets':{'bridge':'One stable honey-brown narrow wooden footbridge, TWO simple low horizontal railings, four corner posts; spans stream horizontally LEFT to RIGHT. Grass left bank with fern, right bank with willow. Main camera always from south side; never flip axis.','pipi_basket':'oval light honey wicker, one loop handle, dusty blue cloth lining, TWO orange carrots and green tops; always owned by Pipi','lili_basket':'round darker brown wicker, one loop handle, cream cloth lining, THREE red apples; always owned by Lili','apple':'One of three red apples rises to rim in shot06, is pressed back in shot07, no apple ever falls out.','wardrobe':'Pipi no cap, no clothing or shoes. Lili ONLY sage-gray green vest, no scarf. Daylight throughout.'},'shots':[{'shot_id':s['id'],'state':s['action'],'previous_shot':s['id']-1 if s['id'] else None} for s in shots],'text_review_pass_1':'passed: opposing paths to reciprocal yielding; Pipi left bank→bridge→left bank→bridge, Lili right side→left bank; no unexplained teleport','text_review_pass_2':'passed: two baskets remain distinct, two carrots and three apples, rim apple never falls; same bridge daylight and camera axis','image_review':'pending'}
(OUT/'continuity.json').write_text(json.dumps(continuity,ensure_ascii=False,indent=2))
(OUT/'PRODUCTION_STATE.json').write_text(json.dumps({'status':'preproduction','source_user_approved':True,'voice_rate_user_override':'normal 1x','new_characters':False,'image_review':'pending','technical_checks':'pending','human_full_watch':'not_certified','user_acceptance':'pending','published':False},ensure_ascii=False,indent=2))
print(OUT)
