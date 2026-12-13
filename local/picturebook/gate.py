"""Read-only review gate. Preview can have pending human evidence. Release cannot."""
from pathlib import Path
import sys
from reading import read, validate, digest, han

ROOT=Path(__file__).resolve().parents[2]
def check(ok, message):
    if not ok:raise ValueError(message)

def verify(p,release=False):
    p=Path(p)
    src=read(p/'script.snapshot.json')
    rows=read(p/'reading.json')
    tl=read(p/'audio/timeline.json')
    ruby=read(p/'subtitles.ruby.json')
    live=read(ROOT/tl['source_path'])
    original=next(e for e in live['episodes'] if e['id']==src['id'])
    check(src['utterances']==original['utterances'],'定稿已变化')
    validate(original,rows)
    check(digest(p/'reading.json')==tl['reading_sha256']==ruby['reading_sha256'],'读音表版本不一致')
    check(digest(p/'audio/dialogue.flac')==tl['mix_sha256'],'混音已变化')
    fps=ruby['fps']; last=0; total=0
    cues=iter(ruby['cues'])
    for r,u in zip(rows,tl['units'],strict=True):
        check((u['unit_id'],u['source_text'],u['speaker'],u['text'])==(r['id'],r['source'],r['speaker'],r['tts']),'台词或送读文本不一致')
        check(digest(ROOT/u['source_mp3'])==u['hash'],'原音已变化')
        boundary=''.join(b['text'] for b in u['boundaries'])
        check(list(filter(han,boundary))==list(filter(han,r['tts'])),'合成词边界与输入不一致')
        n=0
        while n<len(r['display']):
            c=next(cues,None)
            check(c and c['unit_id']==r['id'] and c['speaker_id']==u['speaker_id'],'漏句或说话人错误')
            check(last<=c['start']<c['end']<=fps*tl['duration_s'],'字幕时间异常')
            check(c['start']>=fps*(u['start_s']-.15) and c['end']<=fps*(u['end_s']+.15),'跨越台词边界')
            last=c['end']
            x,y,x1,y1=c['box']
            check(0<=x<x1<=1080 and 0<=y<y1<=1920,'超出画布')
            if c['speaker_id']=='narrator':
                check(not c['dots'] and c['kind']=='narration' and x1-x==y1-y,'旁白须为无尾方形')
            else:
                dots=c['dots']
                check(c['kind'] in ('speech','reaction','thought') and c['head'] and len(dots)==3,'缺少人物定位或气泡')
                check(0<dots[0][2]<dots[1][2]<dots[2][2] and all(d[1]+d[2]<c['head'][1] for d in dots),'气泡越界或顺序错误')
            tokens=sum(c['lines'],[])
            check(c['text']==''.join(t['hanzi'] for t in tokens) and tokens,'空卡或错字')
            for t in tokens:
                check((t['index'],t['hanzi'],t['pinyin'])==(n,r['display'][n],r['pinyin'][n]),'读音与字幕不一致')
                n+=1;total+=int(han(t['hanzi']))
    check(next(cues,None) is None,'额外字幕')
    if release:
        evidence=p/'checks/listening.json'
        check(evidence.exists(),'缺少逐句核听与字典证据，仅可审片')
        ev=read(evidence)
        check(ev['reading_sha256']==tl['reading_sha256'] and ev['mix_sha256']==tl['mix_sha256'] and ev['ruby_sha256']==digest(p/'subtitles.ruby.json'),'审校记录已过期')
        check(ev.get('reviewer') and ev.get('dictionary_edition') and ev.get('full_watch') is True,'缺审校人、字典版次或全片听看')
        for row in rows:
            unit=ev['units'][row['id']]
            check(unit.get('heard') is True and unit.get('screen') is True,'缺逐句核听或画面复核')
            for i in set(row['inspect'])|{h['index'] for h in row['hints']}:
                note=unit['words'][str(i)]
                check(note['reading']==row['pinyin'][i] and note.get('sense') and note.get('reference') and note.get('heard') is True,'缺字典义项或音频证据')
    return f"{src['id']} · {len(rows)} 句 · {total} 字 · {len(ruby['cues'])} 卡 · "+('审校记录齐备' if release else '审片数据一致，未认证实际读音')

if __name__=='__main__':
    try: print(verify(sys.argv[1], '--release' in sys.argv[2:]))
    except (OSError,ValueError,IndexError,KeyError,StopIteration,TypeError) as exc:sys.exit('未通过　'+str(exc))
