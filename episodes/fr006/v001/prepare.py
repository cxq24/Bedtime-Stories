from pathlib import Path
import sys
D=Path(__file__).resolve().parent
R=D.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,draft,han
SRC=Path('docs/story-development/forest-residents/结构化JSON/series_v001.json')
ep=next(x for x in read(R/SRC)['episodes'] if x['id']=='FR006')
cast={'旁白':'narrator','小工蜂':'young_worker_bee','蜂姐姐':'bee_sister'}
library=read(R/'03_素材与参数/角色库/manifest.json')
by_role={x['id']:x for x in library['characters']}
META={k:by_role[k] for k in cast.values()}
PHRASING="""树外有/一只大鸟！
蜂姐姐停下|整理花粉的/动作，|朝洞口望去。|小工蜂躲在|一片叶子的/阴影里，|翅膀还在|轻轻抖。
你看见了吗？
听见了。|啾——啾——，|就在上面。
两只蜜蜂一起|安静下来。|过了一会儿，|树外果然又|响了两声。
小工蜂往/里面退。|早上出发前，|她还说自己|今天能飞到|最远的花丛，|现在却不想|出去了。
先等等。|我去看看/洞口附近，|你留在里面。
我不是怕。|我是……|还想把这一格/收拾一下。
那一格早已|收拾干净，|连一小片碎屑|都没有。|蜂姐姐看了看，|没有追问，|从另一侧的/出口|飞了出去。
小工蜂留在/树里，|越听越觉得|声音响。|她把洞口当作|大鸟的嘴，|又觉得那片|晃动的叶子|像翅膀。
没多久，|蜂姐姐/回来了。
跟我到洞口/看一眼就好。|先别往外飞。
小工蜂慢慢|靠过去。|洞口旁，|两根干枝/交叠着。|风一吹，|上面那根蹭着|下面那根，|细细地响。
啾——啾——。
是它？
刚才查看了/附近，|没有发现/你说的大鸟。|今天这声音，|是树枝/发出来的。
风停了，|声音也停了。|小工蜂又等来|一阵风，|听见了完全|一样的两声。
我刚才真的/有点怕。
我也得/先看清楚，|才知道/能不能出去。
那我今天/先去近处的花。|远的明天再说。
她们一起飞向|树下那片小花。|小工蜂落稳，|钻进花心。|等她带着花粉|回来，|干枝又响了。
她在洞口停了|一小会儿，|转头看清楚，|才继续往里飞。
是那两根。|我认得了。
蜂姐姐给她|让开位置。|小工蜂把|花粉卸下来，|这次，|没有再去|收拾那一格|已经很干净的|小空格。""".splitlines()
rows=draft(ep)
LOCAL=[
 ('姐姐',1,'jie','称呼叠词后一字轻声'),('看看',1,'kan','试探性动词叠词第二字轻声'),
 ('等等',1,'deng','动词叠词轻声'),('看了看',2,'kan','重叠试探动作'),
 ('收拾',1,'shi','动词词尾口语轻读'),('干枝',0,'gān','干枯、不含水分'),('细细地响',2,'de','状语结构助词'),
 ('我也得先',2,'děi','需要、必须'),('认得',1,'de','结果补语轻声'),
 ('能不能',1,'bu','A不A问句轻声'),('上面',1,'mian','方位词轻声'),('下面',1,'mian','方位词轻声'),
 ('里面',1,'mian','方位词轻声'),('早上',1,'shang','时间词词尾轻声'),
 ('看清楚',2,'chu','词尾轻声'),('位置',1,'zhi','口语轻声'),('会儿',0,'huìr','会儿为儿化词'),('会儿',1,'r','对应会字儿化标位'),
 ('像翅膀',2,'bǎng','身体部位'),('两只',1,'zhī','动物量词'),('一只',1,'zhī','动物量词'),
 ('当作',0,'dàng','作为、当成'),('钻进',0,'zuān','穿进花心'),('轻轻',0,'qīng','原调'),('发出来',0,'fā','发出声响')]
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
