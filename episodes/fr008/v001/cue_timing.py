# Encoding-independent FR008 cue timing from repository voice boundaries.
from bisect import bisect_right
from pathlib import Path
import json, math, sys
from PIL import Image, ImageDraw, ImageFont
D=Path(__file__).resolve().parent
ROOT=D.parents[2]
sys.path.insert(0,str(ROOT/'local/picturebook'))
from reading import read,write,validate,digest,han
FPS=25
MARKUP=json.loads((D/'phrasing.json').read_text())
PALETTES={
 'narrator': ('#fff9eafa','#cbab78','#47372f','#6e5841'),
 'pipi': ('#effaf4fa','#729285','#263f39','#416f61'),
 'tuantuan': ('#fff1e6fa','#b97161','#512d2b','#914f49'),
 'lili': ('#fff7eafa','#b37d4b','#493127','#85512d'),
 'dove_mother': ('#f3effafa','#8b819e','#3e344d','#5a4b76'),
}
def timed(rows, timeline):
    cues = []
    for row, unit, markup in zip(rows,timeline['units'],MARKUP,strict=True):
        # reading.py removes quotation marks but keeps the original punctuation.
        if (row['id'],row['tts'],row['display']) != (unit['unit_id'],unit['text'],markup.replace('/','').replace('|','')):
            raise ValueError((row['id'],row['display'],markup))
        stamps = []
        found = []
        for b in unit['boundaries']:
            chars = list(filter(han,b['text']))
            start = unit['start_s']-unit['trim_start_s']+b['offset']/1e7
            stamps.extend(start+b['duration']/1e7*i/len(chars) for i in range(len(chars)))
            found.extend(chars)
        if found != list(filter(han,row['tts'])):
            raise ValueError(('word boundaries',row['id']))
        index = seen = 0
        group = []
        for part in markup.split('|'):
            start = max(0,round(FPS*max(unit['start_s']-.045,stamps[seen]-.065)))
            lines = []
            for line in part.split('/'):
                lines.append([dict(index=i,hanzi=ch,pinyin=row['pinyin'][i]) for i,ch in enumerate(line,index)])
                index += len(line); seen += sum(map(han,line))
            group.append(dict(id=f"{row['id']}_{len(group)+1}",unit_id=row['id'],
                              speaker_id=unit['speaker_id'],text=part.replace('/',''),start=start,lines=lines))
        for i,c in enumerate(group):
            c['end']=group[i+1]['start'] if i+1<len(group) else min(math.floor(FPS*timeline['duration_s']),round((unit['end_s']+.07)*FPS))
            cues.append(c)
    for a,b in zip(cues,cues[1:]):
        a['end']=min(a['end'],b['start'])
    for c in cues:
        if c['end']<=c['start']:
            raise ValueError(('zero caption duration',c['id']))
        c.update(start_s=c['start']/FPS,end_s=c['end']/FPS)
    return cues

def srt(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
