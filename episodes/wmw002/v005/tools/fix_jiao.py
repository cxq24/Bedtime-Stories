from pathlib import Path
import asyncio,json,os,subprocess,math,hashlib,copy
import numpy as np
import edge_tts,edge_tts.communicate as communicate
P=Path(__file__).resolve().parents[1];OLD=next(q for q in [P.parent/'v001',Path('/workspace/work/wmw002_full_v001/project')] if (q/'audio/timeline.json').exists());SR=48000
if os.environ.get('SSL_CERT_FILE'):communicate._SSL_CTX.load_verify_locations(cafile=os.environ['SSL_CERT_FILE'])
proxy=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
def ff(*args):return subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error',*map(str,args)])
def decode(p):return np.frombuffer(ff('-i',p,'-ac',1,'-ar',SR,'-f','f32le','-'),dtype='<f4').copy()
def write_mp3(a,path):
 if path.exists():path.unlink()  # Do not modify a hard-linked historical version.
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','libmp3lame','-b:a','160k',str(path)],input=a.astype('<f4').tobytes(),check=True)
async def main():
 t=json.loads((OLD/'audio/timeline.json').read_text());new=copy.deepcopy(t);old=next(p for p in t['phrases'] if p['text']=='我睡了一觉，');target=P/old['source'];canonical=old['text'];tts_input='我睡了一叫，';cfg={'voice':old['voice'],'rate':old['rate'],'pitch':old['pitch'],'volume':'+0%'};bounds=[];temp=target.with_suffix('.corrected.partial')
 stream=edge_tts.Communicate(tts_input,**cfg,proxy=proxy,boundary='WordBoundary',connect_timeout=15,receive_timeout=50)
 with temp.open('wb') as f:
  async for part in stream.stream():
   if part['type']=='audio':f.write(part['data'])
   else:bounds.append(part)
 assert temp.stat().st_size>0
 if target.exists():target.unlink()
 temp.replace(target)
 raw=decode(target);peak=float(np.max(np.abs(raw)));ids=np.flatnonzero(np.abs(raw)>max(.0025,peak*.008));assert len(ids)>0;trim=max(0,int(ids[0])-3840);end=min(len(raw),int(ids[-1])+4320);a=raw[trim:end];active=a[np.abs(a)>peak*.03];rms=float(np.sqrt(np.mean(active**2)));a*=min(.10/max(.001,rms),.70/max(.001,float(np.max(np.abs(a)))))*10**(old['gain_db']/20)
 fp=hashlib.sha256(json.dumps({'text':tts_input,**cfg},ensure_ascii=False,sort_keys=True).encode()).hexdigest();meta={'text':canonical,'tts_input_text':tts_input,**cfg,'fingerprint':fp,'boundaries':bounds,'pronunciation_override':{'觉':'jiào','synthesis_only_homophone':'叫','reason':'User reported jué in 睡了一觉; force unambiguous jiào without changing canonical script or subtitles'}};target.with_suffix('.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
 assert any('叫' in b.get('text','') for b in bounds)
 old_count=round((old['end_s']-old['start_s'])*SR);delta=(len(a)-old_count)/SR
 for p in new['phrases']:
  if p['phrase_id']==old['phrase_id']:
   p.update(end_s=round(p['start_s']+len(a)/SR,6),trim_start_s=trim/SR,boundaries=bounds,tts_input_text=tts_input,pronunciation_override={'觉':'jiào','tts_character':'叫'})
  elif p['start_s']>=old['end_s']-.00001:p['start_s']=round(p['start_s']+delta,6);p['end_s']=round(p['end_s']+delta,6)
 for u in new['units']:
  if u['id']==old['unit_id']:u['end_s']=round(u['end_s']+delta,6)
  elif u['start_s']>old['start_s']:u['start_s']=round(u['start_s']+delta,6);u['end_s']=round(u['end_s']+delta,6)
  u['parts']=[{k:v for k,v in p.items() if k!='boundaries'} for p in new['phrases'] if p['unit_id']==u['id']]
  (P/u['source']).with_suffix('.json').write_text(json.dumps(u,ensure_ascii=False,indent=2)+'\n')
 old_mix=decode(OLD/'audio/dialogue.mp3')[:round(t['duration_s']*SR)];lo=round(old['start_s']*SR);hi=lo+old_count;mix=np.concatenate([old_mix[:lo],a,old_mix[hi:]]);duration=math.ceil(len(mix)/SR*25)/25;mix=np.pad(mix,(0,round(duration*SR)-len(mix)));write_mp3(mix,P/'audio/dialogue.mp3')
 old_u=next(u for u in t['units'] if u['id']==old['unit_id']);unit=decode(OLD/old_u['source']);ul=round((old['start_s']-old_u['start_s'])*SR);unit=np.concatenate([unit[:ul],a,unit[ul+old_count:]]);write_mp3(unit,P/old_u['source'])
 (P/'audio/corrections').mkdir(exist_ok=True);write_mp3(a,P/'audio/corrections/睡了一觉_jiào.mp3')
 new.update(version='full_v002',duration_s=duration,correction={'phrase_id':old['phrase_id'],'canonical_text':canonical,'target_pronunciation':'jiào','tts_input_text':tts_input,'voice_unchanged':True,'delta_s':delta,'method':'single_phrase_resynthesis_and_sample_aligned_splice; no_time_stretch','old_duration_s':t['duration_s']});(P/'audio/timeline.json').write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n')
 report={'status':'tts_pronunciation_locked_technical_pending','target_text':canonical,'target_pinyin':'wǒ shuì le yí jiào','tts_input_text':tts_input,'canonical_script_and_subtitles_preserved':True,'voice':cfg['voice'],'word_boundaries_include_unambiguous_jiao_character':True,'old_phrase_s':old_count/SR,'new_phrase_s':len(a)/SR,'delta_s':delta,'duration_s':duration,'new_frames':round(duration*25),'unchanged_other_phrase_files':all((P/p['source']).read_bytes()==(OLD/p['source']).read_bytes() for p in t['phrases'] if p['phrase_id']!=old['phrase_id']),'full_human_listening':'not_certified'}
 assert report['unchanged_other_phrase_files'];(P/'checks/pronunciation_fix.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False))
asyncio.run(main())
