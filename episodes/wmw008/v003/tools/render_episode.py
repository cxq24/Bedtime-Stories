from pathlib import Path
import json,math,hashlib,argparse,subprocess,functools
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
P=Path(__file__).resolve().parents[1];W,H=1080,1920;FPS=25
FONT=P/'fonts';CJK=FONT/'NotoSansCJKsc-Regular.otf';LATIN=FONT/'NotoSans-Regular.ttf';FC=ImageFont.truetype(str(CJK),76);FP=ImageFont.truetype(str(LATIN),48)
T=json.loads((P/'audio/timeline.json').read_text());CUES=json.loads((P/'subtitles.ruby.json').read_text())['cues'];CONT=json.loads((P/'continuity.json').read_text());SHOTS=[]
for i,s0 in enumerate(CONT['scenes']):
 s=dict(s0)
 s['start_s']=0 if i==0 else next(u['start_s'] for u in T['units'] if u['unit']['id']==s['start_source'])
 s['image']='images/scene_'+s['id']+'.png';SHOTS.append(s)
for i,s in enumerate(SHOTS):s['end_s']=SHOTS[i+1]['start_s'] if i+1<len(SHOTS) else T['duration_s']
BASE={s['id']:ImageOps.fit(Image.open(P/s['image']).convert('RGB'),(W,H),method=Image.Resampling.LANCZOS) for s in SHOTS}
COLORS={'narrator': ('#fff9f0', '#ad8f75'), 'pipi': ('#fafff7', '#7d9a79'), 'young_skunk': ('#fff8f4', '#8b7567'), 'diandian': ('#f8fff6', '#819a79'), 'tuantuan': ('#fff9ee', '#ad8f68'), 'mimi': ('#f5f8ff', '#858db3'), 'lili': ('#f5fff4', '#8ba27a'), 'young_otter': ('#f1fbff', '#7897a4'), 'grandfather_frog': ('#f5fff3', '#76966c'), 'rongrong': ('#fff8f0', '#ab836b'), 'young_fox': ('#fff9f2', '#b47c4e'), 'jay': ('#f3f8ff', '#7389a3')}
TIPS={'A': {'pipi': (220, 1200), 'young_otter': (520, 1300), 'grandfather_frog': (820, 1300)}, 'B': {'pipi': (260, 1250), 'young_otter': (760, 1280), 'grandfather_frog': (500, 1390)}, 'C': {'young_otter': (760, 1320), 'grandfather_frog': (300, 1300)}, 'D': {'pipi': (820, 1230), 'lili': (300, 1250), 'grandfather_frog': (550, 1200)}, 'E': {'pipi': (250, 1250), 'lili': (450, 1260), 'young_otter': (800, 1370), 'grandfather_frog': (700, 1320)}, 'F': {'pipi': (230, 1250), 'lili': (430, 1280), 'young_otter': (320, 1500), 'grandfather_frog': (780, 1450)}}
UPPER={'A': {'pipi', 'young_otter', 'grandfather_frog'}, 'B': {'pipi', 'young_otter', 'grandfather_frog'}, 'C': {'young_otter', 'grandfather_frog'}, 'D': {'pipi', 'lili', 'grandfather_frog'}, 'E': {'pipi', 'lili', 'young_otter', 'grandfather_frog'}, 'F': {'pipi', 'lili', 'young_otter', 'grandfather_frog'}}
BOXES={}
def base_ink(draw,text,cx,baseline,font,color):
 b=font.getbbox(text,anchor='ls');x=cx-(b[2]-b[0])/2-b[0];draw.text((x,baseline),text,font=font,fill=color,anchor='ls');return [round(x+b[0],2),round(baseline+b[1],2),round(x+b[2],2),round(baseline+b[3],2)]
def cell(t):return max(96,FP.getlength(t['pinyin'])+16,FC.getlength(t['hanzi'])+16) if t['pinyin'] else max(30,FC.getlength(t['hanzi']))
def curve(a,b,c,n=30):return [((1-t)**2*a[0]+2*(1-t)*t*b[0]+t*t*c[0],(1-t)**2*a[1]+2*(1-t)*t*b[1]+t*t*c[1]) for t in [i/n for i in range(n+1)]]
def scene_index(t):return max(i for i,s in enumerate(SHOTS) if t>=max(0,s['start_s']-(.16 if i else 0)))
@functools.lru_cache(maxsize=80)
def bubble(idx,scene):
 cue=CUES[idx];rid=cue['speaker_id'];rows=len(cue['lines']);height=46+rows*158;x,w=90,900
 upper=rid=='narrator' or rid in UPPER.get(scene,set());y=235 if upper else 886-height;bottom=y+height
 layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer);fill,border=COLORS[rid];tip=None
 if rid!='narrator':
  assert rid in TIPS[scene],(cue['id'],rid,scene);tip=TIPS[scene][rid];base=max(130,min(950,tip[0]));points=[(base-17,bottom),(base+17,bottom),tip]
  d.polygon(points,fill=fill);d.line(points+[points[0]],fill=border,width=4)
 d.rounded_rectangle((x,y,x+w,bottom),radius=34,fill=fill,outline=border,width=4);bounds=[]
 for ri,row in enumerate(cue['lines']):
  widths=[cell(t) for t in row];total=sum(widths);assert total<=850;cx=x+w/2-total/2;top=y+25+ri*158
  for tok,cw in zip(row,widths):
   if tok['pinyin']:bounds.append(base_ink(d,tok['pinyin'],cx+cw/2,top+40,FP,'#76826e'))
   bounds.append(base_ink(d,tok['hanzi'],cx+cw/2,top+124,FC,'#3e453b'));cx+=cw
 for b in bounds:assert x+18<=b[0]<b[2]<=x+w-18 and y+18<=b[1]<b[3]<=bottom-18,(cue['id'],b,[x,y,bottom])
 BOXES[cue['id']]={'rect':[x,y,x+w,bottom],'scene':scene,'speaker_id':rid,'upper':upper,'tail_tip':tip,'text_bounds':bounds,'alignment':'shared_font_baselines','row_baselines':[{'pinyin':y+25+i*158+40,'hanzi':y+25+i*158+124} for i in range(rows)]}
 return layer
