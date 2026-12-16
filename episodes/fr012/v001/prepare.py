from pathlib import Path
import sys
D=Path(__file__).resolve().parent
R=D.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,draft,han
SRC=Path('docs/story-development/forest-residents/结构化JSON/series_v001.json')
ep=next(x for x in read(R/SRC)['episodes'] if x['id']=='FR012')
cast={'旁白':'narrator','小蝙蝠':'young_bat','蝙蝠妈妈':'bat_mother','皮皮':'pipi'}
library=read(R/'03_素材与参数/角色库/manifest.json')
by_role={x['id']:x for x in library['characters']}
META={k:by_role[k] for k in cast.values()}
PHRASING="""洞外的天边/刚刚泛白，|小蝙蝠还没/收好翅膀。
回家吧。|你昨天练飞，|飞了很久。
再等一下。|皮皮总说/白天的小路/很好看，|可我每次醒来，|天都快黑了。
他在洞口/绕了半圈，|望见远处的/小木桥。|桥旁有一片花，|夜里都合着。
我就去看看/花开没有。
你困不困？
现在还不——
一句话没说完，|他打了个/长长的哈欠。
小蝙蝠还是/想看。|妈妈陪他飞到|离洞不远的/背阴树旁，|让他先在枝下/歇一歇。
皮皮正好|提着小篮子/经过。|他起得早，|准备去捡|昨晚落下的/松果。
你今天/也这么早？
我是还没睡。
他说完，|又打了个哈欠。|皮皮把篮子/放下来，|抬头和他说话。
桥旁的花/开了吗？
还没。|我刚走过。
那再等/一会儿呢？
风吹过，|小蝙蝠把/身体缩了缩。|他昨夜飞过的/树林、|追着看的月亮，|还有这会儿的/晨风，|一起变成了|沉沉的困意。
我想等。|可是眼皮|总往下掉。
花今天会开，|明天也可能开。|你想先回去，|还是在这里|再歇一会儿？
小蝙蝠看向/小桥，|又看看/身旁的妈妈。
回去吧。|但我还是想|和皮皮一起/看花。
你醒来的/时候，|我还没睡呢。|傍晚我们/也能见。
真的？|不用谁|一直等到/很困？
不用。|我晚饭后|在这棵树下/等你。
小蝙蝠和妈妈|回到洞里。|他找好/挂着的位置，|刚收拢翅膀，|就睡着了。
傍晚，|皮皮带着|小凳子/坐在树下。|天色一点点暗，|小蝙蝠从洞口|飞出来，|轻轻绕了两圈。
这次睡够了吗？
睡够了。|你困不困？
皮皮摇摇头，|指给他看：|小路边，|一朵白花正在|舒展开来。
这朵，|是等我醒了/才开的呀。""".splitlines()
rows=draft(ep)
LOCAL=[('睡着', 1, 'zháo', 'FR012词义与口语语境'), ('合着', 1, 'zhe', 'FR012词义与口语语境'), ('挂着', 1, 'zhe', 'FR012词义与口语语境'), ('提着', 1, 'zhe', 'FR012词义与口语语境'), ('带着', 1, 'zhe', 'FR012词义与口语语境'), ('落下', 0, 'luò', 'FR012词义与口语语境'), ('起得早', 1, 'de', 'FR012词义与口语语境'), ('长长', 0, 'cháng', 'FR012词义与口语语境'), ('长长', 1, 'cháng', 'FR012词义与口语语境'), ('哈欠', 1, 'qian', 'FR012词义与口语语境'), ('背阴', 0, 'bèi', 'FR012词义与口语语境'), ('看看', 1, 'kan', 'FR012词义与口语语境'), ('小篮子', 2, 'zi', 'FR012词义与口语语境'), ('篮子', 1, 'zi', 'FR012词义与口语语境'), ('凳子', 1, 'zi', 'FR012词义与口语语境'), ('妈妈', 1, 'ma', 'FR012词义与口语语境'), ('位置', 1, 'zhi', 'FR012词义与口语语境'), ('时候', 1, 'hou', 'FR012词义与口语语境'), ('眼皮', 1, 'pí', 'FR012词义与口语语境'), ('谁', 0, 'shéi', 'FR012词义与口语语境'), ('一会儿', 1, 'huìr', 'FR012词义与口语语境'), ('一会儿', 2, 'r', 'FR012词义与口语语境'), ('这会儿', 1, 'huìr', 'FR012词义与口语语境'), ('这会儿', 2, 'r', 'FR012词义与口语语境'), ('缩了缩', 0, 'suō', 'FR012词义与口语语境'), ('缩了缩', 2, 'suō', 'FR012词义与口语语境'), ('翅膀', 1, 'bǎng', 'FR012词义与口语语境'), ('收拢', 1, 'lǒng', 'FR012词义与口语语境'), ('舒展', 0, 'shū', 'FR012词义与口语语境'), ('两圈', 1, 'quān', 'FR012词义与口语语境'), ('真的', 1, 'de', 'FR012词义与口语语境'), ('这么', 1, 'me', 'FR012词义与口语语境'), ('我们', 1, 'men', 'FR012词义与口语语境'), ('困不困', 1, 'bu', 'FR012词义与口语语境'), ('了呀', 0, 'le', 'FR012词义与口语语境')]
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
