from pathlib import Path
import json,asyncio,os,re,hashlib,subprocess,math
import numpy as np
import edge_tts
import edge_tts.communicate as communicate
P=Path(__file__).resolve().parents[1];SR=48000
SCRIPT=json.loads((P/'production_script.json').read_text());UNITS=SCRIPT['units']
VOICE={'narrator':'zh-CN-XiaoxiaoNeural','pipi':'zh-CN-YunxiaNeural','lili':'zh-CN-XiaoyiNeural','grandfather_frog':'zh-CN-YunyangNeural','tadpole':'zh-TW-HsiaoChenNeural','young_fox':'zh-CN-YunxiNeural'}
if os.environ.get('SSL_CERT_FILE'):communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
proxy=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy');sem=asyncio.Semaphore(3)
def ff(*args):return subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error',*map(str,args)])
def chars(s):return ''.join(re.findall('[\u4e00-\u9fff]',s))
def splitparts(text):return re.findall(r'(?:……)?[^，。！？；…]+[，。！？；…]*',text)
def plan(u):
 sid=u['speaker_id'];ref=u.get('source_utterance_id','opening');text=u['text'];rate='-12%';pitch='-2Hz';db=0;direction='温暖自然地讲述，像在讲给孩子听，情绪随情节起伏'
 if sid=='pipi': rate='-13%';pitch='+0Hz';direction='从远处找朋友，声音清楚亲切，慢慢带出方向'
 if sid=='lili': rate='-14%';pitch='+2Hz';direction='先警惕、再讲清不舒服，最后放松下来；坚定而不凶'
 if sid=='young_fox': rate='-14%';pitch='+1Hz';direction='顽皮但不坏；受惊短促，随后真诚道歉，结尾害羞地邀请'
 if ref=='opening': rate='-8%';pitch='-2Hz';direction='轻轻抛出悬念，让观众看清是谁吓了谁'
 if text=='哇！': rate='-3%';pitch='+2Hz';direction='突然发现栗栗竖起刺，短促惊讶但不尖叫'
 if '刚才……' in text: rate='-15%';pitch='+2Hz';direction='迷茫地自言自语，停顿后带一点不安'
 if '你别过来' in text: rate='-9%';pitch='+3Hz';direction='受惊后保护自己，清楚表达边界，不尖叫'
 if '对不起' in text: rate='-16%';pitch='+0Hz';direction='意识到玩笑吓到了朋友，诚恳、轻声道歉'
 if '我不这样了' in text: rate='-15%';pitch='+0Hz';direction='认真答应，不敷衍'
 if '我正在找路' in text: rate='-12%';pitch='+2Hz';direction='解释刚才为什么害怕，语气认真但逐渐安定'
 if '明天' in text: rate='-16%';pitch='+0Hz';direction='有点犹豫，轻轻提出邀请'
 if '先叫我的名字' in text: rate='-14%';pitch='+2Hz';direction='温和地给出下一次相处的办法'
 if sid=='narrator' and any(x in text for x in ['哇','猛地','吓了一跳']): rate='-11%';direction='画面感清晰，短暂停顿，惊讶不过度'
 pieces=splitparts(text);parts=[]
 for i,t in enumerate(pieces):
  pause=.2 if t.endswith('，') else (.32 if t.endswith(('。','！','？','…')) else .25)
  if '……' in t or '……' in text: pause=max(pause,.3)
  parts.append({'text':t,'rate':rate,'pitch':pitch,'db':db,'pause_after_s':pause if i+1<len(pieces) else 0})
 return {'unit':u,'direction':direction,'parts':parts,'pause_after_s':.55 if sid!='narrator' else .38}

PLAN=[plan(u) for u in UNITS]
# Reuse exactly matching cached synthesis, never substitute another speaker.
CACHE=[]
for root in [Path('/workspace/work/westwind_bubbles_v004/project/audio/phrases')]:
 for p in root.glob('*.json'):
  d=json.loads(p.read_text());CACHE.append((d,p.with_suffix('.mp3'),p))
