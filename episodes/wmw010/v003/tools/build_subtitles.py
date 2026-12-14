from pathlib import Path
import json,re
from pypinyin import lazy_pinyin,Style
from PIL import ImageFont
P=Path(__file__).resolve().parents[1];T=json.loads((P/'audio/timeline_render.json').read_text())
ROOT=Path(__file__).resolve().parents[1]/'fonts';FC=ImageFont.truetype(str(ROOT/'NotoSansCJKsc-Regular.otf'),76);FP=ImageFont.truetype(str(ROOT/'NotoSans-Regular.ttf'),48)
def han(s):return ''.join(re.findall('[\u4e00-\u9fff]',s))
def tokens_for(text):
 pairs=list(zip(text,lazy_pinyin(text,style=Style.TONE,errors=lambda x:list(x))));out=[]
 for j,(ch,py) in enumerate(pairs):
  if ch in '的得地':py={'的':'de','得':'de','地':'de'}[ch]
  if ch=='着':py='zháo' if text[j:j+2]=='着急' or (j and text[j-1]=='不') else 'zhe'
  if ch=='长' and any(x in text for x in ['长草','不够长','更长']):py='cháng';polyphone=True
  else:polyphone=False
  if ch=='子' and j>0 and text[j-1] in '叶树草石榛':py='zi'
  if ch=='会' and j>0 and text[j-1]=='一':py='huì'
  if ch in '会这' and text[j+1:j+2]=='儿':py=py+'r'
  if ch=='儿' and j>0 and text[j-1] in '会这':py=''
  if ch in '一不':
   nxt=next((pairs[k][1] for k in range(j+1,len(pairs)) if re.match('[\u4e00-\u9fff]',pairs[k][0])),None)
   if ch=='一':py='yí' if nxt and any(x in nxt for x in 'àèìòùǜ') else 'yì'
   else:py='bú' if nxt and any(x in nxt for x in 'àèìòùǜ') else 'bù'
  out.append({'hanzi':ch,'pinyin':py if re.match('[\u4e00-\u9fff]',ch) else '','review_status':'polyphone_context_reviewed_audio_listen_pending' if polyphone else 'context_reviewed_pending_human_audio_review'})
 return out
def width(t):return max(96,FP.getlength(t['pinyin'])+16,FC.getlength(t['hanzi'])+16) if t['pinyin'] else max(30,FC.getlength(t['hanzi']))
SEMANTIC_LINES={
 '我没看见您坐在这里。':['我没看见','您坐在这里。'],
 '我想再游一小段，':['我想再游','一小段，'],
 '这一趟怎么这么安静？':['这一趟怎么','这么安静？'],
 '皮皮蹲在浅浅的水沟边，':['皮皮蹲在浅浅的','水沟边，'],
 '小船刚漂到石头旁，':['小船刚漂到','石头旁，'],
 '他拿小树枝拨了一下，':['他拿小树枝','拨了一下，'],
 '终于看着它穿过草根。':['终于看着它','穿过草根。'],
 '栗栗已经走到路口。':['栗栗已经走到','路口。'],
 '那我去请老师来接。':['那我去请老师','来接。'],
 '你在这棵大树边等着，':['你在这棵大树边','等着，'],
 '皮皮看着远处的灌木，':['皮皮看着远处','的灌木，'],
 '觉得它们都像自己回家时经过的那一丛。':['觉得它们都像自己','回家时经过的','那一丛。'],
 '芦苇里传来一声轻叫。':['芦苇里传来','一声轻叫。'],
 '鸟妈妈正压着巢顶的一片大叶子。':['鸟妈妈正压着','巢顶的一片','大叶子。'],
 '固定叶子的细草断了，':['固定叶子的','细草断了，'],
 '皮皮站在树边喊她。':['皮皮站在','树边喊她。'],
 '请替我放在那块平石上，':['请替我放在','那块平石上，'],
 '皮皮捡起脚边几根长草，':['皮皮捡起','脚边几根长草，'],
 '摆在紧挨大树的平石上。':['摆在紧挨大树的','平石上。'],
 '皮皮又选了一根更长的。':['皮皮又选了','一根更长的。'],
 '叶子终于固定住了。':['叶子终于','固定住了。'],
 '小路上传来脚步声。':['小路上传来','脚步声。'],
 '栗栗和山羊老师一起走了过来。':['栗栗和山羊老师','一起走了过来。'],
 '我还怕你自己走了！':['我还怕你','自己走了！'],
 '我一直在大树这里。':['我一直在','大树这里。'],
 '皮皮接过老师递来的小灯。':['皮皮接过老师','递来的小灯。'],
 '他看见自己的叶子船又卡住了。':['他看见自己的','叶子船又卡住了。'],
 '让它也在这儿歇一晚吧。':['让它也在这儿','歇一晚吧。'],
 '怎么一颗都没有了？':['怎么一颗','都没有了？'],
 '不用看，那是我的。':['不用看，','那是我的。'],
 '松鸦往巢边挪了挪。':['松鸦往巢边','挪了挪。'],
 '团团捡起来，看了看。':['团团捡起来，','看了看。'],
 '松鸦把头埋低了一点。':['松鸦把头','埋低了一点。'],
 '我再去找，补给你。':['我再去找，','补给你。'],
 '像往常那样喊他。':['像往常那样','喊他。']
}
def wrap(ts):
 text=''.join(t['hanzi'] for t in ts)
 if text in SEMANTIC_LINES:
  out=[];pos=0
  for line in SEMANTIC_LINES[text]:
   out.append(ts[pos:pos+len(line)]);pos+=len(line)
  assert pos==len(ts)
  return out
 rows=[];row=[]
 for tok in ts:
  if row and sum(width(t) for t in row)+width(tok)>840:
   if not tok['pinyin'] and row:
    carry=[row.pop()];rows.append(row);row=carry
   else:rows.append(row);row=[]
  row.append(tok)
 if row:rows.append(row)
 return rows
