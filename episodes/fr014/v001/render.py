from pathlib import Path
from bisect import bisect_right
from importlib.util import module_from_spec,spec_from_file_location
import argparse, math, subprocess as sp, json, hashlib
from PIL import Image, ImageOps, ImageFont, ImageDraw
import numpy as np
D=Path(__file__).resolve().parent
R=D.parents[2]
P=D
V=P/'audio/dialogue-aac.m4a'
SRC=R/'docs/story-development/forest-residents/结构化JSON/series_v001.json'
FPS=25
W,H=1080,1920
specl=spec_from_file_location('_fr6_timing',P/'cue_timing.py')
caps=module_from_spec(specl);specl.loader.exec_module(caps)
S=json.loads((P/'script.snapshot.json').read_text());_s=json.loads(SRC.read_text())
def get_episode(node):
 if isinstance(node,dict):
  if node.get('id')=='FR014' and 'utterances' in node:return node
  if str(node.get('id','')).lower()=='fr014' and 'utterances' in node:return node
  for v in node.values():
   x=get_episode(v)
   if x is not None:return x
 if isinstance(node,list):
  for z in node:
   x=get_episode(z)
   if x is not None:return x
 return None
source_episode=get_episode(_s)
assert source_episode and source_episode['utterances']==S['utterances'], 'Episode source differs'
rows=caps.read(P/'reading.json')
caps.validate(S,rows)
VIS=caps.read(P/'visual-timing.json')
BEATS=VIS['beats']
def fixture():
 # Dry evaluator only; no audio, no output, no implied empirical timing.
 units=[];t=.90
 role={'土拨鼠伯伯':'groundhog_uncle','栗栗':'lili','皮皮':'pipi','旁白':'narrator'}
 for u in rows:
  chars=[k for k in u['tts'] if caps.han(k)]
  stamps=[dict(text=k,offset=i*3000000,duration=3000000) for i,k in enumerate(chars)]
  end=t+len(chars)*.30
  units.append(dict(unit_id=u['id'],text=u['tts'],speaker_id=role[u['speaker']],start_s=t,end_s=end,trim_start_s=0,boundaries=stamps))
  t=end+.55
 return dict(duration_s=round((t+8)*25)/25,units=units)
dry='--preflight' in __import__('sys').argv
if dry:T=fixture()
else:
 T=caps.read(P/'audio/timeline.json')
 assert T['reading_sha256']==caps.digest(P/'reading.json') and T['mix_sha256']==caps.digest(P/'audio/dialogue.flac')
N=round(T['duration_s']*FPS)
C=caps.timed(rows,T);START=[c['start'] for c in C]
c_by_id={c['id']:c['start'] for c in C}
STILLS=[(i,c_by_id[k] if k else 0,desc) for i,k,desc in BEATS]
CUT=[x[1] for x in STILLS]+[N]
assert sorted(set(CUT))==CUT and CUT[0]==0
roles=caps.PALETTES
ft=ImageFont.truetype(str(R/'episodes/fr004/v001/fonts/NotoSansCJKsc-Regular.otf'),76)
fp=ImageFont.truetype(str(R/'episodes/fr004/v001/fonts/NotoSans-Regular.ttf'),48)
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def still(name):
 p=D/'art'/VIS['assets'][name]
 return ImageOps.fit(Image.open(p).convert('RGB'),(W,H),Image.Resampling.LANCZOS, centering=(VIS['centers'][name], .5)).convert('RGBA')
def txt(txt_pos,s):
 return f'{s/FPS:.2f}'
def dynamic_row(t):
 return math.ceil(max(86,fp.getlength(t['pinyin'])+11)) if t['pinyin'] else (58 if t['hanzi'] in '—…' else 51)
