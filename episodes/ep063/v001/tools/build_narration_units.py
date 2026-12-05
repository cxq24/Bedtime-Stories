#!/usr/bin/env python3
"""Split the adopted ep059 v5 paragraphs into pause-aware TTS units."""
from pathlib import Path
import json
import re
ROOT=Path(__file__).resolve().parents[4]
SRC=ROOT/'02_100集剧本/用户长稿v5/结构化JSON/ep063.json'
OUT=ROOT/'episodes/ep063/v001/narration-units.json'
script=json.loads(SRC.read_text())
units=[]
for para in script['narration_paragraphs']:
    raw=para['text']
    pieces=[]; buf=''
    for ch in raw:
        buf+=ch
        if ch in '，。！？；：':
            if len(buf.strip()): pieces.append(buf)
            buf=''
        elif ch=='\n':
            if buf: pieces.append(buf); buf=''
            elif pieces: pieces[-1]+='\n'
    if buf: pieces.append(buf)
    # Attach paragraph breaks to the prior unit to preserve text byte-for-byte.
    for j,piece in enumerate(pieces):
        if not re.search(r'[\u3400-\u9fff]',piece) and units and units[-1]['paragraph_id']==para['id']:
            units[-1]['text']+=piece
            continue
        if piece.startswith('\n') and units and units[-1]['paragraph_id']==para['id']:
            units[-1]['text']+=piece
            continue
        if piece.startswith('\n'): piece=piece.lstrip('\n')
        if not piece: continue
        # Merge short comma phrases until a readable breath group is formed.
        if units and units[-1]['paragraph_id']==para['id'] and len(re.findall(r'[\u3400-\u9fff]',units[-1]['text']))<12 and not re.search(r'[。！？][”’」』\"]?$',units[-1]['text'].rstrip()) and len(re.findall(r'[\u3400-\u9fff]',units[-1]['text']+piece))<=30:
            units[-1]['text']+=piece
        else:
            units.append({'id':f"{para['id']}_u{1+sum(1 for u in units if u['paragraph_id']==para['id']):02d}",'paragraph_id':para['id'],'text':piece})
# Set natural pauses; paragraph ends use longer pause, short commas use less.
for i,u in enumerate(units):
    terminal=u['text'].rstrip().endswith(('。','？','！'))
    last_para=i==len(units)-1 or units[i+1]['paragraph_id']!=u['paragraph_id']
    u['pause_after_s']=8.0 if i==len(units)-1 else (0.95 if terminal or last_para else 0.38)
assert ''.join(u['text'] for u in units)==''.join(p['text'] for p in script['narration_paragraphs']), 'unit text must preserve exact source including line breaks'
assert sum(len(re.findall(r'[\u3400-\u9fff]',u['text'])) for u in units)==script['cn_characters']
OUT.write_text(json.dumps(units,ensure_ascii=False,indent=2)+'\n')
print(f'{len(units)} units; {script["cn_characters"]} Hanzi; exact narration preserved')
