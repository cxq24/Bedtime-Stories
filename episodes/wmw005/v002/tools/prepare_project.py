from pathlib import Path
import json,re,hashlib
P=Path(__file__).resolve().parents[1]
SRC=Path('/workspace/work/westwind_series_v001/deliverables/series_v001.json')
SERIES=json.loads(SRC.read_text())
EP=next(e for e in SERIES['episodes'] if e['id']=='wmw005')
OPENING='皮皮还没回家？'
VOICE={'narrator':'zh-CN-XiaoxiaoNeural','pipi':'zh-CN-YunxiaNeural','lili':'zh-CN-XiaoyiNeural','redwing_mother':'en-US-AvaMultilingualNeural','goat_teacher':'zh-CN-YunjianNeural'}
RATE={'narrator':'-5%','pipi':'-6%','lili':'-5%','redwing_mother':'-6%','goat_teacher':'-3%'}
PITCH={'narrator':'-2Hz','pipi':'+0Hz','lili':'+2Hz','redwing_mother':'-1Hz','goat_teacher':'-4Hz'}
PAUSE={'，':0.22,'、':0.18,'。':0.42,'！':0.32,'？':0.42,'；':0.3,'…':0.5}
def units_for():
 out=[{'id':'wmw005_opening','speaker_id':'narrator','speaker':'皮皮妈妈／旁白','text':OPENING,'delivery_hint':'短句问出“还没回家？”的悬念，温和不吓人，停一下再进角色对白。','source_utterance_id':None}]
 for u in EP['utterances']:
  sid=u['speaker_id']; parts=[]
  if sid=='narrator':
   # Split narrative into natural spoken sentences, removing only formatting newlines.
   source=u['text'].replace('\n','').replace('\r','')
   parts=[x for x in re.findall(r'[^。！？!?；…]+[。！？!?；…]*',source) if x]
  else: parts=[u['text']]
  for n,text in enumerate(parts,1):
   suffix=f'_p{n}' if len(parts)>1 else ''
   out.append({'id':u['id']+suffix,'speaker_id':sid,'speaker':u['speaker'],'text':text,'delivery_hint':u.get('delivery_hint'),'source_utterance_id':u['id']})
 return out
UNITS=units_for()
source_hanzi=''.join(re.findall('[\u4e00-\u9fff]',''.join(u['text'] for u in EP['utterances'])))
new_hanzi=''.join(re.findall('[\u4e00-\u9fff]',''.join(u['text'] for u in UNITS[1:])))
assert source_hanzi==new_hanzi and len(source_hanzi)==EP['hanzi_count']
# Speech performance is recorded as intent and parameters, not claimed as human emotion control.
plans=[]
for u in UNITS:
 sid=u['speaker_id']; text=u['text']; direction='温暖、自然地讲述，留出画面阅读时间。'
 if u['id']=='wmw005_opening':direction='轻轻提出疑问，像妈妈发现孩子还在玩；语调含好奇，不做惊吓式悬念。'
 elif sid=='lili' and u['source_utterance_id']=='wmw005_u001':direction='提醒天快黑了，语气关心、柔和，不催促责备。'
 elif sid=='pipi' and u['source_utterance_id']=='wmw005_u002':direction='舍不得结束游戏，先试探请求，再带一点孩子气的保证。'
 elif sid=='lili' and u['source_utterance_id']=='wmw005_u004':direction='认真交代约定，语气稳稳的，给皮皮安全感。'
 elif sid=='narrator' and ('草地暗下来' in text or '往前迈了半步' in text):direction='节奏放缓、轻声，听出一点不安；停顿后再引出芦苇里的声音。'
 elif sid=='redwing_mother':direction='有些着急但不惊慌，像在保护巢顶；之后的感谢温暖而放松。'
 elif sid=='pipi' and u['source_utterance_id']=='wmw005_u009':direction='隔着树边喊，主动提供帮忙，声音亮一些但不大喊。'
 elif sid=='narrator' and text=='不够长。':direction='单独留出短停顿，轻轻点出第一次尝试没有成功。'
 elif sid=='lili' and u['source_utterance_id']=='wmw005_u015':direction='看到皮皮后松口气，带着一点急切和关心。'
 elif sid=='goat_teacher':direction='稳、温和、可靠，不训斥；用邀请的语气带大家回家。'
 elif sid=='pipi' and u['source_utterance_id']=='wmw005_u020':direction='轻松地放下今天的游戏，语气平静、满足，适合安静收尾。'
 pieces=re.findall(r'(?:……)?[^，。！？；…]+[，。！？；…]*',text)
 if not pieces:pieces=[text]
 rate=RATE[sid];pitch=PITCH[sid]
 if u['id']=='wmw005_opening':rate='-8%'
 if sid=='narrator' and any(k in text for k in ['暗下来','往前迈','忽然']):rate='-9%'
 if sid=='redwing_mother' and u['source_utterance_id']=='wmw005_u007':rate='-4%'
 parts=[]
 for i,part in enumerate(pieces):
  mark=next((c for c in '？！。；，…' if part.endswith(c)),None)
  pause=PAUSE.get(mark,0.25) if i+1<len(pieces) else 0
  if sid=='narrator' and mark in '。！？' and i+1<len(pieces):pause=max(pause,0.52)
  if u['source_utterance_id']=='wmw005_u011' and part=='不够长。':pause=0.58
  parts.append({'text':part,'rate':rate,'pitch':pitch,'db':0,'pause_after_s':pause})
 plans.append({'unit':u,'direction':direction,'parts':parts,'pause_after_s':0.55 if sid!='narrator' else 0.34})
