from pathlib import Path
import sys
D=Path(__file__).resolve().parent
R=D.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,draft,han
SRC=Path('docs/story-development/forest-residents/结构化JSON/series_v001.json')
ep=next(x for x in read(R/SRC)['episodes'] if x['id']=='FR008')
cast={'旁白':'narrator','皮皮':'pipi','团团':'tuantuan','栗栗':'lili','斑鸠妈妈':'dove_mother'}
library=read(R/'03_素材与参数/角色库/manifest.json')
by_role={x['id']:x for x in library['characters']}
META={k:by_role[k] for k in cast.values()}
PHRASING="""鸟巢掉下来了？|哪一棵树？
团团正从/树枝上|往下张望。|他早上听见|栗栗说，|林子边的/新鸟巢|出了点问题。
就是斑鸠妈妈/那一家。|好像整个/掉下来了。
皮皮放下篮子，|和团团一起|去找栗栗。|栗栗正在/小路旁|整理捡来的/枯枝。
我没有说/整个掉下来。|我说的是，|巢底像是漏了。
漏了，|不就会掉吗？
可我没看见掉。
皮皮看看他们，|抱起地上|一块干净的/小布。
先去看看。|真需要帮忙，|再拿东西。
三个人来到/树下。|树枝上好端端地|放着一个鸟巢，|细枝交错，|缝隙间透着/亮光。|斑鸠妈妈正/坐在里面。
你们找我吗？
听说你家的巢……|我们想来看看。
他把那块/小布|往身后收了收。|斑鸠妈妈低头/看见，|轻轻地/咕了一声。
你们是想/接什么吗？
我早上从/下面走，|透过巢底|看见了一点/白色。|我以为，|那里缺了一块。
那是从枝条缝里|看见的蛋壳。|我们的巢本来|就是这个样子。|我每天都检查，|现在稳着呢。
她稍稍侧过/身体，|巢里动了动，|露出两只/小脑袋。|三个伙伴|站在树下，|没有再/往前靠。
原来已经有/小宝宝了。
刚出来不久。|你们等我一下，|它们又想/吃东西了。
她忙起来，|皮皮和伙伴们|轻手轻脚地|退到小路。
我把‘好像漏了’，|说成‘整个掉了’。
我只看见缝，|没有看见巢坏。
那我们回去，|把这件事/说清楚吧。
回到路口，|灰灰正提着/工具篮，|问他们|要不要/帮忙修巢。
先不用！|巢没有掉，|小宝宝也很好。
灰灰放下篮子，|坐到树荫里。|皮皮把小布/铺开，|垫在了/自己的|点心旁边。
这个/今天不用|去接/鸟巢了。|接点饼屑/倒挺合适。""".splitlines()
rows=draft(ep)
LOCAL=[
 ('鸟巢',1,'cháo','鸟栖息的巢'),('巢底',1,'dǐ','底部'),('漏了',0,'lòu','指以为巢底有破漏'),
 ('枝条缝',2,'fèng','枝条间的缝隙'),('缝隙',0,'fèng','空隙，非缝补'),('看见缝',2,'fèng','看见空隙'),
 ('蛋壳',1,'ké','鸟蛋蛋壳，日常读音'),('垫在',0,'diàn','拿小布在点心一旁承垫'),
 ('倒挺',0,'dào','副词，表示反而'),('点心',1,'xin','口语轻声'),
 ('看见',1,'jiàn','视觉结果补语的实读'),('看看',1,'kan','重叠动词第二字轻声'),
 ('里面',1,'mian','方位四声后用轻声'),('下面',1,'mian','方位词尾轻声'),
 ('前靠',1,'kào','向鸟巢方向接近'),('伙伴',1,'bàn','伙伴'),
 ('收了收',1,'le','完成体标记'),('动了动',1,'le','完成体标记'),
 ('树荫',1,'yīn','树下的阴凉处'),('咕了一声',0,'gū','斑鸠发声的拟声词'),
 ('轻轻地',2,'de','作状语的结构助词'),('端端地',2,'de','作状语的结构助词'),('轻手轻脚地',4,'de','作状语的结构助词'),
 ('小脑袋',2,'dai','口语读轻声'),('样子',1,'zi','口语词尾轻声'),
 ('一只',1,'zhī','动物量词'),('两只',1,'zhī','动物量词'),
 ('点饼屑',2,'xiè','细碎饼末'),('合适',1,'shì','合适，在此不使用轻声'),('要不要',1,'bu','正反问轻声'),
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
