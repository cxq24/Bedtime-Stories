from pathlib import Path
import sys
P=Path(__file__).resolve().parent
R=P.parents[2]
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,draft,validate
data=read(R/'docs/story-development/forest-residents/结构化JSON/series_v001.json')
ep=next(e for e in data['episodes'] if e['id']=='FR002')
assert ep['utterances']==read(P/'../v001/script.snapshot.json')['utterances']
write(P/'script.snapshot.json',ep)
rows=draft(ep)
# FR002-specific editorial choices. An occurrence in another story requires fresh review.
corrections={'爸爸':'bà ba','妈妈':'mā ma','看看':'kàn kan','告诉':'gào su','会儿':'huìr r','翅膀':'chì bǎng','脑袋':'nǎo dai','出来':'chū lai','地方':'dì fang','哪儿':'nǎr r','月亮':'yuè liang','舒服':'shū fu','下来':'xià lai','里面':'lǐ mian','动动':'dòng dong','几个':'jǐ ge','惦记':'diàn ji','起来':'qǐ lai','位置':'wèi zhi','时候':'shí hou','外面':'wài mian','答应':'dā ying','一会儿':'yí huìr r','回来':'huí lai','姿势':'zī shì','不过':'bú guò','着蛋':'zháo dàn','一跳':'yí tiào','一遍':'yí biàn','一根':'yì gēn','一下':'yí xià','一声':'yì shēng','一直':'yì zhí','一回':'yì huí'}
md=['# 今晚谁来守着蛋？ · 试剪口播稿','','上行是目标读音，下行是画面原字。音节随字对齐，儿化的 r 与前字合读。仅配音输入使用下列替字。实际录音与字典义项待复核。','']
for j,row in enumerate(rows,1):
    s=row['display']
    for h in row['hints']:row['pinyin'][h['index']]=h['target']
    for word,seq in corrections.items():
        start=s.find(word)
        while start>=0:
            row['pinyin'][start:start+len(word)]=seq.split()
            start=s.find(word,start+1)
    for word,key,repl in [('没长腿','长','掌'),('稳稳地','地','的'),('小心地','地','的'),('硌着','硌','各'),('硌人','硌','各')]:
        if word not in s:continue
        k=s.index(word)+word.index(key)
        row['overrides'].append(dict(index=k,original=key,replacement=repl,sound=row['pinyin'][k],reason=word+'，仅在合成层锁音'))
        row['tts']=row['tts'][:k]+repl+row['tts'][k+1:]
    row['context_reviewed']=True
    md.extend([f"## {j:02} · {row['speaker']}",'',' '.join(py or c for c,py in zip(s,row['pinyin'])),'',s,''])
    if row['overrides']:md.extend(['仅供合成输入　'+row['tts'],''])
    print(j,s,' '.join(row['pinyin']))
validate(ep,rows)
write(P/'reading.json',rows)
(P/'口播稿.md').write_text('\n'.join(md))
