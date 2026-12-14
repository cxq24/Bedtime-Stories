"""Migrate the inherited v002 media timeline to the current picturebook gate schema."""
from pathlib import Path
import hashlib,json,subprocess
from copy import deepcopy
from PIL import ImageFont
import sys

ROOT=Path(__file__).resolve().parents[4]
P=ROOT/'episodes/wmw010/v003'
sys.path.insert(0,str(ROOT/'local/picturebook'))
sys.path.insert(0,str(P/'tools'))
import reading

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text())
def write(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

src=read(ROOT/'docs/story-development/mother-west-wind/结构化JSON/series_v001.json')
ep=next(e for e in src['episodes'] if e['id']=='wmw010')
rows=reading.draft(ep)
old_rows=read(P/'pinyin_review.json')['units']
production=read(P/'production_script.json')['units']
prod_by_unit={u['id']:u for u in production}
pieces={}
for u in production:
  uid=u.get('source_utterance_id')
  if uid: pieces.setdefault(uid,[]).append(u)
for row in rows:
  phrase_rows=[r for r in old_rows if prod_by_unit[r['unit_id']].get('source_utterance_id')==row['id']]
  tokens=[t for r in phrase_rows for t in r['tokens']]
  joined=''.join(t['hanzi'] for t in tokens)
  # The original display preserves paragraph breaks; add the exact breaks back
  # between source spans while retaining the prior reviewed occurrence readings.
  text=row['display']; pinyin=[]; cursor=0
  for unit in pieces[row['id']]:
    part=unit['text']; idx=text.find(part,cursor)
    if idx<0: raise ValueError((row['id'],part,cursor))
    if idx>cursor: pinyin.extend(['']*(idx-cursor))
    ph=next(r for r in phrase_rows if r['unit_id']==unit['id'])
    pinyin.extend(t['pinyin'] for t in ph['tokens']);cursor=idx+len(part)
  if cursor<len(text):pinyin.extend(['']*(len(text)-cursor))
  if len(pinyin)!=len(text):raise ValueError((row['id'],len(pinyin),len(text),joined))
  for i,ch in enumerate(text):
    if reading.han(ch) and not pinyin[i]:
      # Preserve the reviewed 儿化 as a suffix marker instead of a second
      # independent syllable; keep other Hanzi covered by the dictionary draft.
      pinyin[i]='r' if ch=='儿' else row['pinyin'][i]
  row['pinyin']=pinyin;row['context_reviewed']=True
  row['exceptions']={str(h['index']):'保留v002逐句语境读音审定；单集口播尚未人工听审' for h in row['hints'] if pinyin[h['index']]!=h['target']}
  row['overrides']=[]
reading.validate(ep,rows)
write(P/'reading.json',rows)

# Retain the original renderer input separately; the gate's canonical timeline
# records one source utterance per row and keeps real sample boundaries.
render_tl=P/'audio/timeline_render.json'
old=read(render_tl if render_tl.exists() else P/'audio/timeline.json')
write(render_tl,old)
mix=P/'audio/dialogue.mp3'; flac=P/'audio/dialogue.flac'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(mix),'-ac','1','-ar','48000','-c:a','flac',str(flac)],check=True)
units=[]; srcdir=P/'audio/source_units';srcdir.mkdir(exist_ok=True)
for row in rows:
  members=pieces[row['id']]
  timed=[u for u in old['units'] if u['unit']['id'] in {m['id'] for m in members}]
  start=min(u['start_s'] for u in timed);end=max(u['end_s'] for u in timed)
  dest=srcdir/f"{row['id']}.mp3"
  subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(start),'-t',str(end-start),'-i',str(flac),'-vn','-c:a','libmp3lame','-q:a','4',str(dest)],check=True)
  boundaries=[]
  for phrase in old['phrases']:
    if phrase['unit_id'] in {m['id'] for m in members}:
      boundaries.extend(b for b in phrase['boundaries'] if b['type']=='WordBoundary')
  units.append({'unit_id':row['id'],'speaker_id':members[0]['speaker_id'],'source_text':row['source'],'speaker':row['speaker'],'text':row['tts'],'start_s':start,'end_s':end,
    'source_mp3':str(dest.relative_to(ROOT)),'hash':sha(dest),'boundaries':boundaries})
