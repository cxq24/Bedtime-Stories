from pathlib import Path
import json,re,math
from pypinyin import lazy_pinyin,Style
from PIL import ImageFont
P=Path(__file__).resolve().parents[1];T=json.loads((P/'audio/timeline.json').read_text());S=json.loads((P/'production_script.json').read_text());F=next((q for q in [P.parents[2]/'episodes/fable001/v001/fonts',Path('/workspace/Bedtime-Stories/episodes/fable001/v001/fonts')] if q.exists()),Path('/workspace/Bedtime-Stories/episodes/fable001/v001/fonts'));FC=ImageFont.truetype(str(F/'NotoSansCJKsc-Regular.otf'),76);FP=ImageFont.truetype(str(F/'NotoSans-Regular.ttf'),48)
def h(s):return ''.join(re.findall('[\u4e00-\u9fff]',s))
def make_tokens(text):
 pairs=list(zip(text,lazy_pinyin(text,style=Style.TONE,errors=lambda x:list(x))));out=[]
 for j,(ch,py) in enumerate(pairs):
  if ch=='没':py='méi'
  if ch in ['的','得']:py='de'
  if ch=='地':py='dì' if j>0 and text[j-1]=='草' else 'de'
  if ch=='着':py='zháo' if text[j+1:j+2]=='急' else 'zhe'
  if ch=='狸':py='li'
  if ch=='妈' and j>0 and text[j-1]=='妈':py='ma'
  if ch=='宝' and j>0 and text[j-1]=='宝':py='bao'
  if ch=='看' and j>0 and text[j-1]=='看':py='kan'
  if ch in ['一','不']:
   following=next((v for c,v in pairs[j+1:] if re.match('[\u4e00-\u9fff]',c)),None);fourth=following and any(z in following for z in 'àèìòùǜ')
   py=('yí' if fourth else 'yì') if ch=='一' else ('bú' if fourth else 'bù')
  out.append({'hanzi':ch,'pinyin':py if re.match('[\u4e00-\u9fff]',ch) else '','review_status':'context_reviewed'})
 return out
def width(t):return max(96,FP.getlength(t['pinyin'])+16,FC.getlength(t['hanzi'])+16) if t['pinyin'] else max(30,FC.getlength(t['hanzi']))
SEMANTIC_LINES={
'皮皮刚走到芦苇边，':['皮皮刚走到','芦苇边，'],
'正往芦苇丛里张望。':['正往芦苇丛里','张望。'],
'里面藏着一个小鸟巢，':['里面藏着','一个小鸟巢，'],
'几颗带斑点的蛋挤在一起。':['几颗带斑点的蛋','挤在一起。'],
'上面还有小花纹。':['上面还有','小花纹。'],
'红翼鸟妈妈落在旁边，':['红翼鸟妈妈','落在旁边，'],
'急得翅膀都没收好。':['急得翅膀','都没收好。'],
'小狐狸还想往里看，':['小狐狸','还想往里看，'],
'一阵风忽然吹过来，':['一阵风','忽然吹过来，'],
'草帽在草地上滚了两圈，':['草帽在草地上','滚了两圈，'],
'小狐狸跑在他后面，':['小狐狸','跑在他后面，'],
'栗栗从小路另一头赶来，':['栗栗从小路','另一头赶来，'],
'用一根树枝拦住了帽子。':['用一根树枝','拦住了帽子。'],
'里面沾着两片草叶。':['里面沾着','两片草叶。'],
'小心地把草叶摘出来。':['小心地把草叶','摘出来。'],
'这是我妈妈给我编的。':['这是我妈妈','给我编的。'],
'刚才鸟妈妈也很着急。':['刚才鸟妈妈','也很着急。'],
'是她还没出生的小宝宝。':['是她还没出生的','小宝宝。'],
'往芦苇丛那边看了看。':['往芦苇丛那边','看了看。'],
'它看起来就是一颗蛋。':['它看起来','就是一颗蛋。'],
'以后会有小鸟从里面出来。':['以后会有小鸟','从里面出来。'],
'三个人回到芦苇边。':['三个人','回到芦苇边。'],
'小狐狸没有再往里面挤。':['小狐狸','没有再往里面挤。'],
'你们要站远一点。':['你们要','站远一点。']}
def wrap(tokens):
 text=''.join(t['hanzi'] for t in tokens)
 if text in SEMANTIC_LINES:
  rows=[];pos=0
  for line in SEMANTIC_LINES[text]:
   rows.append(tokens[pos:pos+len(line)]);pos+=len(line)
  assert pos==len(tokens)
  return rows
 rows=[];row=[]
 for tok in tokens:
  if sum(width(t) for t in row)+width(tok)>840:
   if not tok['pinyin'] and row:
    # Move the final Hanzi with its closing punctuation instead of an orphan mark.
    carry=[row.pop()];rows.append(row);row=carry
   else:rows.append(row);row=[]
  row.append(tok)
 if row:rows.append(row)
 return rows
