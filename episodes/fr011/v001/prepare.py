from pathlib import Path
import sys
D=Path(__file__).resolve().parent
R=D.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,draft,han
SRC=Path('docs/story-development/forest-residents/结构化JSON/series_v001.json')
ep=next(x for x in read(R/SRC)['episodes'] if x['id']=='FR011')
cast={'旁白':'narrator','小兔弟弟':'rabbit_boy','兔妈妈':'rabbit_mother','皮皮':'pipi'}
library=read(R/'03_素材与参数/角色库/manifest.json')
by_role={x['id']:x for x in library['characters']}
META={k:by_role[k] for k in cast.values()}
rows=draft(ep)
PHRASING="""妈妈，|那个大大的/东西在动。
小兔弟弟/缩在窝里，|眼睛刚/睁开一点。|以前，|他只知道/这里暖暖的，|有干草的气味，|还有一个/熟悉的声音。
今天，|他看见了/一团棕灰色。|那团棕灰色/越来越近，|上面还有/两个长长/的影子。
你看见的/是我呀。
可妈妈/是软软的。
你靠过来/摸一摸。
小兔弟弟/往前拱了/一点，|鼻尖碰到/熟悉的绒毛。|他闻了闻，|又把脸/贴过去。
真的是你。
他重新/抬起头。|这次，|大大的/棕灰色|没有那么/吓人了。|长长的影子，|是妈妈的/两只耳朵。
窝边传来|轻轻的/沙响。|皮皮送来/一小把干草，|停在门外，|没有往里挤。
他睡了吗？
刚醒。|正在认识我呢。
小兔弟弟/转过脑袋，|门口有个/亮亮的地方。|那里也有/两只长耳朵，|可比妈妈/远一些。
那边还有/一个妈妈？
我是皮皮。
小兔弟弟/听见新声音，|两只前爪/在干草上|动了动。|他想再看仔细些，|脑袋却/歪到了/妈妈身旁。
为什么/你有耳朵，|他也有？
因为我们/都是兔子。|你也有。
小兔弟弟/试着扭头，|可怎么转，|也看不见/自己的耳朵。
我的/藏在哪里？
妈妈轻轻|碰了碰/他的耳边。|他感觉到了，|耳朵跟着/动了一下。
在这儿！
皮皮把干草/放好，|和妈妈告别。|小兔弟弟发现，|门口那个/有长耳朵/的朋友，|慢慢变小，|最后看不见了。
他不见了。
他走回家了。|以后还会/来看你。
小兔弟弟/又问了|好几个/问题。|门为什么亮？|草为什么/有两种/颜色？|旁边那团小小的、|还闭着眼睛的，|是谁？
等妈妈回答/最后一个/问题时，|他已经/把头|靠在她/身边，|眼皮慢慢/合上了。
那是你妹妹。|等她也睁开眼，|你可以告诉她，|妈妈是/什么样子。""".splitlines()
LOCAL=[(w,at,t,'FR011语境校对') for w,at,t in [
('妈妈',1,'ma'),('弟弟',1,'di'),('妹妹',1,'mei'),('东西',1,'xi'),('眼睛',1,'jing'),('耳朵',1,'duo'),('脑袋',1,'dai'),('兔子',1,'zi'),('认识',1,'shi'),('地方',1,'fang'),('影子',1,'zi'),('朋友',1,'you'),('样子',1,'zi'),('什么',1,'me'),('怎么',1,'me'),('干草',0,'gān'),('长长',0,'cháng'),('长耳',0,'cháng'),('两只',1,'zhī'),('藏在',0,'cáng'),('这儿',0,'zhè'),('这儿',1,'r'),('着',0,'zhe')]]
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
