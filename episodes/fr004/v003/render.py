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
specl=spec_from_file_location('_fr4_timing',P/'timing_template.py')
caps=module_from_spec(specl);specl.loader.exec_module(caps)
S=json.loads((P/'script.snapshot.json').read_text());_s=json.loads(SRC.read_text())
def get_episode(node):
 if isinstance(node,dict):
  if node.get('id')=='FR004' and 'utterances' in node:return node
  if str(node.get('id','')).lower()=='fr004' and 'utterances' in node:return node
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
T=caps.read(P/'audio/timeline.json'); rows=caps.read(P/'reading.json')
caps.validate(S,rows)
assert T['reading_sha256']==caps.digest(P/'reading.json') and T['mix_sha256']==caps.digest(P/'audio/dialogue.flac')
N=round(T['duration_s']*FPS)
ORIG=caps.read(P/'caption-baseline.json')['cues']
assert [(i['text'],i['speaker_id'],i['start'],i['end']) for i in ORIG]==[(i['text'],i['speaker_id'],i['start'],i['end']) for i in caps.timed(rows,T)]
REPHRASE={1: ('小啄木鸟却/已经转过去，','小啄木鸟却|已经转过去，'),
          10: ('边上各伸出/几个小角，','边上各伸出|几个小角，'),
          13: ('小啄木鸟望了/一眼水洼，','小啄木鸟|望了一眼/水洼，'),
          19: ('只剩半边，/露出细细的','只剩半边，|露出细细的'),
          26: ('没有再去找/第二片红色的。','没有再去找|第二片/红色的。')}
for k,(before,after) in REPHRASE.items():
 assert before in caps.MARKUP[k]
 caps.MARKUP[k]=caps.MARKUP[k].replace(before,after)
C=caps.timed(rows,T); START=[c['start'] for c in C]
for unit in T['units']:
 oid=unit['unit_id']
 old=[c for c in ORIG if c['unit_id']==oid];new=[c for c in C if c['unit_id']==oid]
 assert ''.join(c['text'] for c in old)==''.join(c['text'] for c in new)
 assert (old[0]['start'],old[-1]['end'])==(new[0]['start'],new[-1]['end'])
STILLS=[
('01',0,'问羽冠，皮皮未看清'),
('02',197,'同一水洼前转身照看'),
('03',390,'米米抱本子，请找不同形状'),
('04f',742,'小啄木鸟飞出'),
('04',798,'降到水洼前理羽毛'),
('04g',937,'衔第一片红叶'),
('05',988,'放第一片红叶'),
('06',1047,'送回第二片'),
('07',1082,'三片红叶，米米说想找不同形状'),
('07b',1477,'小啄木鸟细看红叶，回望水洼后留下来听'),
('08',2072,'米米描第一片红叶的边'),
('09r',2369,'拨开落叶，发现卷起的叶'),
('10',2604,'皮皮展开同一张叶子'),
('11r',2710,'辨认平边、齿边和半片叶脉'),
('12',2970,'回原地描不同形状'),
('13',3281,'从同一水洼返回'),
('14',3620,'注意到一片黄叶正在落下'),
('15',3824,'同一片黄叶落在岸上'),
('16',3855,'衔起黄叶，安静结束')
]
CUT=[x[1] for x in STILLS]+[N]
assert sorted(set(CUT))==CUT and CUT[0]==0
roles=caps.PALETTES
ft=ImageFont.truetype(str(P.parent/'v001/fonts/NotoSansCJKsc-Regular.otf'),76)
fp=ImageFont.truetype(str(P.parent/'v001/fonts/NotoSans-Regular.ttf'),48)
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def still(name):
 p=D/'art'/f'{name}.jpg'
 return ImageOps.fit(Image.open(p).convert('RGB'),(W,H),Image.Resampling.LANCZOS).convert('RGBA')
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
   middle=h/2+(j-(rows-1)/2)*155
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
 if len(c['lines'])!=1:options.append([tokens])
 for at in sorted(range(1,len(tokens)),key=lambda a:abs(a-len(tokens)/2)):
  if tokens[at]['hanzi'] in '，。！？、；：' or not caps.han(tokens[at-1]['hanzi']) and not caps.han(tokens[at]['hanzi']):continue
  if (tokens[at-1]['hanzi']+tokens[at]['hanzi']) in ('皮皮','米米','啄木','木鸟','边缘','倒影','回去','没有','已经','叶脉','水洼','样子','回来','时候','羽毛','多少','不同','轮廓','告诉','一次','细长','好看','小本','本子','树根','落叶','我想'):continue
  options.append([tokens[:at],tokens[at:]])
 short=not narr and sum(map(caps.han,c['text']))<=3
 for lines in options:
  if narr:
   dims=[(560,560)]
  elif short and len(lines)==1:
   di=max(340,min(485,128+sum(map(dynamic_row,lines[0]))))
   dims=[(di,di)]
  else:
   h=294 if len(lines)==1 else 492
   adv=max(sum(map(dynamic_row,k)) for k in lines)
   dims=[(w,h) for w in range(max(324,min(1008,int(adv*(1.19 if len(lines)==1 else 1.32)+70))),1009,12)]
   if not dims or dims[-1][0]!=1008:dims.append((1008,h))
  for w,h in dims:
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
 for dx in (0,-55,55,-110,110,-170,170,-225,225,-305,305):
  x=min(1044-rx,max(36+rx,hx+dx))
  for gap in (138,165,190,219,244,112,270,300,340,380,400,415,431,455):
   y=min(770-ry,max(22+ry,hy-gap-ry))
   for sx in (0,-18,18,-34,34):
    ax=hx+sx;ay=hy-42
    vx=ax-x;vy=ay-y
    norm=math.hypot(vx,vy)
    if norm<1:continue
    rel=1/math.hypot(vx/rx,vy/ry)
    if rel>1:continue
    bx=x+vx*rel+(vx/norm)*27;by=y+vy*rel+(vy/norm)*27
    span=math.hypot(ax-bx,ay-by)
    if not 76<=span<=360:continue
    dots=[[round(ax+(bx-ax)*f),round(ay+(by-ay)*f),r] for f,r in zip((0,.47,1),(8,13,19))]
    if not all(25+r<=a<=1055-r and 20+r<=b<=1910-r for a,b,r in dots): continue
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
def build(clean=False):
 data=json.loads((D/'heads.json').read_text()) if not clean else {}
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
    xy,tail=((256,24),[]) if spk=='narrator' else dotsfor(stamp,spk,data[name])
    assert (not tail and spk=='narrator') or [z[2] for z in tail]==[8,13,19]
    assert 0<=xy[0] and 0<=xy[1] and xy[0]+stamp.width<=W and xy[1]+stamp.height<=H
    art.alpha_composite(stamp,xy)
    for x,y,r in tail:
     circle=dot(r,spk)
     art.alpha_composite(circle,(x-circle.width//2,y-circle.height//2))
    audit.append(dict(shot=name,cue=cue['id'],unit=cue['unit_id'],speaker=spk,text=cue['text'],lines=lines,start=aa,end=bb,
                      xy=xy,tail=tail,crown=(data[name][spk][:2] if tail else None),image=f'{len(cache):03}.png'))
   leaf=f'{len(cache):03}.png'
   art.convert('RGB').save(work/leaf,compress_level=2)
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
  '-c:v','libx264','-tune','stillimage','-preset','fast','-crf',str(crf),'-threads','4','-c:a','copy','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-t',str(N/FPS),str(out)])
