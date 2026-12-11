from pathlib import Path
import json,asyncio,os,re,subprocess,hashlib,math
import numpy as np
import edge_tts
import edge_tts.communicate as communicate
P=Path(__file__).resolve().parents[1];SR=48000
PLAN=json.loads((P/'performance_plan.json').read_text())['plan'];UNITS=[x['unit'] for x in PLAN]
VOICE={'narrator':'zh-CN-XiaoxiaoNeural','pipi':'zh-CN-YunxiaNeural','young_fox':'zh-CN-YunxiNeural','young_otter':'en-US-AndrewMultilingualNeural','young_turtle':'zh-TW-YunJheNeural','goat_teacher':'zh-CN-YunjianNeural'}
if os.environ.get('SSL_CERT_FILE'):communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
PROXY=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy');SEM=asyncio.Semaphore(2)
def ff(*args):return subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error',*map(str,args)])
async def synth(i,j,spec):
 rid=UNITS[i]['speaker_id'];cfg={'voice':VOICE[rid],'rate':spec['rate'],'pitch':spec['pitch'],'volume':'+0%'};text=spec['text']
 path=P/'audio/phrases'/f'u{i:02}_p{j+1:02}.mp3';meta=path.with_suffix('.json')
 cached=path.exists() and meta.exists()
 if cached:
  old=json.loads(meta.read_text());cached=old.get('text')==text and old.get('voice')==cfg['voice'] and old.get('rate')==cfg['rate'] and old.get('pitch')==cfg['pitch']
 if not cached:
  async with SEM:
   for attempt in range(4):
    try:
     stream=edge_tts.Communicate(text,**cfg,proxy=PROXY,boundary='WordBoundary',connect_timeout=15,receive_timeout=60);bounds=[]
     with path.with_suffix('.partial').open('wb') as f:
      async for m in stream.stream():
       if m['type']=='audio':f.write(m['data'])
       else:bounds.append(m)
     path.with_suffix('.partial').replace(path)
     meta.write_text(json.dumps({'text':text,**cfg,'boundaries':bounds},ensure_ascii=False,indent=2)+'\n')
     break
    except Exception:
     if attempt==3:raise
     await asyncio.sleep(5+attempt*5)
 raw=np.frombuffer(ff('-i',path,'-ac',1,'-ar',SR,'-f','f32le','-'),dtype='<f4').copy();peak=float(np.max(np.abs(raw)));ids=np.flatnonzero(np.abs(raw)>max(.0025,peak*.008));assert len(ids),(path,text)
 trim=max(0,int(ids[0])-3840);end=min(len(raw),int(ids[-1])+4320);a=raw[trim:end]
 active=a[np.abs(a)>peak*.03];rms=float(np.sqrt(np.mean(active**2)));a*=min(.10/max(.001,rms),.70/max(.001,float(np.max(np.abs(a)))))
 print(f'OK {i:02}.{j+1} {len(a)/SR:.2f}s {rid}',flush=True)
 return {'i':i,'j':j,'audio':a,'trim_start_s':trim/SR,'meta':json.loads(meta.read_text()),'file':str(path.relative_to(P)),'spec':spec}
def write_mp3(a,path):
 if path.exists():path.unlink()
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','libmp3lame','-b:a','160k',str(path)],input=a.astype('<f4').tobytes(),check=True)
async def main():
 tasks=[synth(i,j,s) for i,p in enumerate(PLAN) for j,s in enumerate(p['parts'])]
 results=await asyncio.gather(*tasks)
 chunks=[np.zeros(round(.15*SR),dtype=np.float32)];cursor=.15;units=[];phrases=[]
 for i,p in enumerate(PLAN):
  items=sorted((x for x in results if x['i']==i),key=lambda x:x['j']);start=cursor;parts=[]
  for x in items:
   spec=x['spec'];end=cursor+len(x['audio'])/SR
   row={'unit_id':UNITS[i]['id'],'phrase_id':f'u{i:02}_p{x["j"]+1:02}','speaker_id':UNITS[i]['speaker_id'],'text':spec['text'],'start_s':round(cursor,6),'end_s':round(end,6),'source':x['file'],'trim_start_s':x['trim_start_s'],'voice':VOICE[UNITS[i]['speaker_id']],'rate':spec['rate'],'pitch':spec['pitch'],'gain_db':spec['db'],'pause_after_s':spec['pause_after_s'],'boundaries':x['meta']['boundaries']};phrases.append(row);parts.append({k:v for k,v in row.items() if k!='boundaries'})
   chunks.extend([x['audio'],np.zeros(round(spec['pause_after_s']*SR),dtype=np.float32)]);cursor=end+spec['pause_after_s'];
  unit={'unit':UNITS[i],'source':None,'start_s':round(start,6),'end_s':round(cursor,6),'performance_direction':p['direction'],'parts':parts,'pause_after_s':p['pause_after_s']};units.append(unit);chunks.append(np.zeros(round(p['pause_after_s']*SR),dtype=np.float32));cursor+=p['pause_after_s']
 duration=math.ceil((cursor+1.1)*25)/25;chunks.append(np.zeros(round((duration-cursor)*SR),dtype=np.float32));mix=np.concatenate(chunks);assert np.max(np.abs(mix))<1;write_mp3(mix,P/'audio/dialogue.mp3')
 timeline={'version':'v001','status':'generated_for_user_review','duration_s':duration,'fps':25,'voices':VOICE,'emotion_style_api':False,'time_stretch':False,'units':units,'phrases':phrases};(P/'audio/timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2)+'\n')
 print('COMPLETE',duration,'seconds',len(phrases),'phrases',flush=True)
asyncio.run(main())