production={'source':'docs/story-development/mother-west-wind/结构化JSON/series_v001.json','source_episode':'wmw005','story_title':EP['title'],'opening_addition':OPENING,'body_unchanged':True,'units':UNITS,'hanzi_count_body':len(source_hanzi),'hanzi_count_with_opening':len(source_hanzi)+len(re.findall('[\u4e00-\u9fff]',OPENING))}
(P/'production_script.json').write_text(json.dumps(production,ensure_ascii=False,indent=2)+'\n')
(P/'script_snapshot.json').write_text(json.dumps({'series_id':SERIES['id'],'series_version':SERIES['version'],'episode':EP},ensure_ascii=False,indent=2)+'\n')
(P/'voice_cast.json').write_text(json.dumps({'episode':'wmw005','narrator':{'id':'narrator','name':'皮皮妈妈／旁白','voice':VOICE['narrator'],'pitch':'-2Hz','status':'existing_source_confirmed'},'cast':[{'id':sid,'name':name,'voice':VOICE[sid],'pitch':PITCH[sid],'source':'existing series voice candidate','status':'candidate_pending_user_audition'} for sid,name in [('pipi','皮皮'),('lili','栗栗'),('redwing_mother','红翼鸟妈妈'),('goat_teacher','山羊老师')]],'emotion_api':'Edge TTS has no dedicated emotion style API; direction is intent only.','listening_status':'synthetic_audio_pending_render; human listening not certified'},ensure_ascii=False,indent=2)+'\n')
(P/'performance_plan.json').write_text(json.dumps({'plan':plans,'speech_rate_policy':'natural 1x starting point; small per-line adjustments and intentional pauses; no time stretching','capability':'rate/pitch/volume plus pauses only; no dedicated emotion style API','approval':'user listening pending'},ensure_ascii=False,indent=2)+'\n')
scenes=[
 {'id':'A','start_source':None,'visible':['pipi','lili'],'state':'暖色傍晚，皮皮和栗栗蹲在浅水沟边放叶子船。'},
 {'id':'B','start_source':'wmw005_u004','visible':['pipi','lili'],'state':'栗栗去请老师，皮皮按约留在大树边；叶子船还卡在石头旁。'},
 {'id':'C','start_source':'wmw005_u007','visible':['pipi','redwing_mother'],'state':'天色转蓝金，皮皮留在树旁；芦苇边红翼鸟妈妈按着被风掀起的巢顶叶。'},
 {'id':'D','start_source':'wmw005_u009','visible':['pipi','redwing_mother'],'state':'皮皮把长细草放在平石上，鸟妈妈用它固定遮雨叶。'},
 {'id':'E','start_source':'wmw005_u014','visible':['pipi','lili','goat_teacher'],'state':'栗栗和提灯的山羊老师接回皮皮；三人走到水沟边，叶子船留在水边过夜。'}]
(P/'continuity.json').write_text(json.dumps({'status':'planned_for_render','scope':'full_wmw005','cast':['pipi','lili','redwing_mother','goat_teacher'],'safety':'Pipi stays beside the agreed tree and is escorted home; no roaming alone or sleeping outdoors.','props':{'leaf_boat':'single leaf boat starts by the water, is not lost and remains safely by the bank at night','nest_roof':'one broad leaf secured by grass after the breeze lifts it','lantern':'teacher carries a small warm lantern for the walk home'},'scenes':scenes,'transition_s':0.16},ensure_ascii=False,indent=2)+'\n')
# Human-readable script is one source of truth with source chapter disclosure.
lines=[f'# WMW005《{EP["title"]}》｜剧本阅读版','',f'来源：原书第{EP["original_chapter"]}章《{EP["original_title"]}》，大幅改编；这是皮皮系列的再创作，不是原文复述。','',f'开场引子（皮皮妈妈）：{OPENING}','']
for u in UNITS[1:]:lines.append(f'**{u["speaker"]}：**{u["text"]}')
lines+=['','改编重点：保留“贪玩晚归、天色变暗、主动帮助邻居”的情节骨架；把危险的夜行与捕食情节改为皮皮按约待在大树边、帮助红翼鸟妈妈修好遮雨叶，并由栗栗和山羊老师接回家。']
(P/'剧本阅读版.md').write_text('\n'.join(lines)+'\n')
(P/'source_info.json').write_text(json.dumps({'book':'The Adventures of Jimmy Skunk?','series_source_title':'The Adventures of Poor Mrs. Quack (Mother West Wind stories)','original_chapter':EP['original_chapter'],'original_title':EP['original_title'],'adaptation_level':EP['adaptation_level'],'adaptation_notes':EP['adaptation_notes'],'series_synopsis':EP['original_synopsis'],'new_synopsis':EP['synopsis'],'source_episode_id':EP['id'],'user_script_review_status':EP['review_status']},ensure_ascii=False,indent=2)+'\n')
print('units',len(UNITS),'hanzi',production['hanzi_count_body'],'opening',production['hanzi_count_with_opening'],'TTS parts',sum(len(x['parts']) for x in plans))