cues=[];reviews=[]
for i,u in enumerate(T['units']):
 all_tokens=make_tokens(u['text']);reviews.append({'unit_id':u['id'],'text':u['text'],'tokens':all_tokens});charpos=0
 for phrase in [p for p in T['phrases'] if p['unit_id']==u['id']]:
  n=len(phrase['text']);tokens=all_tokens[charpos:charpos+n];charpos+=n;assert ''.join(t['hanzi'] for t in tokens)==phrase['text']
  bounds=[b for b in phrase['boundaries'] if b['type']=='WordBoundary'];starts=[]
  for b in bounds:
   word=h(b['text']);start=phrase['start_s']+b['offset']/1e7-phrase['trim_start_s'];dur=b['duration']/1e7
   starts.extend(start+dur*j/max(1,len(word)) for j in range(len(word)))
  assert len(starts)==len(h(phrase['text'])),(phrase['text'],len(starts))
  rows=wrap(tokens)
  # Long phrases have more than two rows: split at measured word positions, not equal durations.
  consumed=0
  for k in range(0,len(rows),2):
   these=rows[k:k+2];flat=[t for r in these for t in r];count=len(h(''.join(t['hanzi'] for t in flat)));start=phrase['start_s'] if k==0 else starts[consumed];consumed+=count
   nxt=next((p['start_s'] for p in T['phrases'] if p['start_s']>phrase['start_s']),T['duration_s']-1.3)
   end=starts[consumed] if k+2<len(rows) else min(phrase['end_s']+.14,nxt-.05)
   cues.append({'id':f'{phrase["phrase_id"]}_c{k//2+1}','unit_id':u['id'],'source_utterance_id':u.get('source_utterance_id'),'speaker_id':u['speaker_id'],'speaker':u['speaker'],'text':''.join(t['hanzi'] for t in flat),'start_s':round(max(0,start-.02),4),'end_s':round(end,4),'lines':these,'tokens':flat,'alignment':'actual_edge_word_boundaries_with_source_trim'})
 assert charpos==len(u['text'])
for a,b in zip(cues,cues[1:]):
 if a['end_s']>b['start_s']:a['end_s']=b['start_s']
assert ''.join(c['text'] for c in cues)==''.join(u['text'] for u in T['units'])
assert all(c['end_s']>c['start_s'] for c in cues)
assert all(len(c['lines'])<=2 and all(sum(width(t) for t in row)<=850 for row in c['lines']) for c in cues)
(P/'subtitles.ruby.json').write_text(json.dumps({'canvas':[1080,1920],'hanzi_px':76,'pinyin_px':48,'name_headers':False,'baseline_policy':'shared_font_baselines','cues':cues},ensure_ascii=False,indent=2)+'\n');(P/'pinyin_review.json').write_text(json.dumps({'status':'context_reviewed; actual pronunciation listening not certified','notes':['草地=dì，adverbial 地=de','没=méi，着急=zháo jí','狐狸li、妈妈ma、宝宝bao、看看kan轻声','一/不按后字变调，三声保留词典调'],'units':reviews},ensure_ascii=False,indent=2)+'\n')
def st(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
(P/'subtitles.srt').write_text('\n\n'.join(f'{i+1}\n{st(c["start_s"])} --> {st(c["end_s"])}\n{c["text"]}' for i,c in enumerate(cues))+'\n')
print('CUES',len(cues),'HANZI',len(h(''.join(c['text'] for c in cues))),'MIN_DURATION',min(c['end_s']-c['start_s'] for c in cues))
