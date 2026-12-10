from pathlib import Path
import asyncio, json, os, subprocess, math
import numpy as np
import edge_tts
import edge_tts.communicate as communicate
P=Path(__file__).resolve().parents[1]; SR=48000
PLAN=json.loads((P/'performance_plan.json').read_text())['plan']
# Only the narrator's three length adjectives are corrected. Canonical script text stays unchanged.
OVERRIDES={
 'u19_p01': {'canonical_text':'皮皮捡起脚边几根长草，','tts_input_text':'皮皮捡起脚边几根常草，','target':'长=cháng，描述草茎长度'},
 'u21_p01': {'canonical_text':'不够长。','tts_input_text':'不够常。','target':'长=cháng，表示长度不足'},
 'u22_p01': {'canonical_text':'皮皮又选了一根更长的。','tts_input_text':'皮皮又选了一根更常的。','target':'长=cháng，比较草茎长度'}
}
if os.environ.get('SSL_CERT_FILE'): communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
PROXY=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
def ff(*args): return subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error',*map(str,args)])
async def one(pid,entry,unit_index,part_index,spec):
 cfg={'voice':'zh-CN-XiaoxiaoNeural','rate':spec['rate'],'pitch':spec['pitch'],'volume':'+0%'}
 mp3=P/'audio/phrases'/f'{pid}.mp3'; meta=mp3.with_suffix('.json'); bounds=[]
 com=edge_tts.Communicate(entry['tts_input_text'],**cfg,proxy=PROXY,boundary='WordBoundary',connect_timeout=15,receive_timeout=60)
 with mp3.with_suffix('.partial').open('wb') as f:
  async for m in com.stream():
   if m['type']=='audio': f.write(m['data'])
   else: bounds.append(m)
 mp3.with_suffix('.partial').replace(mp3)
 meta.write_text(json.dumps({'text':entry['canonical_text'],'tts_input_text':entry['tts_input_text'],**cfg,'boundaries':bounds},ensure_ascii=False,indent=2)+'\n')
 return pid
async def main():
 old=json.loads((P/'audio/timeline.json').read_text())
 old_by={x['phrase_id']:x for x in old['phrases']}
 specs={}
 for i,u in enumerate(PLAN):
  for j,s in enumerate(u['parts']): specs[f'u{i:02}_p{j+1:02}']=(i,j,u,s)
 for pid,e in OVERRIDES.items():
  oldrow=old_by[pid]; i=next(k for k,u in enumerate(PLAN) if oldrow['unit_id']==u['unit']['id']);j=next(k for k,s in enumerate(PLAN[i]['parts']) if s['text']==e['canonical_text'])
  await one(pid,e,i,j,PLAN[i]['parts'][j])
 # Rebuild from phrase caches; non-target MP3s remain byte-identical to v001.
 chunks=[np.zeros(round(.15*SR),dtype=np.float32)]; cursor=.15; units=[]; phrases=[]
 for i,p in enumerate(PLAN):
  u=p['unit']; start=cursor; parts=[]
  for j,spec in enumerate(p['parts']):
   pid=f'u{i:02}_p{j+1:02}'; mp3=P/'audio/phrases'/f'{pid}.mp3'; meta=json.loads(mp3.with_suffix('.json').read_text())
   raw=np.frombuffer(ff('-i',mp3,'-ac',1,'-ar',SR,'-f','f32le','-'),dtype='<f4').copy(); peak=float(np.max(np.abs(raw))); ids=np.flatnonzero(np.abs(raw)>max(.0025,peak*.008)); assert len(ids),(pid,spec['text'])
   trim=max(0,int(ids[0])-3840); end=min(len(raw),int(ids[-1])+4320); a=raw[trim:end]
   active=a[np.abs(a)>peak*.03]; rms=float(np.sqrt(np.mean(active**2))); a*=min(.10/max(.001,rms),.70/max(.001,float(np.max(np.abs(a)))))
   tts_text=OVERRIDES.get(pid,{}).get('tts_input_text',spec['text'])
   finish=cursor+len(a)/SR
   row={'unit_id':u['id'],'phrase_id':pid,'speaker_id':u['speaker_id'],'text':spec['text'],'start_s':round(cursor,6),'end_s':round(finish,6),'source':f'audio/phrases/{pid}.mp3','trim_start_s':trim/SR,'voice':old['voices'][u['speaker_id']],'rate':spec['rate'],'pitch':spec['pitch'],'gain_db':spec['db'],'pause_after_s':spec['pause_after_s'],'boundaries':meta['boundaries']}
   if tts_text!=spec['text']: row['tts_input_text']=tts_text
   phrases.append(row); parts.append({k:v for k,v in row.items() if k!='boundaries'})
   chunks.extend([a,np.zeros(round(spec['pause_after_s']*SR),dtype=np.float32)]);cursor=finish+spec['pause_after_s']
  units.append({'unit':u,'source':None,'start_s':round(start,6),'end_s':round(cursor,6),'performance_direction':p['direction'],'parts':parts,'pause_after_s':p['pause_after_s']})
  chunks.append(np.zeros(round(p['pause_after_s']*SR),dtype=np.float32));cursor+=p['pause_after_s']
 duration=math.ceil((cursor+1.1)*25)/25; chunks.append(np.zeros(round((duration-cursor)*SR),dtype=np.float32));mix=np.concatenate(chunks);assert np.max(np.abs(mix))<1
 dest=P/'audio/dialogue.mp3';dest.unlink(missing_ok=True)
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','libmp3lame','-b:a','160k',str(dest)],input=mix.astype('<f4').tobytes(),check=True)
 timeline={'version':'v002','status':'generated_for_user_review_polyphone_corrections','duration_s':duration,'fps':25,'voices':old['voices'],'emotion_style_api':False,'time_stretch':False,'units':units,'phrases':phrases}
 (P/'audio/timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2)+'\n')
 print('CORRECTED',len(OVERRIDES),'phrases; unchanged',len(phrases)-len(OVERRIDES),'duration',duration,flush=True)
asyncio.run(main())