def frames(out,times,w=180,h=320,filterprefix=''):
 times=sorted(times)
 vf="select='"+'+'.join(f'eq(n,{i})' for i in times)+f"',{filterprefix}scale={w}:{h}"
 raw=sp.check_output(['ffmpeg','-loglevel','error','-threads','3','-i',str(out),'-vf',vf,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','pipe:1'])
 return np.frombuffer(raw,np.uint8).reshape(len(times),h,w,3)
def sheet(images,labels,stem,w=180,h=320,columns=5,rows=3):
 num=columns*rows
 for p in range(0,len(images),num):
  ims=images[p:p+num]; sh=Image.new('RGB',(w*columns,(h+27)*math.ceil(len(ims)/columns)), '#eddfc9');draw=ImageDraw.Draw(sh)
  cjk=ImageFont.truetype(str(P.parent/'v001/fonts/NotoSansCJKsc-Regular.otf'),13)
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
 px=frames(out,samples,160,101,'crop=1080:680:0:1240,').astype(np.int16)
 d=[max(float(np.mean(abs(px[j]-px[j+1]))),float(np.mean(abs(px[j]-px[j+2])))) for j in range(0,len(px),3)]
 assert max(d)<2.5, d
 result=dict(duration=N/FPS,format='1080×1920 H.264/25fps + original AAC',sha256=sha(out),bytes=out.stat().st_size,
             identical_aac=True,full_decode=True,within_shot_mean_pixel_delta=d,original_lines=len(S['utterances']),original_timed_cues=len(C),shots=STILLS)
 if audit:
  speech=[r for r in audit if r['tail']]
  t=[(r['start']+r['end'])//2 for r in speech]
  sheet(frames(out,t),[f"{r['shot']} {r['cue'][7:]} {r['speaker']}" for r in speech],'encoded-speech',columns=4)
  result.update(speech_cards=len({r['cue'] for r in speech}),speech_spans=len(speech),source='forest-residents/series_v001 FR004', audio_reference='existing v002 original AAC matching source timelines', no_motion=True)
 (D/('checks-clean.json' if clean else 'checks.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(result,ensure_ascii=False),flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('--out',type=Path);a.add_argument('--clean',action='store_true');a.add_argument('--layout',action='store_true');a.add_argument('--crf',type=int,default=22)
 x=a.parse_args()
 if x.layout or x.out:
  seq,audit=build(x.clean)
  if audit:
   speech=[r for r in audit if r['tail']]; p=D/'plates'
   sheet([Image.open(p/r['image']).resize((180,320),Image.Resampling.LANCZOS) for r in speech],
    [f"{r['shot']} {r['cue'][7:]} {r['speaker']}" for r in speech],'speech',columns=4)
  if x.out:
   export(seq,x.out,x.crf);inspect(x.out,audit,x.clean)
