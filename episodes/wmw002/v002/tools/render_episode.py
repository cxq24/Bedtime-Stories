from pathlib import Path
import json,math,hashlib,subprocess,functools,argparse
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
P=Path(__file__).resolve().parents[1];W,H=1080,1920;FPS=25
F=next((q for q in [P.parents[2]/'episodes/fable001/v001/fonts',Path('/workspace/Bedtime-Stories/episodes/fable001/v001/fonts')] if q.exists()),Path('/workspace/Bedtime-Stories/episodes/fable001/v001/fonts'));CJK=F/'NotoSansCJKsc-Regular.otf';LATIN=F/'NotoSans-Regular.ttf'
if not CJK.exists():CJK=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
if not LATIN.exists():LATIN=Path('/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf')
FC=ImageFont.truetype(str(CJK),76);FP=ImageFont.truetype(str(LATIN),48)
T=json.loads((P/'audio/timeline.json').read_text());CUES=json.loads((P/'subtitles.ruby.json').read_text())['cues'];DURATION=T['duration_s'];CONT=json.loads((P/'continuity.json').read_text());SHOTS=[]
for i,s in enumerate(CONT['scenes']):
 s=dict(s)
 if i==0:start=0
 else:
  start=next(u['start_s'] for u in T['units'] if u['id']==s['start_source'])
 s['start_s']=round(start,6);s['image']='images/scene_'+s['id']+'.png';SHOTS.append(s)
for i,s in enumerate(SHOTS):s['end_s']=SHOTS[i+1]['start_s'] if i+1<len(SHOTS) else DURATION
BASE={s['id']:ImageOps.fit(Image.open(P/s['image']).convert('RGB'),(W,H),method=Image.Resampling.LANCZOS) for s in SHOTS}
THOUGHT=Image.open(P/'images/thought_yesterday.png').convert('RGB').crop((160,160,1094,1094));THOUGHT_UNIT=next(u for u in T['units'] if u.get('source_utterance_id')=='wmw002_u004');MEMORY_PHRASE=next(p for p in T['phrases'] if p['unit_id']==THOUGHT_UNIT['id'] and p['text'].startswith('昨天'));THOUGHT_START=MEMORY_PHRASE['start_s'];THOUGHT_END=MEMORY_PHRASE['end_s']+.05
COLORS={'narrator':('#fff9f0','#ad8f75'),'pipi':('#fafff7','#7d9a79'),'lili':('#f9fff6','#809779'),'grandfather_frog':('#fbfff2','#80916b'),'tadpole':('#fffaf4','#af947a')}
TIPS={s['id']:{'pipi':(330,1040),'lili':(510,990),'grandfather_frog':(820,975),'tadpole':(585,1500)} for s in SHOTS}
TIPS['E']['tadpole']=(500,1490)
TIPS['G']['tadpole']=(380,1490)
TIPS['H']['tadpole']=(520,1490)
TIPS['J']['tadpole']=(520,1490)
TIPS['J']['pipi']=(230,1040)
TIPS['I']['pipi']=(230,980)
BOXES={}
def baseline_ink(draw,text,cx,baseline,font,color):
 b=font.getbbox(text,anchor='ls');x=cx-(b[2]-b[0])/2-b[0];draw.text((x,baseline),text,font=font,fill=color,anchor='ls');return [round(x+b[0],2),round(baseline+b[1],2),round(x+b[2],2),round(baseline+b[3],2)]
def cellwidth(t):return max(96,FP.getlength(t['pinyin'])+16,FC.getlength(t['hanzi'])+16) if t['pinyin'] else max(30,FC.getlength(t['hanzi']))
def bezier(a,b,c,n=30):return [((1-t)**2*a[0]+2*(1-t)*t*b[0]+t*t*c[0],(1-t)**2*a[1]+2*(1-t)*t*b[1]+t*t*c[1]) for t in [i/n for i in range(n+1)]]
def scene_index(t):
 return max(i for i,s in enumerate(SHOTS) if t>=max(0,s['start_s']-(.16 if i else 0)))
