"""Make a cue-independent reading draft. Corrections address occurrences, never global characters."""
import json, re, sys, hashlib
from pathlib import Path
from pypinyin import pinyin, lazy_pinyin, Style
from pypinyin.contrib.tone_convert import to_tone3

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def write(path, obj):
    Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def han(ch):
    return '\u4e00'<=ch<='\u9fff'

def display(text):
    return text.translate(str.maketrans('','','“”「」'))

def draft(episode):
    rows=[]
    rules=read(Path(__file__).with_name('readings.json'))
    for u in episode['utterances']:
        s=display(u['text'])
        py=lazy_pinyin(s,style=Style.TONE,errors=list)
        alts=[pinyin(ch,style=Style.TONE,heteronym=True)[0] if han(ch) else [] for ch in s]
        hints=[]
        for ch,meaning,target,pattern,sub in rules:
            for match in re.finditer(pattern,s):
                pos=match.start()+match.group().index(ch)
                hints.append(dict(index=pos,word=match.group(),meaning=meaning,target=target,tts_hint=sub))
        for i,ch in enumerate(s):
            if not han(ch):py[i]=''
            if ch in '一不' and i+1<len(s) and han(s[i+1]):
                fourth=to_tone3(py[i+1]).endswith('4')
                if ch=='不':py[i]='bú' if fourth else 'bù'
                elif not i or s[i-1]!='第':py[i]='yí' if fourth else 'yì'
        rows.append(dict(id=u['id'],speaker=u['speaker'],source=u['text'],display=s,tts=s,
                         pinyin=py,hints=hints,inspect=[i for i,ch in enumerate(s) if len(alts[i])>1 or ch in '一不儿得地着'],
                         context_reviewed=False,overrides=[]))
    return rows

def validate(episode,rows):
    if len(rows)!=len(episode['utterances']):raise ValueError('缺句')
    for src,row,auto in zip(episode['utterances'],rows,draft(episode),strict=True):
        for key in ('source','id','speaker','display','inspect','hints'):
            if auto[key]!=row[key]:raise ValueError((key,src['id']))
        s=row['display']
        if not row['context_reviewed']:raise ValueError(('语境待查',src['id']))
        if len(row['pinyin'])!=len(s):raise ValueError('音节数')
        for ch,py in zip(s,row['pinyin']):
            if bool(py)!=han(ch) or (py and not re.fullmatch('[a-züāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜńňǹḿ]+',py)):raise ValueError((ch,py))
        for h in row['hints']:
            i=h['index']
            if row['pinyin'][i]!=h['target'] and not row.get('exceptions',{}).get(str(i)):
                raise ValueError((src['id'],h))
        expected=list(s)
        for item in row['overrides']:
            i=item['index']
            if not item['reason'] or item['sound']!=row['pinyin'][i] or item['original']!=s[i] or len(item['replacement'])!=1:raise ValueError(item)
            expected[i]=item['replacement']
        if ''.join(expected)!=row['tts']:raise ValueError('未登记的 TTS 替换')

if __name__=='__main__':
    # python reading.py <series.json> <episode_id> <new_draft.json>
    ep=next(e for e in read(sys.argv[1])['episodes'] if e['id']==sys.argv[2])
    with open(sys.argv[3],'x',encoding='utf8') as f:
        json.dump(draft(ep),f,ensure_ascii=False,indent=2)
