from pathlib import Path
import json,asyncio,os,re,hashlib,subprocess,math
import numpy as np
import edge_tts
import edge_tts.communicate as communicate
P=Path(__file__).resolve().parents[1];R=P.parent;SR=48000
old=json.loads((P/'audio/previous_timeline.json').read_text());original=old['units']
# Directions are production intentions, not a claim that Edge exposes emotional-style control.
PLAN=[
 {'speaker':'narrator','direction':'温暖地提出问题，鸟蛋后稍停，让观众先看见场景','pause_after':.35,'parts':[('鸟蛋，能拿吗？','-8%','-2Hz',0,0)]},
 {'speaker':'young_fox','direction':'先自信地强调只拿一颗，后半句带一点为自己辩解的口气','pause_after':.50,'parts':[('我只拿一颗。','-14%','+2Hz',.24,0),('又不全拿走。','-12%','+0Hz',0,-.2)]},
 {'speaker':'narrator','direction':'轻声带入场景，芦苇边后自然停顿，像讲述刚发生的事','pause_after':.50,'parts':[('皮皮刚走到芦苇边，就听见了这句话。','-12%','-2Hz',0,-.2)]},
 {'speaker':'pipi','direction':'好奇地问，不是责备；问完给对方思考和回应的时间','pause_after':.65,'parts':[('你拿它做什么？','-16%','+2Hz',0,0)]},
 {'speaker':'young_fox','direction':'想象床头摆蛋时有小小得意，后半句像主动展示发现','pause_after':.45,'parts':[('放在床头呀。','-16%','+2Hz',.40,0),('你看，上面还有小花纹。','-12%','+3Hz',0,.1)]},
 {'speaker':'redwing_mother','direction':'先短促制止，再带着担心解释；音量克制，不大喊','pause_after':.65,'parts':[('请别碰！','+0%','+4Hz',.40,.3),('那是我的蛋。','-14%','-2Hz',0,-.7)]},
 {'speaker':'pipi','direction':'认真但温和，强调轻轻拿也不可以带回去，不念成训话','pause_after':.50,'parts':[('轻轻拿，','-10%','+0Hz',.22,-.1),('也不能拿回家。','-15%','-2Hz',0,-.3)]},
 {'speaker':'narrator','direction':'轻轻接过话头，让栗栗的到来有一点呼吸空间','pause_after':.45,'parts':[('栗栗也走了过来。','-12%','-2Hz',0,-.2)]},
 {'speaker':'lili','direction':'前半句平稳解释，后半句带一点期待，像分享小鸟会出生的发现','pause_after':.65,'parts':[('现在是蛋，','-16%','+0Hz',.32,-.2),('以后会有小鸟从里面出来。','-14%','+3Hz',0,.1)]}
]
VOICE={'narrator':'zh-CN-XiaoxiaoNeural','young_fox':'zh-CN-YunxiNeural','pipi':'zh-CN-YunxiaNeural','redwing_mother':'en-US-AvaMultilingualNeural','lili':'zh-CN-XiaoyiNeural'}
if os.environ.get('SSL_CERT_FILE'):communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
proxy=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy');sem=asyncio.Semaphore(3)
def ff(*args):return subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error',*map(str,args)])
def decode(path):return np.frombuffer(ff('-i',path,'-ac',1,'-ar',SR,'-f','f32le','-'),dtype='<f4').copy()
def write_mp3(a,path):
 tmp=path.with_suffix('.f32');a.astype('<f4').tofile(tmp)
 ff('-y','-f','f32le','-ar',SR,'-ac',1,'-i',tmp,'-c:a','libmp3lame','-b:a','192k',path);tmp.unlink()
def chars(s):return ''.join(re.findall('[\u4e00-\u9fff]',s))
async def part(i,j,spec):
 text,rate,pitch,pause,db=spec;rid=PLAN[i]['speaker'];path=P/'audio/phrases'/f'u{i+1:02}_p{j+1:02}.mp3';meta=path.with_suffix('.json')
 cfg={'voice':VOICE[rid],'rate':rate,'pitch':pitch,'volume':'+0%'}
 fp=hashlib.sha256(json.dumps({'text':text,**cfg},ensure_ascii=False,sort_keys=True).encode()).hexdigest()
 async with sem:
  if not (path.exists() and path.stat().st_size and meta.exists() and json.loads(meta.read_text()).get('fingerprint')==fp):
   for attempt in range(3):
    try:
     stream=edge_tts.Communicate(text,**cfg,proxy=proxy,boundary='WordBoundary',connect_timeout=15,receive_timeout=45);bounds=[];tmp=path.with_suffix('.partial')
     with tmp.open('wb') as f:
      async for m in stream.stream():
       if m['type']=='audio':f.write(m['data'])
       else:bounds.append(m)
     if not tmp.stat().st_size:raise RuntimeError('empty TTS')
     tmp.replace(path);meta.write_text(json.dumps({'text':text,**cfg,'fingerprint':fp,'boundaries':bounds},ensure_ascii=False,indent=2)+'\n');break
    except Exception:
     if attempt==2:raise
     await asyncio.sleep(1+attempt)
  d=json.loads(meta.read_text());raw=decode(path);peak=float(np.max(np.abs(raw)));ids=np.flatnonzero(np.abs(raw)>max(.0025,peak*.008));assert len(ids)
  trim=max(0,int(ids[0])-3360);end=min(len(raw),int(ids[-1])+3840)
  a=raw[trim:end];a*=10**(db/20)
  print(f'OK u{i+1:02} p{j+1:02} {len(a)/SR:.2f}s {cfg}',flush=True)
  return {'i':i,'j':j,'audio':a,'trim':trim/SR,'meta':d,'pause_after':pause,'file':str(path.relative_to(P))}