@functools.lru_cache(maxsize=15)
def bubble(idx,scene):
 cue=CUES[idx];rid=cue['speaker_id'];rows=len(cue['lines']);height=46+rows*158;x,w=90,900;bottom=886;y=235 if rid=='narrator' else bottom-height
 layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer);fill,border=COLORS[rid];tip=None
 if rid!='narrator':
  assert rid in TIPS[scene],(cue['id'],rid,scene);tip=TIPS[scene][rid]
  base=max(130,min(950,tip[0]))
  if rid=='tadpole':points=bezier((600,bottom),(620,1270),tip)+list(reversed(bezier((612,bottom),(632,1270),tip)))
  else:points=[(base-17,bottom),(base+17,bottom),tip]
  d.polygon(points,fill=fill);d.line(points+[points[0]],fill=border,width=4)
 d.rounded_rectangle((x,y,x+w,y+height),radius=34,fill=fill,outline=border,width=4);bounds=[]
 for ri,row in enumerate(cue['lines']):
  widths=[cellwidth(t) for t in row];width=sum(widths);assert width<=850;cx=x+w/2-width/2;top=y+25+ri*158
  for tok,cw in zip(row,widths):
   if tok['pinyin']:bounds.append(baseline_ink(d,tok['pinyin'],cx+cw/2,top+40,FP,'#76826e'))
   bounds.append(baseline_ink(d,tok['hanzi'],cx+cw/2,top+124,FC,'#3e453b'));cx+=cw
 for b in bounds:assert x+10<=b[0]<b[2]<=x+w-10 and y<=b[1]<b[3]<y+height,(cue['id'],b)
 BOXES[cue['id']]={'rect':[x,y,x+w,y+height],'scene':scene,'speaker_id':rid,'tail_tip':tip,'text_bounds':bounds,'alignment':'shared_typographic_baselines','row_baselines':[{'pinyin':y+25+i*158+40,'hanzi':y+25+i*158+124} for i in range(rows)]}
 return layer
@functools.lru_cache(maxsize=1)
def thought():
 layer=Image.new('RGBA',(W,H));x,y,w,h=520,60,480,440;mask=Image.new('L',(w,h));d=ImageDraw.Draw(mask);d.rounded_rectangle((32,30,w-30,h-30),radius=80,fill=255)
 for box in [(0,105,145,270),(45,0,220,145),(180,0,360,135),(325,35,480,210),(330,210,480,400),(175,300,375,440),(25,270,210,430)]:d.ellipse(box,fill=255)
 layer.paste(Image.new('RGBA',(w,h),'#cbb49b'),(x,y),mask.filter(ImageFilter.MaxFilter(9)));inside=Image.new('RGBA',(w,h),'#fffaf0');im=ImageOps.fit(THOUGHT,(350,350),method=Image.Resampling.LANCZOS);inner=Image.new('L',(350,350));ImageDraw.Draw(inner).rounded_rectangle((0,0,349,349),radius=55,fill=255);inside.paste(im,(65,42),inner);layer.paste(inside,(x,y),mask);d=ImageDraw.Draw(layer)
 for cx,cy,r in [(1035,565,19),(1045,750,15),(1035,955,12),(1020,1160,10),(985,1350,8),(860,1480,6),(675,1515,5)]:d.ellipse((cx-r,cy-r,cx+r,cy+r),fill='#fffaf0',outline='#cbb49b',width=3)
 return layer
def cue_at(t):return next((i for i,c in enumerate(CUES) if c['start_s']<=t<c['end_s']),None)
@functools.lru_cache(maxsize=12)
def still(scene,idx,imagined,clean):
 frame=BASE[scene].convert('RGBA')
 if imagined:frame=Image.alpha_composite(frame,thought())
 if idx is not None and not clean:frame=Image.alpha_composite(frame,bubble(idx,scene))
 return frame.convert('RGB')
