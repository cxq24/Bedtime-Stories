from pathlib import Path
import sys
D=Path(__file__).resolve().parent
R=D.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,draft,han
SRC=Path('docs/story-development/forest-residents/结构化JSON/series_v001.json')
ep=next(x for x in read(R/SRC)['episodes'] if x['id']=='FR016')
cast={'旁白':'narrator','点点':'diandian','栗栗':'lili','皮皮':'pipi'}
library=read(R/'03_素材与参数/角色库/manifest.json')
by_role={x['id']:x for x in library['characters']}
META={k:by_role[k] for k in cast.values()}
rows=draft(ep)
PHRASING="""我叫了三声。|他一声/都没答应。
点点把/小茶杯/收回篮子，|连杯口的/小布也|重新盖好。|皮皮刚到，|就看见他|在栗栗家/门外转身。
栗栗/在里面吗？
窗开着，|门前还有/他的小鞋。|他肯定在。
点点今天/烤好一些/小饼，|想请栗栗/到树下/喝杯茶。|他站在门外/叫名字，|等不到回应，|就觉得栗栗/不想见他。
我也来找他。|我们/敲敲门？
我刚才/叫得够响了。
皮皮轻轻/敲了两下，|还是没有/声音。|他没有推门，|绕到小路/一侧，|看见一只/水桶放在/矮篱笆旁。
篱笆后面，|栗栗正弯腰|收拾一块/翻倒的/小花盆，|水沿着泥地/慢慢流。
栗栗，|你在这里！
栗栗抬起头，|手里还/托着湿泥。
刚才水桶/碰倒了花盆。|我怕泥/全冲走，|赶紧把它/扶起来。
那我叫你呢？
是你呀？|我听见/有声音，|可这里/哗啦啦的，|没听清。|还以为是/小路另一头。
点点低头/看篮子。|栗栗指指/手上的泥，|想站起来，|花盆里的/小苗又歪了。
先等我/把这个扶好，|行吗？
点点把/篮子放到/干地上，|取出一只/空茶杯，|递到篱笆边。
这只先接/一点水。|别再流进/花盆里。
皮皮扶住桶，|栗栗把小苗/摆正。|等盆放稳，|三个人的/脚边都沾/了一点泥。
我以为/你听见了，|故意不理我。
听见了/我会答应。|今天是/真没听清。
点点把/篮子上的/小布掀开。|里面的/小饼还带着/一点暖气。
那……|现在想/喝茶吗？
想。|让我先洗手。
过了一会儿，|点点坐在/树下，|看栗栗从/屋后走出来，|便叫了一声。
栗栗？
听见啦！
栗栗一路/应着走过来。|点点把/第三只/杯子摆好，|没有再把/小布盖回/篮子上。""".splitlines()
LOCAL=[(w,at,t,'FR016语境校对') for w,at,t in [
('答应',1,'ying'),('篮子',1,'zi'),('杯子',1,'zi'),('里面',1,'mian'),('后面',1,'mian'),('名字',1,'zi'),('敲敲',1,'qiao'),('收拾',1,'shi'),('篱笆',1,'ba'),('暖气',0,'nuǎn'),('翻倒',1,'dǎo'),('碰倒',1,'dǎo'),('全冲走',1,'chōng'),('干地',0,'gān'),('干地',1,'dì'),('空茶杯',0,'kōng'),('应着',0,'yìng'),('应着',1,'zhe'),('一会儿',1,'huì'),('一会儿',2,'r'),('行吗',0,'xíng'),('这只',1,'zhī'),('第三只',2,'zhī'),('啦',0,'la')]]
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
