from pathlib import Path
import sys
D=Path.cwd()
R=D.parents[2];sys.path.insert(0,str(R/'local/picturebook'))
from reading import draft,validate,read,write
ep=read(D/'script.snapshot.json'); assert ep['id']=='FR009'
lines=(D/'phrasing.txt').read_text().splitlines()
rows=draft(ep)
rules=[
 ('皮皮',1,'pi','原设称呼轻读'),('圆圆',1,'yuan','昵称叠字轻读'),
 ('下面',1,'mian','方位轻读'),('背风',0,'bèi','背向风口'),
 ('长出来',0,'zhǎng','嫩芽生长'),('长出来',2,'lai','趋向结构口语轻读'),
 ('看得',1,'de','程度补语'),('抓得',1,'de','程度补语'),('站得',1,'de','程度补语'),
 ('挤，',0,'jǐ','向细枝挤靠'),('落在',0,'luò','停落），非遗漏'),('枝杈',1,'chà','枝条分杈'),
 ('小小地',2,'de','状语助词'),('树干',1,'gàn','主干'),('空枝',0,'kōng','留空无鸟'),
 ('地方',1,'fang','地点名词轻声'),('告诉',1,'su','口语轻声'),('位置',1,'zhi','口语轻声'),
 ('待了',0,'dāi','停留而不是等待'),('会儿',0,'huìr','儿化词'),('会儿',1,'r','儿化伴随标记'),
 ('落脚',0,'luò','安放脚爪'),('挨着',0,'āi','贴近并站着'),('看了看',2,'kan','动作重复轻读'),
]
for row,line in zip(rows,lines,strict=True):
 s=row['display']; assert line.replace('|','').replace('/','')==s,(row['id'],s,line)
 row.update(context_reviewed=True,review_note='核对语境候选；需实际配音后听审，正式字典逐项与完整听审待续。',decisions={})
 for h in row['hints']:
  i=h['index'];row['pinyin'][i]=h['target'];row['decisions'][str(i)]={'word':h['word'],'target':h['target'],'basis':h['meaning']}
 for word,j,p,why in rules:
  offset=0
  while (offset:=s.find(word,offset))!=-1:
   i=offset+j;row['pinyin'][i]=p;row['decisions'][str(i)]={'word':word,'target':p,'basis':why}
   offset+=len(word)
validate(ep,rows);write(D/'reading.json',rows);write(D/'phrasing.json',lines)
old=(D.parent/'fr006-static/record_episode.py').read_text().replace('FR006','FR009')
s=old.index('def wood_double():'); e=old.index('async def main():',s); old=old[:s]+old[e:]
old=old.replace("roles={'小工蜂':'young_worker_bee','蜂姐姐':'bee_sister','旁白':'narrator'}","roles={'松鸦':'jay','圆圆':'yuanyuan','皮皮':'pipi','旁白':'narrator'}")
old=old.replace("ix=[0,2,4] if args.preflight else range(len(rows))","ix=list(dict.fromkeys(next(i for i,v in enumerate(rows) if v['speaker']==speaker) for speaker in roles)) if args.preflight else range(len(rows))")
a=old.index('   if i in (4,16,20):');b=old.index('   pause_samples=',a);old=old[:a]+old[b:]
old=old.replace(" ff(['-f','f32le','-ar',SR,'-ac',1,'-i','-',A/'wood-pair-01.wav'],wood_double().tobytes())\n",'')
compile(old,'record_episode.py','exec');(D/'record_episode.py').write_text(old)
print('FR009 exact 28 units;',sum(len(a.split('|')) for a in lines),'semantic cards')