def frame_at(t,clean=False):
 si=scene_index(t);s=SHOTS[si];scene=s['id'];idx=cue_at(t);imagined=THOUGHT_START<=t<THOUGHT_END;frame=still(scene,idx,imagined,clean)
 if si and s['start_s']-.16<=t<s['start_s']:
  frame=Image.blend(BASE[SHOTS[si-1]['id']],BASE[scene],(t-(s['start_s']-.16))/.16).convert('RGBA')
  if idx is not None and not clean:frame=Image.alpha_composite(frame,bubble(idx,scene))
  frame=frame.convert('RGB')
 if t>DURATION-.7:frame=Image.blend(frame,Image.new('RGB',(W,H),'#f8efdf'),min(1,(t-DURATION+.7)/.7))
 return frame

def prepare():
 # Validate all captions on their actual scene state, including active-role availability.
 for i,c in enumerate(CUES):
  t=(c['start_s']+c['end_s'])/2;s=SHOTS[scene_index(t)];assert c['speaker_id']=='narrator' or c['speaker_id'] in s['visible'];bubble(i,s['id'])
 samples=[]
 for s in SHOTS:
  cs=[c for c in CUES if s['start_s']<=c['start_s']<s['end_s']];chosen=next((c for c in cs if c['speaker_id']!='narrator'),cs[0]);samples.append({'scene':s['id'],'time_s':round((chosen['start_s']+chosen['end_s'])/2,4),'cue':chosen['id']})
 for c in CUES:
  if c['speaker_id'] in ['pipi','lili','grandfather_frog','tadpole'] and not any(CUES[next(i for i,z in enumerate(CUES) if z['id']==s['cue'])]['speaker_id']==c['speaker_id'] for s in samples):samples.append({'scene':SHOTS[scene_index(c['start_s']+.1)]['id'],'time_s':round((c['start_s']+c['end_s'])/2,4),'cue':c['id']})
 samples.append({'scene':'A','time_s':THOUGHT_START+.6,'cue':'thought'})
 sheet=Image.new('RGB',(4*360,math.ceil(len(samples)/4)*675),'#f4eddf');d=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(CJK),24)
 for i,s in enumerate(samples):
  x=(i%4)*360;y=(i//4)*675;sheet.paste(frame_at(s['time_s']).resize((360,640),Image.Resampling.LANCZOS),(x,y));d.text((x+10,y+643),f'{s["scene"]} {s["time_s"]:.1f}s',font=font,fill='#584b3e')
 sheet.save(P/'checks/phone_contact.jpg',quality=92);(P/'checks/sample_times.json').write_text(json.dumps(samples,ensure_ascii=False,indent=2)+'\n');(P/'checks/layout_metrics.json').write_text(json.dumps(BOXES,ensure_ascii=False,indent=2)+'\n');(P/'storyboard.json').write_text(json.dumps({'status':'locked_to_measured_audio','duration_s':DURATION,'shots':SHOTS,'speech_tips':TIPS,'transition_s':.16},ensure_ascii=False,indent=2)+'\n');(P/'checks/font_manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [CJK,LATIN]},indent=2)+'\n')
def render(out,clean=False):
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(P/'audio/dialogue.mp3'),'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a','160k','-af',f'apad=whole_dur={DURATION},afade=t=out:st={DURATION-.7}:d=0.7','-t',str(DURATION),'-movflags','+faststart',str(out)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for i in range(round(DURATION*FPS)):
   proc.stdin.write(frame_at(i/FPS,clean).tobytes())
   if i%500==0:print('FRAME',i,'clean',clean,flush=True)
 finally:proc.stdin.close()
 assert proc.wait()==0;print('RENDERED',out,flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--output',type=Path);a.add_argument('--clean',action='store_true');a.add_argument('--previews-only',action='store_true');args=a.parse_args();prepare()
 if not args.previews_only:render(args.output,args.clean)