tl={'version':'v003','status':'generated_for_user_review','source_path':'docs/story-development/mother-west-wind/结构化JSON/series_v001.json',
  'duration_s':old['duration_s'],'fps':old['fps'],'reading_sha256':sha(P/'reading.json'),'mix_sha256':sha(flac),
  'units':units,'renderer_timeline':'audio/timeline_render.json'}
write(P/'audio/timeline.json',tl)

# Add current gate fields to each authored word card; preserve exact token/audio timing.
ruby=read(P/'subtitles.ruby.json');ruby['fps']=25;ruby['reading_sha256']=sha(P/'reading.json')
prod_map={u['id']:u.get('source_utterance_id') for u in production}
layout=read(P/'checks/layout_metrics.json')
for c in ruby['cues']:
  c['unit_id']=prod_map[c['unit_id']]
  c['start']=round(c['start_s']*25);c['end']=round(c['end_s']*25)
  met=layout[c['id']];x,y,x2,y2=met['rect'];c['box']=[x,y,x2,y2]
  c['kind']='narration' if c['speaker_id']=='narrator' else 'speech'
  if c['speaker_id']=='narrator': c['dots']=[];c['head']=None
  else:
    tip=met['tail_tip'];c['head']=tip
    from render_episode import curve
    base_x=max(x+28,min(x2-28,tip[0]));startp=(base_x,y2+18);control=((base_x+tip[0])/2,y2+(tip[1]-y2)*.48)
    pts=curve(startp,control,tip,30)
    c['dots']=[[round(px,2),round(py,2),r] for (px,py),r in zip((pts[8],pts[17],pts[26]),(8,11,14))]
  c['tokens']=deepcopy(c['tokens'])
# Insert source newlines between phrase cards, then assign occurrence indices
# to the flattened tokens and the visible line tokens in parallel.
for row in rows:
  cues=[c for c in ruby['cues'] if c['unit_id']==row['id']]
  text=row['display'];pos=0;flat_offset=0;previous=None
  for c in cues:
    while pos<len(text) and text[pos]=='\n':
      if previous is None:raise ValueError((row['id'],'leading paragraph break'))
      token={'index':pos,'hanzi':'\n','pinyin':''}
      previous['tokens'].append(token);previous['lines'][-1].append(token);previous['text']+='\n';pos+=1
    for token in c['tokens']:
      if pos>=len(text):raise ValueError((row['id'],'extra subtitle token'))
      if token['hanzi']!=text[pos]:raise ValueError((row['id'],pos,token['hanzi'],text[pos]))
      token['index']=pos;pos+=1
    line_tokens=[t for line in c['lines'] for t in line]
    if len(line_tokens)!=len(c['tokens']):raise ValueError((c['id'],'line/token count'))
    for line_token,token in zip(line_tokens,c['tokens'],strict=True):line_token.update(index=token['index'],hanzi=token['hanzi'],pinyin=token['pinyin'])
    previous=c;flat_offset=pos
  if pos<len(text):
    # Remaining characters are original paragraph breaks only.
    trailing=text[pos:]
    if any(ch!='\n' for ch in trailing):raise ValueError((row['id'],pos,trailing))
    cues[-1]['tokens'].extend({'index':i,'hanzi':ch,'pinyin':''} for i,ch in enumerate(trailing,pos))
    cues[-1]['lines'][-1].extend({'index':i,'hanzi':ch,'pinyin':''} for i,ch in enumerate(trailing,pos))
  # Ensure card text includes every token, including the display paragraph breaks.
  for c in cues:
    c['text']=''.join(t['hanzi'] for t in c['tokens'])
write(P/'subtitles.ruby.json',ruby)
print(f"Migrated review schema: {len(rows)} source utterances, {len(ruby['cues'])} cards")
