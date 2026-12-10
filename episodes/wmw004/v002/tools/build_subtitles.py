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
  if ch=='着':py='zháo' if text[j+1:j+2]=='急' or text[j-1:j]=='不' else 'zhe'
  if ch=='长':py='cháng' if text[j+1:j+2]=='尾' else 'zhǎng'
  if ch=='觉':py='jiào'
  if ch=='数' and '往盘里数' in text:py='shǔ'
  if ch=='候' and j>0 and text[j-1]=='时':py='hou'
  if ch=='爷' and j>0 and text[j-1]=='爷':py='ye'
  if ch=='巴':py='ba'
  if ch=='头' and j>0 and text[j-1]=='石':py='tou'
  if ch=='唤' and j>0 and text[j-1]=='使':py='huan'
  if ch=='妈' and j>0 and text[j-1]=='妈':py='ma'
  if ch=='宝' and j>0 and text[j-1]=='宝':py='bao'
  if ch=='看' and j>0 and text[j-1]=='看':py='kan'
  if ch in ['一','不']:
   if ch=='一' and text[j+1:j+2]=='、':
    py='yī'
   following=next((('jiào' if c=='觉' else v) for c,v in pairs[j+1:] if re.match('[\u4e00-\u9fff]',c)),None);fourth=following and any(z in following for z in 'àèìòùǜ')
   if not (ch=='一' and text[j+1:j+2]=='、'):
    py=('yí' if fourth else 'yì') if ch=='一' else ('bú' if fourth else 'bù')
  out.append({'hanzi':ch,'pinyin':py if re.match('[\u4e00-\u9fff]',ch) else '','review_status':'context_reviewed'})
 return out
def width(t):return max(96,FP.getlength(t['pinyin'])+16,FC.getlength(t['hanzi'])+16) if t['pinyin'] else max(30,FC.getlength(t['hanzi']))
SEMANTIC_LINES={'我的尾巴少了一截！': ['我的尾巴', '少了一截！'], '一只小蝌蚪绕着水草游来游去，': ['一只小蝌蚪', '绕着水草', '游来游去，'], '是不是藏在叶子后面了？': ['是不是', '藏在叶子后面了？'], '昨天还能碰到这片叶子，': ['昨天还能', '碰到这片叶子，'], '你有没有撞到石头？': ['你有没有', '撞到石头？'], '看见青蛙爷爷坐在岸边。': ['看见青蛙爷爷', '坐在岸边。'], '连一点尾巴尖也没有。': ['连一点尾巴尖', '也没有。'], '你的尾巴也不见了？': ['你的尾巴', '也不见了？'], '也拖着一条长尾巴。': ['也拖着一条', '长尾巴。'], '长成青蛙的时候，': ['长成青蛙', '的时候，'], '尾巴会慢慢被身体吸收掉。': ['尾巴会慢慢', '被身体吸收掉。'], '可我一直用尾巴游泳。': ['可我一直', '用尾巴游泳。'], '青蛙爷爷往前挪了挪。': ['青蛙爷爷', '往前挪了挪。'], '小蝌蚪慢慢转了个身。': ['小蝌蚪慢慢', '转了个身。'], '多了两条小小的后腿。': ['多了两条', '小小的后腿。'], '可它们总是不听使唤。': ['可它们总是', '不听使唤。'], '先试着轻轻蹬一下。': ['先试着', '轻轻蹬一下。'], '小蝌蚪蹬了蹬腿，': ['小蝌蚪', '蹬了蹬腿，'], '歪着身子撞上了一片落叶。': ['歪着身子', '撞上了', '一片落叶。'], '皮皮伸出一根小树枝，': ['皮皮伸出', '一根小树枝，'], '把挡路的落叶拨开。': ['把挡路的落叶', '拨开。'], '小蝌蚪又试了一次。': ['小蝌蚪', '又试了一次。'], '他往前游了一小段。': ['他往前', '游了一小段。'], '回头看看自己的腿，': ['回头看看', '自己的腿，'], '是不是用上它们了？': ['是不是', '用上它们了？'], '夕阳照到池塘上，': ['夕阳照到', '池塘上，'], '皮皮和栗栗准备回家。': ['皮皮和栗栗', '准备回家。'], '沿着岸边游了一段。': ['沿着岸边', '游了一段。'], '明天我们再来看你。': ['明天我们', '再来看你。']}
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
(P/'subtitles.ruby.json').write_text(json.dumps({'canvas':[1080,1920],'hanzi_px':76,'pinyin_px':48,'name_headers':False,'baseline_policy':'shared_font_baselines','cues':cues},ensure_ascii=False,indent=2)+'\n');(P/'pinyin_review.json').write_text(json.dumps({'status':'context_reviewed; actual pronunciation listening not certified','notes':['尾巴ba、爷爷ye、石头tou、使唤huan、看看kan轻声','长尾巴=cháng；长成/长腿/长大=zhǎng','够不着/用不着=zháo；一觉=jiào','一/不按后字变调，三声保留词典调'],'units':reviews},ensure_ascii=False,indent=2)+'\n')
def st(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
(P/'subtitles.srt').write_text('\n\n'.join(f'{i+1}\n{st(c["start_s"])} --> {st(c["end_s"])}\n{c["text"]}' for i,c in enumerate(cues))+'\n')
print('CUES',len(cues),'HANZI',len(h(''.join(c['text'] for c in cues))),'MIN_DURATION',min(c['end_s']-c['start_s'] for c in cues))