def make_patch(c):
 # glyph metrics at the export resolution before rendering.
 speaker=c['speaker_id']
 fill,stroke,ink,accent=roles[speaker]
 narr=speaker=='narrator'
 def measure(lines,w,h):
  ans=[]; rows=len(lines)
  for j,line in enumerate(lines):
   x=(w-sum(map(dynamic_row,line)))/2
   middle=h/2+(j-(rows-1)/2)*(126 if speaker=='pipi' and rows==3 else 155)
   for k in line:
    cell=dynamic_row(k)
    for glyph,font,y,colour in [(k['pinyin'],fp,middle-21,accent),(k['hanzi'],ft,middle+66,ink)]:
     if not glyph:continue
     l,t,r,b=font.getbbox(glyph,anchor='ls')
     gx,yy=round(x+cell/2-(l+r)/2),round(y)
     for u in (gx+l,gx+r):
      for v in (yy+t,yy+b):
       inside=23<u<w-23 and 23<v<h-23 if narr else ((u-w/2)/(w/2-9))**2 + ((v-h/2)/(h/2-9))**2<1
       if not inside:return
     ans.append((gx,yy,glyph,font,colour))
    x+=cell
  return ans
 tokens=sum(c['lines'],[])
 # Existing human phrase layout first. If needed wrap, preserving exact text and marks.
 options=[c['lines']]
 manual={'fr014_u008_2':[2], 'fr014_u008_7':[5,8], 'fr014_u009_1':[2,5], 'fr014_u015_1':[2], 'fr014_u017_4':[3,7], 'fr014_u018_1':[4,6], 'fr014_u020_6':[3,7], 'fr014_u021_2':[2], 'fr014_u021_3':[2], 'fr014_u022_1':[2,5]}
 if c['id'] in manual and all(0<i<len(tokens) for i in manual[c['id']]):
  z=[0]+manual[c['id']]+[len(tokens)]
  options=[[tokens[l:r] for l,r in zip(z,z[1:])]]+options
 if len(c['lines'])!=1:options.append([tokens])
 for at in sorted(range(1,len(tokens)),key=lambda a:abs(a-len(tokens)/2)):
  if tokens[at]['hanzi'] in '，。！？、；：' or not caps.han(tokens[at-1]['hanzi']) and not caps.han(tokens[at]['hanzi']):continue
  if (tokens[at-1]['hanzi']+tokens[at]['hanzi']) in ('舒服','皮皮','米米','啄木','木鸟','边缘','倒影','回去','没有','已经','叶脉','水洼','样子','回来','时候','羽毛','多少','不同','轮廓','告诉','一次','细长','好看','小本','本子','树根','落叶','我想'):continue
  options.append([tokens[:at],tokens[at:]])
 if narr or speaker=='pipi':
  for a in sorted(range(1,len(tokens)-1),key=lambda n:abs(n-len(tokens)/3)):
   for b in sorted(range(a+1,len(tokens)),key=lambda n:abs(n-2*len(tokens)/3)):
    if all(caps.han(tokens[i]['hanzi']) for i in (a,b)):
     options.append([tokens[:a],tokens[a:b],tokens[b:]])
 short=not narr and sum(map(caps.han,c['text']))<=3
 for lines in options:
  if narr:
   dims=[(600,600)]
  elif short and len(lines)==1:
   di=max(340,min(485,128+sum(map(dynamic_row,lines[0]))))
   dims=[(di,di)]
  else:
   h=294 if len(lines)==1 else 544 if len(lines)==3 else 492
   adv=max(sum(map(dynamic_row,k)) for k in lines)
   dims=[(w,h) for w in range(max(324,min(1008,int(adv*(1.19 if len(lines)==1 else 1.32)+70))),1009,12)]
   if not dims or dims[-1][0]!=1008:dims.append((1008,h))
  for w,h in dims:
   if speaker=='pipi' and w>590:continue
   g=measure(lines,w,h)
   if g:break
  else:continue
  break
 else:raise ValueError(('does not fit',c['id'],c['text']))
 assert ''.join(z['hanzi'] for k in lines for z in k)==c['text']
 pad=4
 im=Image.new('RGBA',(w+pad*2,h+pad*2))
 draw=ImageDraw.Draw(im)
 xy=(pad,pad,w+pad-1,h+pad-1)
 if narr:
  draw.rectangle(xy,fill,stroke,5)
  draw.rectangle((pad+12,pad+12,w+pad-13,h+pad-13),outline='#dfc59a',width=2)
  for y in (pad+50,pad+h-53):
   x=w//2+pad
   draw.line((x-60,y,x+60,y),fill='#cfa266',width=2)
   draw.polygon([(x,y-8),(x+8,y),(x,y+8),(x-8,y)],fill='#ad8049')
 else:draw.ellipse(xy,fill,stroke,5)
 for x,y,z,font,col in g:draw.text((x+pad,y+pad),z,font=font,fill=col,anchor='ls')
 return im, [ ''.join(z['hanzi'] for z in k) for k in lines ]
