from pathlib import Path
import json,math,hashlib,argparse,subprocess,functools
from PIL import Image,ImageDraw,ImageFont,ImageOps

P=Path(__file__).resolve().parents[1]
W,H,FPS=1080,1920,25
CJK=P/'fonts'/'NotoSansCJKsc-Regular.otf'; LATIN=P/'fonts'/'NotoSans-Regular.ttf'
FC=ImageFont.truetype(str(CJK),76); FP=ImageFont.truetype(str(LATIN),48)
T=json.loads((P/'audio/timeline.json').read_text())
CUES=json.loads((P/'subtitles.ruby.json').read_text())['cues']
CONT=json.loads((P/'continuity.json').read_text())
SHOTS=[]
for i,s0 in enumerate(CONT['scenes']):
 s=dict(s0)
 s['start_s']=0 if i==0 else next(u['start_s'] for u in T['units'] if u['unit']['id']==s['start_source'])
 s['image']='images/scene_'+s['id']+'.png'
 SHOTS.append(s)
for i,s in enumerate(SHOTS): s['end_s']=SHOTS[i+1]['start_s'] if i+1<len(SHOTS) else T['duration_s']
BASE={s['id']:ImageOps.fit(Image.open(P/s['image']).convert('RGB'),(W,H),method=Image.Resampling.LANCZOS) for s in SHOTS}
COLORS={'narrator':('#fff9f0','#ad8f75'),'pipi':('#fafff7','#7d9a79'),'lili':('#fff9f2','#ad805d'),'tuantuan':('#fff9f2','#9d805e'),'young_otter':('#f7fcff','#718b9c'),'diandian':('#fff9f2','#8f806c'),'huihui':('#f8f6ff','#8c81a0'),'rongrong':('#fffaf2','#a17e58'),'goat_teacher':('#f5fff3','#76966c'),'young_fox':('#fff8f0','#ad805d'),'young_trout':('#f3faff','#718b9c'),'trout_mother':('#f3faff','#718b9c'),'young_turtle':('#f7fff0','#82966e')}
SPEECH=CONT.get('speech_tips',{})
HEADS={}
for s in SHOTS:
 HEADS[s['id']]={k:tuple(v) for k,v in SPEECH.get(s['id'],{}).items()}
 # Artwork's recurring portrait composition places faces around the middle band.
 for role in s['visible']:
  HEADS[s['id']][role]=(HEADS[s['id']].get(role,(540,700))[0],700)
BOXES={}
def base_ink(draw,text,cx,baseline,font,color):
 b=font.getbbox(text,anchor='ls');x=cx-(b[2]-b[0])/2-b[0]
 draw.text((x,baseline),text,font=font,fill=color,anchor='ls')
 return [round(x+b[0],2),round(baseline+b[1],2),round(x+b[2],2),round(baseline+b[3],2)]
def cell(t): return max(96,FP.getlength(t['pinyin'])+16,FC.getlength(t['hanzi'])+16) if t['pinyin'] else max(30,FC.getlength(t['hanzi'])+16)
def scene_index(t): return max(i for i,s in enumerate(SHOTS) if t>=max(0,s['start_s']-(.16 if i else 0)))
@functools.lru_cache(maxsize=100)
def bubble(idx,scene):
 cue=CUES[idx];rid=cue['speaker_id'];rows=len(cue['lines']);height=40+rows*158
 fill,border=COLORS.get(rid,('#fff9f0','#ad8f75'))
 if rid=='narrator':
  text_widths=[sum(cell(t) for t in row) for row in cue['lines']]
  w=max(900,min(1040,max(text_widths,default=0)+144));x=(W-w)//2;y=max(185,590-height);head=None
 else:
  head=HEADS[scene].get(rid,(540,1040));hx,hy=head
  widths=[sum(cell(t) for t in row) for row in cue['lines']]
  w=max(330,min(1040,max(widths,default=0)+144));x=max(20,min(W-w-20,int(hx-w/2)))
  # Place the main oval above the character group; target a consistent lower edge.
  y=max(185,590-height)
 bottom=y+height
 layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer)
 d.rounded_rectangle((x,y,x+w,bottom),radius=38,fill=fill,outline=border,width=4)
 if head:
  hx,hy=head;cx=max(x+30,min(x+w-30,hx));gap=max(34,hy-bottom)
  # Three small rounded beads, short and close to the speaker's head.
  sizes=[7,10,14]
  for j,rad in enumerate(sizes):
   cy=hy-min(24+j*25,gap-12)
   d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),fill=fill,outline=border,width=3)
 bounds=[]
 for ri,row in enumerate(cue['lines']):
  widths=[cell(t) for t in row];total=sum(widths);assert total<=w-44,(cue['id'],total,w)
  cx=x+w/2-total/2;top=y+21+ri*158
  for tok,cw in zip(row,widths):
   if tok['pinyin']:bounds.append(base_ink(d,tok['pinyin'],cx+cw/2,top+40,FP,'#76826e'))
   bounds.append(base_ink(d,tok['hanzi'],cx+cw/2,top+124,FC,'#3e453b'));cx+=cw
 for b in bounds: assert x+18<=b[0]<b[2]<=x+w-18 and y+18<=b[1]<b[3]<=bottom-18,(cue['id'],b,[x,y,bottom])
 BOXES[cue['id']]={'rect':[x,y,x+w,bottom],'scene':scene,'speaker_id':rid,'speaker_head':list(head) if head else None,'tail':'three_short_rounded_beads' if head else 'none','text_bounds':bounds,'alignment':'shared_font_baselines'}
 return layer
def cue_at(t):return next((i for i,c in enumerate(CUES) if c['start_s']<=t<c['end_s']),None)
@functools.lru_cache(maxsize=80)
def still(scene,idx,clean):
 frame=BASE[scene].convert('RGBA')
 if idx is not None and not clean: frame=Image.alpha_composite(frame,bubble(idx,scene))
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
  t=(c['start_s']+c['end_s'])/2;s=SHOTS[scene_index(t)]
  assert c['speaker_id']=='narrator' or c['speaker_id'] in s['visible'],(c['id'],c['speaker_id'],s['id'])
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
 board={'status':'locked_to_measured_audio','duration_s':T['duration_s'],'shots':SHOTS,'speaker_head_anchors':HEADS,'transition_s':.16,'fps':FPS,'canvas':[W,H],'visual_fill':'full_bleed_portrait_scene_images'}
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