async def synth(i,j,spec):
 rid=UNITS[i]['speaker_id'];cfg={'voice':VOICE[rid],'rate':spec['rate'],'pitch':spec['pitch'],'volume':'+0%'};canonical_text=spec['text'];overrides=json.loads((P/'pronunciation_overrides.json').read_text())['entries'] if (P/'pronunciation_overrides.json').exists() else [];text=next((q['tts_input_text'] for q in overrides if q['speaker_id']==rid and q['canonical_text']==canonical_text),canonical_text);path=P/'audio/phrases'/f'u{i:02}_p{j+1:02}.mp3';meta=path.with_suffix('.json');fp=hashlib.sha256(json.dumps({'text':text,**cfg},ensure_ascii=False,sort_keys=True).encode()).hexdigest()
 async with sem:
  if not(path.exists() and meta.exists() and json.loads(meta.read_text()).get('fingerprint')==fp):
   cached=next(((a,b) for d,a,b in CACHE if d.get('text')==text and all(d.get(k)==v for k,v in cfg.items())),None)
   if cached:
    import shutil
    if path.exists():path.unlink()
    shutil.copyfile(cached[0],path);d=json.loads(cached[1].read_text());d['fingerprint']=fp;meta.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
   else:
    for attempt in range(3):
     try:
      stream=edge_tts.Communicate(text,**cfg,proxy=proxy,boundary='WordBoundary',connect_timeout=15,receive_timeout=50);bounds=[];tmp=path.with_suffix('.partial')
      with tmp.open('wb') as f:
       async for m in stream.stream():
        if m['type']=='audio':f.write(m['data'])
        else:bounds.append(m)
      assert tmp.stat().st_size>0;tmp.replace(path);meta.write_text(json.dumps({'text':canonical_text,'tts_input_text':text,**cfg,'fingerprint':fp,'boundaries':bounds},ensure_ascii=False,indent=2)+'\n');break
     except Exception:
      if attempt==2:raise
      await asyncio.sleep(1+attempt)
  d=json.loads(meta.read_text());raw=np.frombuffer(ff('-i',path,'-ac',1,'-ar',SR,'-f','f32le','-'),dtype='<f4').copy();peak=float(np.max(np.abs(raw)));ids=np.flatnonzero(np.abs(raw)>max(.0025,peak*.008));assert len(ids)
  trim=max(0,int(ids[0])-3840);end=min(len(raw),int(ids[-1])+4320);a=raw[trim:end]
  active=a[np.abs(a)>peak*.03];rms=float(np.sqrt(np.mean(active**2)));a*=min(.10/max(.001,rms),.70/max(.001,float(np.max(np.abs(a)))))*10**(spec['db']/20)
  print(f'OK {i:02}.{j+1} {len(a)/SR:.2f}s {rid}',flush=True)
  return {'i':i,'j':j,'audio':a,'trim_start_s':trim/SR,'meta':d,'file':str(path.relative_to(P)),'spec':spec}
def write_mp3(a,path):
 if path.exists():path.unlink()  # Preserve hard-linked historical audio if run in the cloud workspace.
 proc=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','libmp3lame','-b:a','160k',str(path)],input=a.astype('<f4').tobytes(),check=True)
async def main():
 results=await asyncio.gather(*(synth(i,j,p) for i,u in enumerate(PLAN) for j,p in enumerate(u['parts'])))
 chunks=[np.zeros(round(.15*SR),dtype=np.float32)];cursor=.15;units=[];phrases=[]
 for i,p in enumerate(PLAN):
  items=sorted((x for x in results if x['i']==i),key=lambda x:x['j']);unitstart=cursor;unitparts=[];partmeta=[]
  for x in items:
   spec=x['spec'];end=cursor+len(x['audio'])/SR
   row={'unit_id':UNITS[i]['id'],'phrase_id':f'u{i:02}_p{x["j"]+1:02}','speaker_id':UNITS[i]['speaker_id'],'text':spec['text'],'start_s':round(cursor,6),'end_s':round(end,6),'source':x['file'],'trim_start_s':x['trim_start_s'],'voice':VOICE[UNITS[i]['speaker_id']],'rate':spec['rate'],'pitch':spec['pitch'],'gain_db':spec['db'],'pause_after_s':spec['pause_after_s'],'boundaries':x['meta']['boundaries']};phrases.append(row);partmeta.append({k:v for k,v in row.items() if k!='boundaries'})
   chunks.append(x['audio']);unitparts.append(x['audio']);pause=np.zeros(round(spec['pause_after_s']*SR),dtype=np.float32);chunks.append(pause);unitparts.append(pause);cursor=end+len(pause)/SR
  src=P/'audio/source'/f'u{i:02}_{UNITS[i]["speaker_id"]}.mp3';write_mp3(np.concatenate(unitparts),src)
  units.append({**UNITS[i],'source':str(src.relative_to(P)),'start_s':round(unitstart,6),'end_s':round(cursor,6),'performance_direction':p['direction'],'parts':partmeta,'pause_after_s':p['pause_after_s']});src.with_suffix('.json').write_text(json.dumps(units[-1],ensure_ascii=False,indent=2)+'\n')
  pause=np.zeros(round(p['pause_after_s']*SR),dtype=np.float32);chunks.append(pause);cursor+=len(pause)/SR
 duration=math.ceil((cursor+1.3)*25)/25;chunks.append(np.zeros(round((duration-cursor)*SR),dtype=np.float32));mix=np.concatenate(chunks);assert np.max(np.abs(mix))<1;write_mp3(mix,P/'audio/dialogue.mp3')
 timeline={'version':'full_v001','status':'generated_for_user_review','duration_s':duration,'fps':25,'voices':VOICE,'emotion_style_api':False,'time_stretch':False,'units':units,'phrases':phrases};(P/'audio/timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2)+'\n');(P/'performance_plan.json').write_text(json.dumps({'plan':PLAN,'capability':'rate/pitch/volume and pauses, no dedicated emotion style API','approval':'user listening pending'},ensure_ascii=False,indent=2)+'\n');print('COMPLETE',duration,'seconds',len(phrases),'phrases',flush=True)
asyncio.run(main())
