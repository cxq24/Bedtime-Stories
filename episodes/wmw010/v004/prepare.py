"""WMW010 v004 occurrence decisions. Run once; preserve hand-reviewed files."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
R=P.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,validate,draft

rows=draft(read(P/'script.snapshot.json'))
corrections={
 '团团':'tuán tuan','皮皮':'pí pi','爪子':'zhuǎ zi','进去':'jìn qu',
 '清清楚楚':'qīng qīng chǔ chǔ','看看':'kàn kan','上面':'shàng mian',
 '时候':'shí hou','下来':'xià lai','起来':'qǐ lai','里面':'lǐ mian',
 '知道':'zhī dao','告诉':'gào su','回来':'huí lai','看了看':'kàn le kan',
 '挪了挪':'nuó le nuo','低下头':'dī xià tóu','干叶':'gān yè',
 '还得':'hái děi','急得':'jí de','补给你':'bǔ gěi nǐ','一会儿':'yí huìr r',
 '数了数':'shǔ le shǔ','一下头':'yí xià tóu',
}
for row in rows:
 s=row['display']
 for h in row['hints']:row['pinyin'][h['index']]=h['target']
 for word,py in corrections.items():
  start=s.find(word)
  while start>=0:
   row['pinyin'][start:start+len(word)]=py.split()
   start=s.find(word,start+1)
 for word,ch,replacement,reason in [
  ('干叶','干','甘','干叶为干燥叶片，gān；合成输入用甘锁音，显示保留干'),
  ('急得','得','的','程度补语标记de；合成输入用的引导，显示保留得'),
  ('数了数','数','鼠','逐一清点shǔ；逐处锁音，显示保留数'),
 ]:
  if word not in s:continue
  a=s.index(word);b=a+len(word)
  for i in range(a,b):
   if s[i]!=ch:continue
   row['overrides'].append(dict(index=i,original=ch,replacement=replacement,sound=row['pinyin'][i],reason=reason))
 # Reflected decision, not a dictionary/audio certification.
 row['context_reviewed']=True
 row['review_note']='逐句语义审读；新华字典版次/义项实查与实际听审待完成，不作正式认证'
 t=list(s)
 for o in row['overrides']:t[o['index']]=o['replacement']
 row['tts']=''.join(t)
validate(read(P/'script.snapshot.json'),rows)
write(P/'reading.json',rows)
md=['# WMW010 v004｜逐句口播与读音决策','','定稿原文不变。汉字来自display，声音来自tts。新华字典实查与实际核听尚待完成。','']
for r in rows:
 md += [f"## {r['id']} · {r['speaker']}",'',r['source'],'','目标：'+' '.join(x or c for c,x in zip(r['display'],r['pinyin'])),'','合成输入：'+r['tts'],'']
 if r['overrides']:md+=['替字说明：'+'；'.join(str(o['index'])+' '+o['reason'] for o in r['overrides']),'']
(P/'口播稿.md').write_text('\n'.join(line.rstrip() for line in '\n'.join(md).splitlines()).rstrip()+'\n')