def dotsfor(art, spk, raw):
 # head map uses full output image coordinates. [topX,topY,head-radius-x,full-head-height].
 anchor=raw[spk]; hx,hy=anchor[:2]
 w,h=art.size;rx=(w-8)/2;ry=(h-8)/2
 candidates=[]
 for dx in (0,-55,55,-110,110,-170,170,-225,225,-305,305,-390,390):
  x=min(1044-rx,max(36+rx,hx+dx))
  for gap in ((0,-35,-75,25,50,62,78,92,103,112,138,165,190,219,244,270,300,340,380,400) if spk=='pipi' else (138,165,190,219,244,112,270,300,340,380,400,415,431,455)):
   y=min((1460 if spk=='pipi' else 970)-ry,max(22+ry,hy-gap-ry))
   for sx in (0,-18,18,-34,34):
    ax=hx+sx;ay=hy-42
    vx=ax-x;vy=ay-y
    norm=math.hypot(vx,vy)
    if norm<1:continue
    rel=1/math.hypot(vx/rx,vy/ry)
    if rel>1:continue
    bx=x+vx*rel+(vx/norm)*27;by=y+vy*rel+(vy/norm)*27
    span=math.hypot(ax-bx,ay-by)
    if not (39 if spk=='pipi' else 76)<=span<=360:continue
    dots=[[round(ax+(bx-ax)*f),round(ay+(by-ay)*f),r] for f,r in zip((0,.47,1),(8,13,19))]
    if not all(25+r<=a<=1055-r and 20+r<=b<=1910-r and b+r<hy-3 for a,b,r in dots): continue
    # Avoid all role crowns and heads. Point path must not cross any other actor head.
    ok=True
    for role,(tx,ty,rad,depth) in raw.items():
     if (max(0,abs(x-tx)-rad-14)/rx)**2+(max(0,abs(y-(ty+depth/2))-depth/2-14)/ry)**2 <= 1.0:
      ok=False;break
     for v in np.linspace(0,1,31):
      a=ax+(bx-ax)*float(v);b=ay+(by-ay)*float(v)
      if abs(a-tx)<rad+19 and ty-19<b<ty+depth+14:
       ok=False;break
     if not ok:break
    if not ok:continue
    score=.46*abs(x-hx)+.15*abs(bx-hx)+.9*abs(sx)+.8*abs(span-161)+(by>hy-66)*15+(y>490)*.03*(y-490)
    candidates.append((score,round(x-rx-4),round(y-ry-4),dots))
 if not candidates:raise ValueError(('unresolvable tail',spk,art.size,raw))
 _,x,y,ds=min(candidates)
 return (x,y),ds
def dot(r,p):
 fill,outline,*_=roles[p]; n=2*r+8
 sample=Image.new('RGBA',(n*4,n*4));ImageDraw.Draw(sample).ellipse((16,16,(n-4)*4-1,(n-4)*4-1),fill,outline,10)
 return sample.resize((n,n),Image.Resampling.LANCZOS)
