from pathlib import Path
import sys
D=Path(__file__).resolve().parent
R=D.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,draft,han
SRC=Path('docs/story-development/forest-residents/结构化JSON/series_v001.json')
ep=next(x for x in read(R/SRC)['episodes'] if x['id']=='FR013')
cast={'旁白':'narrator','小工蜂':'young_worker_bee','蜂姐姐':'bee_sister'}
library=read(R/'03_素材与参数/角色库/manifest.json')
by_role={x['id']:x for x in library['characters']}
META={k:by_role[k] for k in cast.values()}
PHRASING='新家什么时候/才算搬好？\n她在洞口/停下来，|脚边又多了/一小片碎木屑。\n前些天，|一部分蜜蜂从/拥挤的老树洞|迁出来，|在这里/安了家。|先清理里面，|再修补缝隙，|接着筑起/新巢。|小工蜂记得，|每做完一件，|前面就会出现/另一件。\n你刚才/做了什么？\n搬碎屑。|昨天也是/搬碎屑。|我以为今天/就能看看新巢了。\n她说着，|把同一片/碎木屑|翻来翻去。|木屑没有/被搬走，|她的触角/倒垂下来了。\n你的翅膀/也放低了。|累了吗？\n有一点。|我还以为，|只有我嫌/事情多。\n蜂姐姐在/她旁边落下。|洞里传来/轻轻的振翅声，|另一只工蜂/正把新采的/东西带回来。\n搬家时/事情是多。|你先告诉/接班的同伴，|哪里清完了，|再去歇一会儿。\n不搬了/也行？\n先有人接上。|回来也不用/一口气|清完整个洞。\n小工蜂把/清过的洞壁|指给同伴看，|说明那片/卡住的薄木片|还没取下来。|她靠在/干净的一角，|慢慢放松。\n歇过一阵，|她起身/去看新巢。|薄薄的巢壁/已经连起|一小排格子。|刚才觉得/怎么也做不完的|地方，|原来真的在/一点点变化。\n我能做一件/有头有尾的吗？|比如，|把这块地方/清完。\n可以。|只到那条纹路，|后面留给下一位。\n小工蜂选了/一片不大的|洞壁，|把松动的碎屑/一点点搬开。|快到纹路时，|她发现/一条细缝，|外面的亮光/正好透进来。\n这里还/漏着。\n我去请/修补的同伴|来看。|你把位置/留出来就行。\n小工蜂没有/继续往里面挤。|她退开，|让带着材料的/同伴过来，|自己把最后/一片碎屑|送到洞外。\n天暗下来，|新家还没有/全部收拾好。|不过，|小工蜂负责的/那小块地方|已经干干净净。\n明天从这里/接着看，|就知道我们/又做了多少。\n她说完，|停在同伴身旁/休息。|这次，|她没有/一边歇着，|一边偷偷/惦记那片木屑。'.splitlines()
rows=draft(ep)
LOCAL=[('什么时候', 1, 'me', '什么轻声'), ('时候', 1, 'hou', '时候轻声'), ('树洞', 0, 'shù', '树洞'), ('木屑', 1, 'xiè', '碎末细片'), ('迁出来', 2, 'lai', '方向补语轻声'), ('里面', 1, 'mian', '方位词轻声'), ('前面', 1, 'mian', '方位词轻声'), ('后面', 1, 'mian', '方位词轻声'), ('外面', 1, 'mian', '方位词轻声'), ('缝隙', 0, 'fèng', '名词，裂开的间隙'), ('细缝', 1, 'fèng', '裂隙名词'), ('接着', 1, 'zhe', '连续助词'), ('记得', 1, 'de', '结果语素轻声'), ('觉得', 1, 'de', '轻声'), ('说着', 1, 'zhe', '持续助词'), ('以为', 1, 'wéi', '认为'), ('看看', 1, 'kan', '动词叠词后字轻声'), ('下来', 1, 'lai', '方向补语轻声'), ('回来', 1, 'lai', '方向补语轻声'), ('出来', 1, 'lai', '方向补语轻声'), ('过来', 1, 'lai', '方向补语轻声'), ('触角倒垂', 2, 'dào', '触角倒垂，下垂不是跌倒'), ('翅膀', 1, 'bǎng', '身体部位），后字保本调'), ('事情', 1, 'qing', '常规口语轻读'), ('姐姐', 1, 'jie', '叠词轻声'), ('东西', 1, 'xi', '泛指物件；后一字轻声'), ('告诉', 1, 'su', '口语轻声'), ('一会儿', 0, 'yí', '后接去声'), ('一会儿', 1, 'huìr', '儿化'), ('一会儿', 2, 'r', '儿化占位'), ('也行', 1, 'xíng', '允许，可以'), ('就行', 1, 'xíng', '允许，可以'), ('一口气', 0, 'yì', '一的变调'), ('指给', 1, 'gěi', '介词，指示给对方'), ('卡住', 0, 'qiǎ', '被夹住，不能动'), ('薄木片', 0, 'báo', '形状厚薄，日常薄层板材'), ('薄薄', 0, 'báo', '不厚，口语重叠'), ('薄薄', 1, 'báo', '不厚，口语重叠'), ('干净', 0, 'gān', '清洁'), ('干净', 1, 'jing', '轻声'), ('干干净净', 0, 'gān', '清洁重叠保本调'), ('干干净净', 1, 'gān', '清洁重叠保本调'), ('干干净净', 2, 'jìng', '清洁重叠保本调'), ('干干净净', 3, 'jìng', '清洁重叠保本调'), ('格子', 1, 'zi', '词尾轻声'), ('地方', 1, 'fang', '地点名词轻声'), ('原来', 1, 'lái', '副词原来不弱化'), ('漏着', 1, 'zhe', '持续'), ('带着', 1, 'zhe', '持续助词'), ('歇着', 1, 'zhe', '持续'), ('收拾', 1, 'shi', '口语轻读'), ('知道', 1, 'dao', '口语轻读'), ('多少。', 1, 'shao', '多少表数量，后字轻声'), ('休息', 1, 'xi', '口语轻读'), ('惦记', 1, 'ji', '口语轻读')]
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
   r.setdefault('exceptions',{})[str(ix)]='本句语境覆核；实际配音待核'
validate(ep,rows)
write(D/'script.snapshot.json',ep)
write(D/'reading.json',rows)
write(D/'voice_cast.json',[dict(id=k,name=v['name'],voice=v['voice'],identity=v['identity']) for k,v in META.items()])
write(D/'phrasing.json',PHRASING)
(D/'phrasing.txt').write_text('\n'.join(PHRASING)+'\n')
print(ep['id'],len(rows),'source units;',sum(len(i.split('|')) for i in PHRASING),'review phrases; no synthesized audio')
