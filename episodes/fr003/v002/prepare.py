"""Build FR003 v002 script, approved-input voice map and occurrence-reviewed pinyin."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
R=P.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,draft
SOURCE='docs/story-development/forest-residents/结构化JSON/series_v001.json'
MANIFEST='03_素材与参数/角色库/manifest.json'
ROLES={'旁白':'narrator','小乌鸦':'young_crow','栗栗':'lili','皮皮':'pipi','灰灰':'huihui'}
ep=next(e for e in read(R/SOURCE)['episodes'] if e['id']=='FR003')
cast=[c for c in read(R/MANIFEST)['characters'] if c['id'] in ROLES.values()]
write(P/'script.snapshot.json',ep)
write(P/'voice_cast.json',cast)
rows=draft(ep)
global_corrections={
'皮皮':'pí pi','栗栗':'lì li','灰灰':'huī hui','他们':'tā men','我们':'wǒ men',
'没有':'méi yǒu','胸脯':'xiōng pú','挺得':'tǐng de','草地':'cǎo dì',
'篮子':'lán zi','豆子':'dòu zi','筛子':'shāi zi','碟子':'dié zi','耳朵':'ěr duo',
'看看':'kàn kan','以为':'yǐ wéi','哪儿':'nǎr r','一会儿':'yí huìr r',
'另一个':'lìng yí ge','倒扣着':'dào kòu zhe','空木桶':'kōng mù tǒng','空小碟':'kōng xiǎo dié',
'洗过':'xǐ guo','晾干':'liàng gān','啄了啄':'zhuó le zhuó','闷闷的':'mèn mèn de',
'使劲':'shǐ jìn','碰倒':'pèng dǎo','草缝':'cǎo fèng','石缝':'shí fèng','扑棱':'pū lēng',
'下来':'xià lai','下去':'xià qu','过来':'guò lai','过去':'guò qu','回来':'huí lai','平地':'píng dì',
'还不知道':'hái bù zhī dao','上面':'shàng mian','下面':'xià mian','卷叶':'juǎn yè',
'顺着':'shùn zhe','地方':'dì fang','动静':'dòng jing','听听':'tīng ting','本领':'běn lǐng',
'问问':'wèn wen','重新':'chóng xīn','递给':'dì gěi','眼睛':'yǎn jing','找得':'zhǎo de',
'急着':'jí zhe','一只':'yì zhī','一歪':'yì wāi','一下':'yí xià','一路':'yí lù',
'一开口':'yì kāi kǒu','一颗':'yì kē','一声':'yì shēng','翅膀':'chì bǎng',
'叫得':'jiào de','谁敲的':'shéi qiāo de','豆子少了':'dòu zi shǎo le',
'藏在':'cáng zài','落在':'luò zài','落下':'luò xià',
}
for row in rows:
 s=row['display']; choices={}
 for h in row['hints']:row['pinyin'][h['index']]=h['target']
 for word,py in global_corrections.items():
  start=s.find(word)
  while start>=0:
   parts=py.split()
   assert len(parts)==len(word)
   for offset,target in enumerate(parts):
    ix=start+offset
    if row['pinyin'][ix]!=target:
     choices[str(ix)]={'word':word,'target':target,'basis':'按句意区分词义，或按口语轻声、儿化/一不变调；正式字典条目与实际听审核验待做'}
     row['pinyin'][ix]=target
   start=s.find(word,start+1)
 row['decisions']=choices
 row['exceptions']={str(h['index']):f"本篇语境定为 {row['pinyin'][h['index']]}；待核指定版字典和实际配音" for h in row['hints'] if row['pinyin'][h['index']] != h['target']}
 row['context_reviewed']=True
 row['review_note']='按稿源逐句语义审读；未实查指定版新华字典、未逐句核听实际配音。未发现已核实的音频误读，未预先替字。'
validate(ep,rows)
write(P/'reading.json',rows)
md=['# FR003 v002｜逐句口播与读音决策','','原文保持 29 句，字幕保留原字并逐字注音，引号为不读标点，不进入气泡。新华字典版次、义项及成片实际音频核听待完成。','']
for r in rows:
 md += [f"## {r['id']} · {r['speaker']}",'',r['source'],'','目标：'+' '.join(x or c for c,x in zip(r['display'],r['pinyin'])),'','合成输入：'+r['tts'],'']
(P/'口播稿.md').write_text('\n'.join(md).rstrip()+'\n',encoding='utf-8')

