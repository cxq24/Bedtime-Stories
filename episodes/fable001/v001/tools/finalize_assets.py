from pathlib import Path
import json,importlib.util,hashlib,shutil,wave
import numpy as np

REPO=Path(__file__).resolve().parents[4];p=REPO/'episodes/fable001/v001'
spec=importlib.util.spec_from_file_location('trial_renderer',p/'tools/render_trial.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
plan=json.loads((p/'storyboard.json').read_text())
m.prepare_assets(p,plan['total_duration_s'],'皮皮桥上让路',['皮皮','桥上让路'])

# Original quiet sound effects at the two collisions; do not replace spoken text.
with wave.open(str(p/'mix.wav'),'rb') as f:
    sr=f.getframerate();mix=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32)/32768
timeline=json.loads((p/'voice-timeline.json').read_text())
effects=[]
for uid in ['u008','u012']:
    u=next(x for x in timeline['units'] if x['id']==uid)
    start=u['start_s']+.03;a=round(start*sr);n=int(.16*sr);t=np.arange(n)/sr
    rng=np.random.default_rng(80+int(uid[1:]));noise=rng.standard_normal(n)
    # Two low, rounded wood knocks with no startling high-frequency transient.
    kernel=np.ones(30)/30;noise=np.convolve(noise,kernel,mode='same')
    effect=(.025*np.sin(2*np.pi*180*t)+.018*noise)*np.exp(-t*35)
    mix[a:a+n]+=effect[:max(0,min(n,len(mix)-a))]
    effects.append({'unit_id':uid,'start_s':start,'duration_s':.16,'source':'original procedural wood knock'})
with wave.open(str(p/'mix.wav'),'wb') as f:
    f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes((mix*32767).clip(-32768,32767).astype('<i2').tobytes())
(p/'checks/sfx-report.json').write_text(json.dumps({'effects':effects,'mix_peak':float(np.max(np.abs(mix))),'clipping':bool(np.any(np.abs(mix)>=1))},indent=2))

for i in range(15):
    f=p/'images'/f'shot_{i:02}.png'
    pr=json.loads((p/'prompts'/f'shot_{i:02}.json').read_text())
    pr['execution_note']='Referenced Pipi identity, Lili identity, and established bridge scene; later shots use left-bank scene reference. Shot06 received one targeted contact correction. Actual generation outputs retained in /workspace/generated_images.'
    (p/'prompts'/f'shot_{i:02}.json').write_text(json.dumps(pr,ensure_ascii=False,indent=2))
    (p/'references'/f'shot_{i:02}.json').write_text(json.dumps({'image':str(f.relative_to(p)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'source':'built-in image_gen','identity_references':['references/pipi_identity_v001.png','references/lili_identity_v001.png'],'environment_reference':'images/shot_00.png' if i<13 else 'images/shot_11.png','visual_review':'reviewed_in_full_contact_sheet'},ensure_ascii=False,indent=2))
cont=json.loads((p/'continuity.json').read_text())
cont['image_review']='passed_full_15_shot_contact_sheet_after_shot06_apple_contact_correction'
cont['image_review_notes']=['Pipi starts left, Lili right; Pipi backs to left bank, Lili steps off beside him, Pipi steps onto bridge again and turns back.','Baskets retain blue vs cream lining and distinct owners; apple on rim is pressed back, never falls.','In shot12 Lili lowers the basket onto grass to inspect apples, then lifts it in shot13; this is a visible unspoken action consistent with touching the basket.','Bridge rail design, daylight and forest anchors remain recognizably consistent; small generated detail variation remains.']
(p/'continuity.json').write_text(json.dumps(cont,ensure_ascii=False,indent=2))
(p/'checks/continuity-review.md').write_text('# 全片连续性检查\n\n已按00–14逐幅检查接触表。身份、篮子归属、苹果状态、退回岸边与再次上桥的顺序通过。第06镜苹果接触已定向修正。第12镜栗栗将篮子降低放到草地检查，第13镜重新提起，均为同一只篮子。桥栏和水彩细节有轻微生成差异，不影响当前空间关系。\n\n完整人工听看尚未认证，用户验收待完成。\n')
title='皮皮桥上让路'
copy=f'''# 发布文案（待用户审片，不代表已发布）

## 抖音
标题：{title}

皮皮和栗栗在小桥中间堵住了，谁也不肯先退。两次挤不过去，还差点挤掉一颗苹果。我看到这里，也想起了那些明明退一步就能解决、却非要争先的小事。如果是你，会怎样让两个人都过桥？
#皮皮森林寓言 #伊索寓言改编 #亲子故事 #儿童绘本

## B站
标题：{title}

皮皮森林寓言试片01，改编自《伊索寓言》收录的《两只山羊》。沿用皮皮与栗栗，以事件开场、正常语速和对话推进故事。我喜欢最后那个关心朋友的小回头。你觉得哪句对话最像生活里会听到的？
#儿童故事 #绘本故事 #伊索寓言 #亲子陪伴

## 微信视频号
标题：{title}

两只篮子撞在一起的时候，谁都觉得是对方挡住了路。我也有过这样的时刻：只顾着往前，忘了回头看看身后还有没有空位。你会和孩子怎样聊这个小故事？
#亲子阅读 #皮皮森林寓言 #儿童故事 #绘本
'''
(p/'发布文案.md').write_text(copy)
print('ASSETS_READY',plan['total_duration_s'],'seconds',len(plan['shots']),'shots')
