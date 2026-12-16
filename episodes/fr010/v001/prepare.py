from pathlib import Path
import sys
D=Path(__file__).resolve().parent
R=D.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,draft,han
SRC=Path('docs/story-development/forest-residents/结构化JSON/series_v001.json')
ep=next(x for x in read(R/SRC)['episodes'] if x['id']=='FR010')
cast={'旁白':'narrator','团团':'tuantuan','松鸦':'jay'}
library=read(R/'03_素材与参数/角色库/manifest.json')
by_role={x['id']:x for x in library['characters']}
META={k:by_role[k] for k in cast.values()}
PHRASING="""这棵枫树，|还会结榛子？
一颗榛子/落在|他面前，|轻轻碰了碰/树根。|团团抬头看，|枝上只有|宽宽的枫叶。
他今天忙着|给新家铺床，|带来的榛子|已经吃完。|正准备/去找些吃的，|脚边又落下|一颗橡果。
还会结这个？
他绕到树干/另一边，|看见松鸦藏在|叶子后面，|嘴里还衔着|一小块果仁。
找到了。|是你！
松鸦把果仁/放在|枝杈上。
我想等你/吃完再下来。|你抬头/抬得太快了。
你怎么知道/我饿了？
你刚才把/小篮子|翻过来，|连底下那点/碎屑|都倒出来看了。
团团不好意思地|捧起榛子。|他们在树根旁|分着吃，|松鸦告诉他，|过了前面的/矮灌木，|就有一片榛树。
第二天下午，|团团沿着那条路/回来，|抱着自己找到的/果子。|经过松鸦的/旧树洞时，|忽然听见一串|噼里啪啦的/声音。
一片盖着洞口的/树皮|被风掀开，|里面的几颗|坚果滚出来，|顺着斜枝|往下滑。
松鸦！|你的果子出来了！
松鸦正在/另一边|衔东西，|赶回来时，|一颗榛子/刚滑到枝头。|团团趴在粗枝上，|把尾巴绕到/一边，|用爪子拦住它，|又接住后面|两颗。
他们把果子|搬回树洞，|松鸦找到|更合适的/树皮。|团团从里面/托一托，|松鸦在外面/试了试，|盖子这次/卡稳了。
幸好你路过。|差点都/滚下去。
昨天掉下来的/我吃了，|今天掉下来的，|可得还你。
松鸦看看他，|才明白过来，|笑得差点|又把盖子/碰开。
傍晚，|团团拿出/自己带回来的/果子，|留下一颗/最大的，|放在松鸦面前。
这颗是那片/榛树上找到的。|不是枫树结的。
我知道。|不过，|昨天那棵枫树/表现也不错。
两位朋友|坐在树枝上，|剥开果壳。|头顶的枫叶/晃了晃，|这次什么/也没掉下来。""".splitlines()
rows=draft(ep)
LOCAL=[
 ('榛子',0,'zhēn','榛树的榛'),('榛子',1,'zi','名词词尾轻声'),
 ('榛树',0,'zhēn','食用坚果的树'),('橡果',0,'xiàng','橡树的果实'),
 ('果仁',1,'rén','果壳内可食部分'),('衔着',0,'xián','用嘴夹住'),('衔着',1,'zhe','状态助词'),
 ('衔东西',0,'xián','用嘴夹住'),('东西',1,'xi','名词词尾口语轻声'),
 ('结榛子',0,'jiē','植物结出果实'),('结这个',0,'jiē','植物结果'),('枫树结的',2,'jiē','结出果实'),
 ('可得还你',1,'děi','需要、必须'),('可得还你',2,'huán','归还给对方'),
 ('卡稳',0,'qiǎ','夹紧固定而不是卡片'),('枝杈',1,'chà','分岔的枝'),
 ('剥开',0,'bāo','剥掉果壳的口语读法'),('果壳',1,'ké','坚果的硬壳'),
 ('小篮子',2,'zi','词尾轻声'),('碎屑',1,'xiè','食物碎渣'),('铺床',0,'pū','平铺布置'),
 ('算了',1,'le','体词轻声'),('看看',1,'kan','叠用试探'),('盖子',1,'zi','名词词尾轻声'),
 ('尾巴',1,'ba','名词词尾轻声'),('树皮',1,'pí','植物外皮'),('笑得',1,'de','程度补语助词'),
 ('台词',1,'cí','词汇示例'),('倒出来',0,'dào','把篮中的屑倾出'),('出来了',1,'lái','趋向动词'),
]
for r,line in zip(rows,PHRASING,strict=True):
 assert line.replace('|','').replace('/','')==r['display'], (r['id'],line,r['display'])
 r['context_reviewed']=True
 r['review_note']='逐句核对语境和播读提示；正式指定字典逐项查验、合成音频核听未完成。尚未提交外部服务。'
 r['decisions']={}
 for word,at,target,reason in LOCAL:
  start=0
  while True:
   j=r['display'].find(word,start)
   if j<0:break
   i=j+at;r['pinyin'][i]=target
   r['decisions'][str(i)]=dict(word=word,target=target,basis=reason,check='合成后复听')
   start=j+1
 for h in r['hints']:
  r['pinyin'][h['index']]=h['target']
  r['decisions'][str(h['index'])]=dict(word=h['word'],target=h['target'],basis=h['meaning'],check='合成后复听')
validate(ep,rows)
write(D/'script.snapshot.json',ep)
write(D/'reading.json',rows)
write(D/'voice_cast.json',[dict(id=k,name=v['name'],voice=v['voice'],identity=v['identity']) for k,v in META.items()])
write(D/'phrasing.json',PHRASING)
(D/'phrasing.txt').write_text('\n'.join(PHRASING)+'\n')
print(ep['id'],len(rows),'source units;',sum(len(i.split('|')) for i in PHRASING),'review phrases; no synthesized audio')