def protect_objects(data):
 for name,(x,y,r,h) in VIS.get('object_guards',{}).items():
  data[name]['_story_object']=[x,y,r,h]

def build(clean=False):
 data=json.loads((D/'heads.json').read_text()) if not clean else {}
 if not clean:protect_objects(data)
 air=[still(z[0]) for z in STILLS]
 events=set(CUT)
 if not clean:events.update(z[t] for z in C for t in ('start','end'))
 edges=sorted(events); cache={}; audit=[]
 assert edges[0]==0 and edges[-1]==N
 work=D/('plates-clean' if clean else 'plates')
 work.mkdir(exist_ok=True);seq=work/'sequence.ffconcat'; listing=['ffconcat version 1.0']
 for aa,bb in zip(edges,edges[1:]):
  iz=bisect_right(CUT,aa)-1
  ic=bisect_right(START,aa)-1
  if clean or ic<0 or aa>=C[ic]['end']:ic=-1
  key=(iz,ic); cue=C[ic] if ic>=0 else None
  if key not in cache:
   art=air[iz].copy()
   if cue:
    spk=cue['speaker_id']; name=STILLS[iz][0]
    stamp,lines=make_patch(cue)
    xy,tail=((236,24),[]) if spk=='narrator' else dotsfor(stamp,spk,data[name])
    assert (not tail and spk=='narrator') or [z[2] for z in tail]==[8,13,19]
    assert 0<=xy[0] and 0<=xy[1] and xy[0]+stamp.width<=W and xy[1]+stamp.height<=H
    art.alpha_composite(stamp,xy)
    for x,y,r in tail:
     circle=dot(r,spk)
     art.alpha_composite(circle,(x-circle.width//2,y-circle.height//2))
    audit.append(dict(shot=name,cue=cue['id'],unit=cue['unit_id'],speaker=spk,text=cue['text'],lines=lines,start=aa,end=bb,
                      xy=xy,tail=tail,crown=(data[name][spk][:2] if tail else None),image=f'{len(cache):03}.jpg'))
   leaf=f'{len(cache):03}.jpg'
   art.convert('RGB').save(work/leaf,quality=92,subsampling=0,optimize=True)
   cache[key]=leaf
  leaf=cache[key]
  listing.extend([f"file '{leaf}'",f'duration {txt(None,bb-aa)}'])
 listing+=[f"file '{leaf}'"]
 seq.write_text('\n'.join(listing)+'\n')
 if not clean:
  assert len({x['cue'] for x in audit})==len(C)
  (D/'caption-layout.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
 return seq,audit
def run(argv,**k):return sp.run(argv,check=True,**k)
def export(seq,out,crf):
 run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(seq),'-i',str(V),'-map','0:v:0','-map','1:a:0',
  '-vf',f'fps=25,trim=end_frame={N},setpts=N/(25*TB),scale=out_color_matrix=bt709,format=yuv420p',
  '-c:v','libx264','-tune','stillimage','-preset','veryfast','-crf',str(crf),'-threads','4','-c:a','copy','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-t',str(N/FPS),str(out)])
def frames(out,times,w=180,h=320,filterprefix=''):
 times=sorted(times)
 vf="select='"+'+'.join(f'eq(n,{i})' for i in times)+f"',{filterprefix}scale={w}:{h}"
 raw=sp.check_output(['ffmpeg','-loglevel','error','-threads','3','-i',str(out),'-vf',vf,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','pipe:1'])
 return np.frombuffer(raw,np.uint8).reshape(len(times),h,w,3)
def sheet(images,labels,stem,w=180,h=320,columns=5,rows=3):
 num=columns*rows
 for p in range(0,len(images),num):
  ims=images[p:p+num]; sh=Image.new('RGB',(w*columns,(h+27)*math.ceil(len(ims)/columns)), '#eddfc9');draw=ImageDraw.Draw(sh)
  cjk=ImageFont.truetype(str(R/'episodes/fr004/v001/fonts/NotoSansCJKsc-Regular.otf'),13)
  for j,(im,label) in enumerate(zip(ims,labels[p:p+num],strict=True)):
   b=(j%columns*w,j//columns*(h+27))
   sh.paste(Image.fromarray(im) if isinstance(im,np.ndarray) else im,b)
   draw.text((b[0]+4,b[1]+h+3),label,fill='#37261b',font=cjk)
  sh.save(D/f'{stem}-{p//num+1}.jpg',quality=91)
def inspect(out,audit,clean):
 q=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]))
 v,a=q['streams']
 assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==('h264',W,H,'25/1',N)
 assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',1)
 assert abs(float(q['format']['duration'])-N/FPS)<.02
 def audio(z):return sp.check_output(['ffmpeg','-v','error','-i',str(z),'-map','0:a:0','-c:a','copy','-f','adts','pipe:1'])
 assert audio(out)==audio(V)
 run(['ffmpeg','-v','error','-xerror','-threads','3','-i',str(out),'-f','null','-'])
 samples=[k for l,r in zip(CUT,CUT[1:]) for k in (l+3,(l+r)//2,r-4)]
 assert len(samples)==len(set(samples)), CUT
 px=frames(out,samples,180,53,'crop=1080:320:0:1600,').astype(np.int16)
 d=[max(float(np.mean(abs(px[j]-px[j+1]))),float(np.mean(abs(px[j]-px[j+2])))) for j in range(0,len(px),3)]
 assert max(d)<2.5, d
 result=dict(duration=N/FPS,format='1080×1920 H.264/25fps + original AAC',sha256=sha(out),bytes=out.stat().st_size,
             identical_aac=True,full_decode=True,within_shot_mean_pixel_delta=d,original_lines=len(S['utterances']),original_timed_cues=len(C),shots=STILLS)
 if audit:
  speech=[r for r in audit if r['tail']]
  t=[(r['start']+r['end'])//2 for r in speech]
  sheet(frames(out,t),[f"{r['shot']} {r['cue'][7:]} {r['speaker']}" for r in speech],'encoded-speech',columns=4)
  result.update(speech_cards=len({r['cue'] for r in speech}),speech_spans=len(speech),source='forest-residents/series_v001 FR014', audio_reference='FR014 measured locked-cast narration and dialogue mix', no_motion=True)
 (D/('checks-clean.json' if clean else 'checks.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(result,ensure_ascii=False),flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('--preflight',action='store_true')
 a.add_argument('--out',type=Path);a.add_argument('--clean',action='store_true');a.add_argument('--layout',action='store_true');a.add_argument('--crf',type=int,default=22)
 x=a.parse_args()
 if x.preflight:
  assert not x.out and not x.layout
  assert len({caps.digest(D/'art'/p) for p in VIS['assets'].values()})==len(STILLS)
  for name,_,_ in STILLS:still(name)
  data=caps.read(D/'heads.json');protect_objects(data)
  for c in C:
   art,_=make_patch(c)
   if c['speaker_id']=='narrator':continue
   for index in set(bisect_right(CUT,f)-1 for f in range(c['start'],c['end'])):
    name=STILLS[index][0]
    dotsfor(art,c['speaker_id'],data[name])
  print(f'layout geometry dry pass: {len(C)} phrase cards and {len(STILLS)} independent stills, no audio')

 if x.layout or x.out:
  seq,audit=build(x.clean)
  if audit:
   speech=[r for r in audit if r['tail']]; p=D/'plates'
   sheet([Image.open(p/r['image']).resize((180,320),Image.Resampling.LANCZOS) for r in speech],
    [f"{r['shot']} {r['cue'][7:]} {r['speaker']}" for r in speech],'speech',columns=4)
  if x.out:
   export(seq,x.out,x.crf);inspect(x.out,audit,x.clean)