def cue_at(t):return next((i for i,c in enumerate(CUES) if c['start_s']<=t<c['end_s']),None)
@functools.lru_cache(maxsize=32)
def still(scene,idx,clean):
 frame=BASE[scene].convert('RGBA')
 if idx is not None and not clean:frame=Image.alpha_composite(frame,bubble(idx,scene))
 return frame.convert('RGB')
def frame_at(t,clean=False):
 i=scene_index(t);s=SHOTS[i];scene=s['id'];idx=cue_at(t);frame=still(scene,idx,clean)
 if i and s['start_s']-.16<=t<s['start_s']:
  frame=Image.blend(BASE[SHOTS[i-1]['id']],BASE[scene],(t-(s['start_s']-.16))/.16).convert('RGBA')
  if idx is not None and not clean:frame=Image.alpha_composite(frame,bubble(idx,scene))
  frame=frame.convert('RGB')
 if t>T['duration_s']-.8:frame=Image.blend(frame,Image.new('RGB',(W,H),'#f8efdf'),min(1,(t-T['duration_s']+.8)/.8))
 return frame
def prepare():
 for i,c in enumerate(CUES):
  t=(c['start_s']+c['end_s'])/2;s=SHOTS[scene_index(t)];assert c['speaker_id']=='narrator' or c['speaker_id'] in s['visible'],(c['id'],c['speaker_id'],s['id'])
  bubble(i,s['id'])
 samples=[]
 for s in SHOTS:
  cue=next((c for c in CUES if s['start_s']<=c['start_s']<s['end_s'] and c['speaker_id']!='narrator'),next(c for c in CUES if s['start_s']<=c['start_s']<s['end_s']))
  samples.append({'scene':s['id'],'time_s':round((cue['start_s']+cue['end_s'])/2,4),'cue':cue['id']})
 sheet=Image.new('RGB',(3*360,2*675),'#f4eddf');d=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(CJK),24)
 for i,s in enumerate(samples):
  x=(i%3)*360;y=(i//3)*675;sheet.paste(frame_at(s['time_s']).resize((360,640),Image.Resampling.LANCZOS),(x,y));d.text((x+10,y+643),f'{s["scene"]} {s["time_s"]:.1f}s',font=font,fill='#584b3e')
 sheet.save(P/'checks/phone_contact.jpg',quality=92)
 (P/'checks/sample_times.json').write_text(json.dumps(samples,ensure_ascii=False,indent=2)+'\n')
 (P/'checks/layout_metrics.json').write_text(json.dumps(BOXES,ensure_ascii=False,indent=2)+'\n')
 board={'status':'locked_to_measured_audio','duration_s':T['duration_s'],'shots':SHOTS,'speech_tips':TIPS,'upper_bubble_speakers_by_scene':{k:sorted(v) for k,v in UPPER.items()},'transition_s':.16,'fps':FPS}
 (P/'storyboard.json').write_text(json.dumps(board,ensure_ascii=False,indent=2)+'\n')
 (P/'checks/font_manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [CJK,LATIN]},indent=2)+'\n')
def render(out,clean=False):
 dur=T['duration_s'];af=f'apad=whole_dur={dur},afade=t=out:st={dur-.8}:d=0.8'
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(P/'audio/dialogue.mp3'),'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a','160k','-af',af,'-t',str(dur),'-movflags','+faststart',str(out)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for i in range(round(dur*FPS)):
   proc.stdin.write(frame_at(i/FPS,clean).tobytes())
   if i%500==0:print('FRAME',i,'clean',clean,flush=True)
 finally:proc.stdin.close()
 assert proc.wait()==0;print('RENDERED',out,flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--output',type=Path);a.add_argument('--clean',action='store_true');a.add_argument('--previews-only',action='store_true');args=a.parse_args();prepare()
 if not args.previews_only:render(args.output,args.clean)