async def main():
 assert all(chars(''.join(p[0] for p in plan['parts']))==chars(u['text']) for plan,u in zip(PLAN,original))
 results=await asyncio.gather(*(part(i,j,s) for i,p in enumerate(PLAN) for j,s in enumerate(p['parts'])))
 chunks=[np.zeros(round(.15*SR),dtype=np.float32)];cursor=.15;units=[]
 for i,plan in enumerate(PLAN):
  parts=sorted([x for x in results if x['i']==i],key=lambda x:x['j']);unit_parts=[];offset=0;bounds=[];performance=[]
  for q in parts:
   unit_parts.append(q['audio'])
   for b in q['meta']['boundaries']:
    if b['type']=='WordBoundary':bounds.append({**b,'offset':round((offset+b['offset']/1e7-q['trim'])*1e7)})
   performance.append({'source':q['file'],'synthesis_text':q['meta']['text'],'rate':q['meta']['rate'],'pitch':q['meta']['pitch'],'gain_db':plan['parts'][q['j']][4],'pause_after_s':q['pause_after']})
   unit_parts.append(np.zeros(round(q['pause_after']*SR),dtype=np.float32));offset+=len(q['audio'])/SR+q['pause_after']
  a=np.concatenate(unit_parts);active=a[np.abs(a)>np.max(np.abs(a))*.03];rms=float(np.sqrt(np.mean(active**2)));a*=min(.105/rms,.72/float(np.max(np.abs(a))))
  name=f"{plan['speaker']}_u{i+1:02}.mp3";source=P/'audio/source'/name;write_mp3(a,source)
  source.with_suffix('.json').write_text(json.dumps({'text':original[i]['text'],'voice':VOICE[plan['speaker']],'boundaries':bounds,'parts':performance,'performance_target':plan['direction'],'emotion_style_api':False},ensure_ascii=False,indent=2)+'\n')
  units.append({**original[i],'source':'audio/source/'+name,'start_s':round(cursor,5),'end_s':round(cursor+len(a)/SR,5),'performance_direction':plan['direction'],'parts':performance,'pause_after_s':plan['pause_after']})
  chunks.extend([a,np.zeros(round(plan['pause_after']*SR),dtype=np.float32)]);cursor+=len(a)/SR+plan['pause_after']
 duration=math.ceil(cursor*25)/25;chunks.append(np.zeros(round((duration-cursor)*SR),dtype=np.float32))
 mix=np.concatenate(chunks);assert np.max(np.abs(mix))<1
 tmp=P/'audio/mix.f32';mix.astype('<f4').tofile(tmp)
 ff('-y','-f','f32le','-ar',SR,'-ac',1,'-i',tmp,'-af','highpass=f=65,equalizer=f=3200:t=q:w=0.8:g=-2','-c:a','libmp3lame','-b:a','192k',P/'audio/dialogue.mp3');tmp.unlink()
 timeline={'status':'performance_pacing_comparison_pending_user_listening','version':'v002','duration_s':duration,'opening_actual_s':units[1]['start_s'],'units':units,'emotion_style_api':False,'note':'同一基础声源重新合成，调整分句语调参数与停顿；不是整体拉慢，不宣称情绪听感已经合格。'}
 (P/'audio/timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2)+'\n')
 (P/'performance_plan.json').write_text(json.dumps({'plan':PLAN,'capability':'Edge TTS supports rate/pitch/volume, not dedicated emotional styles. Directions are artistic targets for review.','old_duration_s':24,'new_duration_s':duration},ensure_ascii=False,indent=2)+'\n')
 print('COMPLETE',duration,'opening',units[1]['start_s'],flush=True)
asyncio.run(main())
