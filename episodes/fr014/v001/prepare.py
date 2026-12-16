from pathlib import Path
import sys
D=Path(__file__).resolve().parent
R=D.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,draft,han
SRC=Path('docs/story-development/forest-residents/结构化JSON/series_v001.json')
ep=next(x for x in read(R/SRC)['episodes'] if x['id']=='FR014')
cast={'旁白':'narrator','土拨鼠伯伯':'groundhog_uncle','栗栗':'lili','皮皮':'pipi'}
library=read(R/'03_素材与参数/角色库/manifest.json')
by_role={x['id']:x for x in library['characters']}
META={k:by_role[k] for k in cast.values()}
PHRASING="只要我/出去看看影子，|就知道春天/来不来了。\n皮皮放下/小本子，|栗栗也凑了/过来。|树下还留着/一小块|没化完的雪，|谁都想早点/看见嫩草。\n影子长，|是来，|还是不来？\n这可有/讲究。|我爷爷/就很会看。\n那你呢？\n伯伯清清/嗓子，|走到洞口。|太阳从/云后露出来，|地上出现/一道短短的/影子。\n我看，|今天可以把/小垫子|搬出来晒了。\n皮皮和栗栗/帮他把垫子|铺在干地上。|没多久，|云又遮过来。|风一吹，|栗栗把背心/拢紧，|皮皮也摸摸/凉凉的鼻尖。\n春天/是不是|又回去了？\n不会/这么快吧。\n三个人/一起看地面。|影子不见了，|垫子还摊在/那里，|边角被风/卷起。\n那要按现在/这个影子，|还是刚才/那个？\n伯伯没有/立刻回答。|他先把垫子/抱回洞口，|给皮皮和栗栗/各让出/一点地方。\n我爷爷讲过/一个看影子/的故事。|我很爱听，|讲着讲着，|就像自己/真能叫春天/来一样。\n原来是故事。\n嗯。|太阳和云，|可不会来问/我该怎么做。\n栗栗摸摸/洞口的土。|表面干了，|底下还是/凉的。|皮皮在/灌木枝上找，|发现一颗/比上次鼓/一些的小芽。\n这个可以|记在/本子里/吗？\n这个你/真看见了，|可以记。\n他们把/日期写下来，|又画了/那颗小芽。|接下来的几天，|有一天暖，|有一天冷，|小芽却慢慢/露出一点绿色。\n等到伯伯/终于能坐在|外面晒垫子，|皮皮又来问他。\n今天看/影子了吗？\n看了。|影子在/垫子上。\n那春天呢？\n伯伯指指/小路边。|几根嫩草/已经从松软的/土里探了出来。\n这次不用问我，|你们自己/也找得到了。".splitlines()
rows=draft(ep)
LOCAL=[]
for words,pos,tone in [
('伯伯 爷爷 栗栗 皮皮 嗓子 影子 本子 垫子 故事 他们 怎么 自己 这个 那个 这么 看看 摸摸 指指 清清',1,None),
('铺在',0,'pū'),('还是',1,'shi'),('讲究',1,'jiu'),('讲过',1,'guo'),('地方',1,'fang'),('外面',1,'mian'),('知道',1,'dao'),('影子长',2,'cháng'),('干地上',0,'gān'),('表面干',2,'gān'),('露出来 露出一点',0,'lòu'),('卷起',0,'juǎn'),('背心',0,'bèi'),('拢紧',0,'lǒng'),('长，是',0,'cháng'),('不来',0,'bù'),('不会 不用',0,'bú'),('来不来 是不是',1,'bu'),('一点 一小 一颗 一起',0,'yì'),('一道 一个 一天 一样',0,'yí'),('过去 过来 出来 下来 回去',1,None),('看见',1,'jiàn'),('找得到',1,'de'),('嗯。',0,'ǹg')]:
 for word in words.split():
  base={'伯伯':'bo','爷爷':'ye','栗栗':'li','皮皮':'pi','嗓子':'zi','影子':'zi','本子':'zi','垫子':'zi','故事':'shi','他们':'men','怎么':'me','自己':'jǐ','这个':'ge','那个':'ge','这么':'me','看看':'kan','摸摸':'mo','指指':'zhi','清清':'qing','过去':'qu','过来':'lai','出来':'lai','下来':'lai','回去':'qu'}
  LOCAL.append((word,pos,tone or base[word],'本句语境与轻声'))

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

