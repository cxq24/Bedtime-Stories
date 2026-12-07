from pathlib import Path
import json,asyncio,os,re,hashlib,subprocess,math
import numpy as np
import edge_tts
import edge_tts.communicate as communicate
P=Path(__file__).resolve().parents[1];SR=48000
SCRIPT=json.loads((P/'production_script.json').read_text());UNITS=SCRIPT['units']
VOICE={'narrator':'zh-CN-XiaoxiaoNeural','young_fox':'zh-CN-YunxiNeural','pipi':'zh-CN-YunxiaNeural','redwing_mother':'en-US-AvaMultilingualNeural','lili':'zh-CN-XiaoyiNeural'}
if os.environ.get('SSL_CERT_FILE'):communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
proxy=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy');sem=asyncio.Semaphore(3)
def ff(*args):return subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error',*map(str,args)])
def chars(s):return ''.join(re.findall('[\u4e00-\u9fff]',s))
def splitparts(text):return re.findall(r'[^，。！？；…]+[，。！？；…]*',text)
def plan(u):
 sid=u['speaker_id'];ref=u.get('source_utterance_id','opening');rate='-12%' if sid=='narrator' else '-14%';pitch='-2Hz' if sid=='narrator' else '+0Hz';db=0;direction='温暖自然讲述，按动作和句意留停顿' if sid=='narrator' else '自然对白，听到对方再回应'
 if sid=='pipi':direction='好奇或温和解释，认真但不训话';rate='-16%'
 if sid=='lili':direction='轻柔解释，带期待，像分享发现';rate='-15%';pitch='+2Hz'
 if sid=='redwing_mother':direction='先担心制止，后平静回应，不尖叫';rate='-14%';pitch='-2Hz'
 if ref in ['wmw001_u009','wmw001_u011']:rate='-6%';pitch='+0Hz';direction='事件转折略紧凑，动作清楚，不渲染惊吓'
 if ref=='wmw001_u010':rate='+0%';pitch='+5Hz';direction='突然惊讶、急着找帽子，短促而不喊叫'
 if ref=='wmw001_u012':rate='-14%';pitch='+2Hz';direction='松一口气，庆幸帽子没掉进水里'
 if ref in ['wmw001_u015','wmw001_u018','wmw001_u020']:rate='-15%';pitch='-1Hz';direction='珍惜妈妈做的帽子，转为犹豫思考，再好奇发问'
 if ref in ['wmw001_u022','wmw001_u023']:rate='-15%';pitch='-1Hz';direction='态度柔和下来，真诚请求或温和答应'
 if ref in ['wmw001_u025','wmw001_u026','wmw001_u027']:rate='-17%';pitch='-2Hz';db=-2;direction='小声、亲近地说，温暖收尾，不用尖细假声'
 parts=[]
 for i,t in enumerate(splitparts(u['text'])):
  prate,ppitch,pdb=rate,pitch,db
  if sid=='redwing_mother' and ref=='wmw001_u006' and i==0:prate='+0%';ppitch='+4Hz';pdb=.2
  if sid=='young_fox' and ref in ['wmw001_u001','wmw001_u004']:ppitch='+2Hz';direction='有点得意地解释自己的打算，不是恶意'
  pause=.18 if t.endswith('，') else .28
  if '…' in t:pause=.42
  parts.append({'text':t,'rate':prate,'pitch':ppitch,'db':pdb,'pause_after_s':pause if i+1<len(splitparts(u['text'])) else 0})
 return {'unit':u,'direction':direction,'parts':parts,'pause_after_s':.65 if sid!='narrator' else .4}
PLAN=[plan(u) for u in UNITS]
# Reuse exactly matching cached synthesis, never substitute another speaker.
CACHE=[]
for root in [Path('/workspace/work/westwind_bubbles_v004/project/audio/phrases')]:
 for p in root.glob('*.json'):
  d=json.loads(p.read_text());CACHE.append((d,p.with_suffix('.mp3'),p))
async def synth(i,j,spec):
 rid=UNITS[i]['speaker_id'];cfg={'voice':VOICE[rid],'rate':spec['rate'],'pitch':spec['pitch'],'volume':'+0%'};text=spec['text'];path=P/'audio/phrases'/f'u{i:02}_p{j+1:02}.mp3';meta=path.with_suffix('.json');fp=hashlib.sha256(json.dumps({'text':text,**cfg},ensure_ascii=False,sort_keys=True).encode()).hexdigest()
 async with sem:
  if not(path.exists() and meta.exists() and json.loads(meta.read_text()).get('fingerprint')==fp):
   cached=next(((a,b) for d,a,b in CACHE if d.get('text')==text and all(d.get(k)==v for k,v in cfg.items())),None)
   if cached:
    import shutil;shutil.copyfile(cached[0],path);d=json.loads(cached[1].read_text());d['fingerprint']=fp;meta.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
   else:
    for attempt in range(3):
     try:
      stream=edge_tts.Communicate(text,**cfg,proxy=proxy,boundary='WordBoundary',connect_timeout=15,receive_timeout=50);bounds=[];tmp=path.with_suffix('.partial')
      with tmp.open('wb') as f:
       async for m in stream.stream():
        if m['type']=='audio':f.write(m['data'])
        else:bounds.append(m)
      assert tmp.stat().st_size>0;tmp.replace(path);meta.write_text(json.dumps({'text':text,**cfg,'fingerprint':fp,'boundaries':bounds},ensure_ascii=False,indent=2)+'\n');break
     except Exception:
      if attempt==2:raise
      await asyncio.sleep(1+attempt)
  d=json.loads(meta.read_text());raw=np.frombuffer(ff('-i',path,'-ac',1,'-ar',SR,'-f','f32le','-'),dtype='<f4').copy();peak=float(np.max(np.abs(raw)));ids=np.flatnonzero(np.abs(raw)>max(.0025,peak*.008));assert len(ids)
  trim=max(0,int(ids[0])-3840);end=min(len(raw),int(ids[-1])+4320);a=raw[trim:end]
  active=a[np.abs(a)>peak*.03];rms=float(np.sqrt(np.mean(active**2)));a*=min(.10/max(.001,rms),.70/max(.001,float(np.max(np.abs(a)))))*10**(spec['db']/20)
  print(f'OK {i:02}.{j+1} {len(a)/SR:.2f}s {rid}',flush=True)
  return {'i':i,'j':j,'audio':a,'trim_start_s':trim/SR,'meta':d,'file':str(path.relative_to(P)),'spec':spec}
def write_mp3(a,path):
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
