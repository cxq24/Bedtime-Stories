from pathlib import Path
import json,asyncio,os,re,hashlib,subprocess,math
import numpy as np
import edge_tts
import edge_tts.communicate as communicate
P=Path(__file__).resolve().parents[1];SR=48000
SCRIPT=json.loads((P/'production_script.json').read_text());UNITS=SCRIPT['units']
VOICE={'narrator':'zh-CN-XiaoxiaoNeural','pipi':'zh-CN-YunxiaNeural','lili':'zh-CN-XiaoyiNeural','grandfather_frog':'zh-CN-YunyangNeural','tadpole':'zh-TW-HsiaoChenNeural'}
if os.environ.get('SSL_CERT_FILE'):communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
proxy=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy');sem=asyncio.Semaphore(3)
def ff(*args):return subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error',*map(str,args)])
def chars(s):return ''.join(re.findall('[\u4e00-\u9fff]',s))
def splitparts(text):return re.findall(r'[^，。！？；…]+[，。！？；…]*',text)
def plan(u):
 sid=u['speaker_id'];ref=u.get('source_utterance_id','opening');rate='-12%';pitch='-2Hz';db=0;direction='温暖自然地讲述，按情节转折留停顿'
 if sid=='pipi':rate='-16%';pitch='+0Hz';direction='好奇提问，关切而不催促'
 if sid=='lili':rate='-15%';pitch='+2Hz';direction='认真关心小伙伴，收尾轻柔好奇'
 if sid=='grandfather_frog':rate='-14%';pitch='-12Hz';direction='耐心平稳的长者，解释像陪伴，不是念知识点'
 if sid=='tadpole':rate='-13%';pitch='+6Hz';direction='起初担心，逐渐好奇，再小心确认成功'
 if ref=='wmw002_u001':rate='-5%';pitch='+8Hz';direction='急着叫朋友来，担心但不尖叫'
 if ref in ['wmw002_u007','wmw002_u013','wmw002_u018']:rate='-15%';pitch='+3Hz';direction='疑惑与不安，语气有犹豫，给对方回应时间'
 if ref=='wmw002_u017':rate='-7%';pitch='+4Hz';direction='发现新变化的小小惊喜，不夸张喊叫'
 if ref in ['wmw002_u025','wmw002_u029','wmw002_u031']:rate='-15%';pitch='+7Hz';direction='从小心求证到期待明天，带轻柔喜悦'
 if ref=='wmw002_u026':rate='-17%';pitch='-10Hz';direction='轻轻肯定，给孩子放心的感觉'
 if ref=='wmw002_u020':rate='-8%';pitch='-1Hz';direction='轻微受挫的动作，清楚而不紧张'
 if ref in ['wmw002_u027','wmw002_u028','wmw002_u030','wmw002_u031']:db=-.7;direction+='；收尾放松，像夕阳下轻声聊天'
 texts=splitparts(u['text']);parts=[]
 for i,t in enumerate(texts):
  pause=.18 if t.endswith('，') else .28
  if '…' in t:pause=.42
  parts.append({'text':t,'rate':rate,'pitch':pitch,'db':db,'pause_after_s':pause if i+1<len(texts) else 0})
 return {'unit':u,'direction':direction,'parts':parts,'pause_after_s':.65 if sid!='narrator' else .40}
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