cues=[];units_review=[]
for i,u in enumerate(T['units']):
 meta=u['unit'];ts=tokens_for(meta['text']);units_review.append({'unit_id':meta['id'],'speaker_id':meta['speaker_id'],'text':meta['text'],'tokens':ts});cursor=0
 for p in (p for p in T['phrases'] if p['unit_id']==u['unit']['id']):
  n=len(p['text']);tt=ts[cursor:cursor+n];cursor+=n;assert ''.join(x['hanzi'] for x in tt)==p['text']
  starts=[]
  for b in (b for b in p['boundaries'] if b['type']=='WordBoundary'):
   word=han(b['text']);st=p['start_s']+b['offset']/1e7-p['trim_start_s'];dur=b['duration']/1e7
   starts.extend(st+dur*j/max(1,len(word)) for j in range(len(word)))
  assert len(starts)==len(han(p['text'])),(p['phrase_id'],p['text'],len(starts))
  rows=wrap(tt);consumed=0
  for k in range(0,len(rows),2):
   block=rows[k:k+2];flat=[z for r in block for z in r];count=len(han(''.join(z['hanzi'] for z in flat)))
   start=p['start_s'] if k==0 else starts[consumed];consumed+=count
   next_start=next((q['start_s'] for q in T['phrases'] if q['start_s']>p['start_s']),T['duration_s']-.8)
   end=starts[consumed] if k+2<len(rows) else min(p['end_s']+.16,next_start-.04)
   cues.append({'id':f'{p["phrase_id"]}_c{k//2+1}','unit_id':u['unit']['id'],'source_utterance_id':u['unit'].get('source_utterance_id'),'speaker_id':u['unit']['speaker_id'],'speaker':u['unit']['speaker'],'text':''.join(z['hanzi'] for z in flat),'start_s':round(max(0,start-.02),4),'end_s':round(end,4),'lines':block,'tokens':flat,'alignment':'edge_word_boundaries_adjusted_for_trim'})
 assert cursor==len(ts)
for a,b in zip(cues,cues[1:]):
 if a['end_s']>b['start_s']:a['end_s']=b['start_s']
assert ''.join(c['text'] for c in cues)==''.join(u['unit']['text'] for u in T['units'])
assert all(c['end_s']>c['start_s'] and len(c['lines'])<=2 for c in cues)
bad=[(c['id'],''.join(x['hanzi'] for x in row),sum(width(x) for x in row)) for c in cues for row in c['lines'] if sum(width(x) for x in row)>850]
if bad: print('WIDE',bad); raise SystemExit(2)
(P/'subtitles.ruby.json').write_text(json.dumps({'canvas':[1080,1920],'hanzi_px':76,'pinyin_px':48,'name_headers':False,'baseline_policy':'shared_font_baselines','cues':cues},ensure_ascii=False,indent=2)+'\n')
(P/'pinyin_review.json').write_text(json.dumps({'status':'context_reviewed; audio pronunciation not human-certified','rules':['一/不按后字声调进行变调；一会儿=yí huìr，一只/一根/一起=yì。','的/得/地按语法标为轻声de；叶子、树叶等轻声子复核。','故事出现单独字音、轻声、儿化时依口语语境复核。','Edge TTS音频尚待用户听审，文字拼音校对不等同发音听审。'],'units':units_review},ensure_ascii=False,indent=2)+'\n')
def stamp(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
(P/'subtitles.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(c["start_s"])} --> {stamp(c["end_s"])}\n{c["text"]}' for i,c in enumerate(cues))+'\n')
print('CUES',len(cues),'HANZI',len(han(''.join(c['text'] for c in cues))),'MIN_DURATION',round(min(c['end_s']-c['start_s'] for c in cues),3),'MAX_ROWS',max(len(c['lines']) for c in cues))
