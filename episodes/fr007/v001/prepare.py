from pathlib import Path
import sys
D=Path(__file__).resolve().parent
R=D.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,draft,han
SRC=Path('docs/story-development/forest-residents/结构化JSON/series_v001.json')
ep=next(x for x in read(R/SRC)['episodes'] if x['id']=='FR007')
cast={'旁白':'narrator','红翼鸟妈妈':'redwing_mother','小乌鸦':'young_crow','皮皮':'pipi'}
library=read(R/'03_素材与参数/角色库/manifest.json')
by_role={x['id']:x for x in library['characters']}
META={k:by_role[k] for k in cast.values()}
PHRASING='怎么又浅了/一点？\n她在刚搭好的/鸟巢里|转了个身。|巢底的一边，|鼓起一个/圆圆的小包。|她换个方向坐，|还是硌着。\n今天巢里/还没有蛋，|她想先把里面/铺舒服些。|小乌鸦衔来/一团干草，|热心地放在/旁边。\n再垫一层，|就平了。\n鸟妈妈把草/理开，|铺上去。|鼓包低了/一点，|巢口却离她/更近了。\n还是不对。\n那就把四周/也加高！\n他飞出去，|又送来几根/细枝。|皮皮路过/树下，|看见枝条/进进出出，|好奇地停住。\n你们在造/第二层楼吗？\n我们在弄平/一个地方。\n鸟妈妈低头/看看|越来越厚的/巢底，|又看看那堆/等着加上去的|细枝。\n先别送了。|我要看看，|下面到底/是什么。\n可刚才/那些草，|不就白铺了？\n草还用得上。|先掀开一点。\n她用嘴轻轻/拨开|最上面的草。|下面还有/一层细根。|她又理开/细根，|露出一个/棕色的小尖头。\n一颗圆滚滚的/大橡果，|夹在最底下的/材料里。\n它怎么进去/了？\n可能是我/衔这团草的|时候，|一起带来的。|现在找到/它了。\n她把橡果/衔出来，|放在稳稳的/枝杈上，|再一层层/理好干草。|这回，|她坐下，|巢底终于/不顶着她了。\n现在舒服吗？\n舒服了。|还多出/不少草。\n小乌鸦把/多余的细枝|叼回一旁，|没有继续往/巢上放。\n我刚才只想着，|带更多东西/过来帮忙。\n你已经帮了忙。|现在我想/试着坐一会儿，|你陪我/等一等就好。\n小乌鸦落在/旁边。|风吹过，|巢里的草/轻轻动了一下，|没有再鼓起/小包。\n皮皮准备/走时，|抬头看见/那颗橡果|还卡在/枝杈间。\n那个要/留着吗？\n留在外面/就好。|别再给我/垫回来了。'.splitlines()
rows=draft(ep)
LOCAL=[('硌着', 0, 'gè', '被硬物抵硌；与 FR002 读音一致'), ('硌着', 1, 'zhe', '动作持续助词'), ('还是', 0, 'hái', '依然'), ('铺舒服', 0, 'pū', '铺平垫料'), ('舒服', 1, 'fu', '轻声'), ('铺上去', 0, 'pū', '铺平垫料'), ('白铺', 1, 'pū', '铺平垫料'), ('干草', 0, 'gān', '干燥草料'), ('地方', 1, 'fang', '地点，后一字轻声'), ('好奇地', 2, 'de', '状语结构助词'), ('看看', 1, 'kan', '叠用动词口语轻读'), ('想着', 1, 'zhe', '持续助词'), ('等着', 1, 'zhe', '持续助词'), ('用得上', 1, 'de', '可能补语标记'), ('掀开', 0, 'xiān', '揭起'), ('衔', 0, 'xián', '用嘴含着'), ('上面', 1, 'mian', '方位词轻声'), ('下面', 1, 'mian', '方位词轻声'), ('里面', 1, 'mian', '方位词轻声'), ('外面', 1, 'mian', '方位词轻声'), ('露出', 0, 'lù', '显出'), ('夹在', 0, 'jiā', '处在两个材料之间'), ('枝杈', 1, 'chà', '树的分叉'), ('卡在', 0, 'qiǎ', '夹住而无法移动'), ('落在', 0, 'luò', '停落在枝上'), ('时候', 1, 'hou', '轻声'), ('出去', 1, 'qu', '方向补语轻读'), ('进去', 1, 'qu', '方向补语轻读'), ('上去', 1, 'qu', '方向补语轻读'), ('出来', 1, 'lai', '方向补语轻读'), ('过来', 1, 'lai', '方向补语轻读'), ('回来', 1, 'lai', '方向补语轻读'), ('东西', 1, 'xi', '泛指物件时后一字轻声'), ('妈妈', 1, 'ma', '称谓叠词轻声'), ('皮皮', 1, 'pi', '昵称后一字轻声'), ('那堆', 0, 'nà', '指示限定'), ('那个', 1, 'ge', '量词轻声'), ('什么', 1, 'me', '轻声'), ('一个', 0, 'yí', '个规范本调是四声，变调'), ('一个', 1, 'ge', '量词轻声'), ('一会儿', 0, 'yí', '后接去声'), ('一会儿', 1, 'huìr', '会儿作儿化'), ('一会儿', 2, 'r', '儿化关联位'), ('等一等', 1, 'yi', 'V一V 中间轻读'), ('一层层', 0, 'yì', '后接二声'), ('第二', 1, 'èr', '序数'), ('小乌鸦', 2, 'yā', '角色名保留鸦原调')]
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
  ix=h['index']
  if str(ix) not in r['decisions']:
   r['pinyin'][ix]=h['target']
   r['decisions'][str(ix)]=dict(word=h['word'],target=h['target'],basis=h['meaning'],check='合成后复听')
  elif r['pinyin'][ix]!=h['target']:
   r.setdefault('exceptions',{})[str(ix)]='本句语境覆核；实际音频待校'
validate(ep,rows)
write(D/'script.snapshot.json',ep)
write(D/'reading.json',rows)
write(D/'voice_cast.json',[dict(id=k,name=v['name'],voice=v['voice'],identity=v['identity']) for k,v in META.items()])
write(D/'phrasing.json',PHRASING)
(D/'phrasing.txt').write_text('\n'.join(PHRASING)+'\n')
print(ep['id'],len(rows),'source units;',sum(len(i.split('|')) for i in PHRASING),'review phrases; no synthesized audio')
