"""Render the cover and verify encoded v002 video, text, sound, and hashes."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,subprocess,sys
import numpy as np
from captions import build
from render import frame,head,N,FPS,U,T,P,ROOT,cut
O=Path(sys.argv[1]); O.mkdir(exist_ok=True,parents=True)
def run(args,**kw):return subprocess.run(args,check=True,**kw)
def dump(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cover():
 im=frame(16.96).resize((1080,1920),Image.Resampling.LANCZOS)
 font=ImageFont.truetype(str(P.parent/'v001/fonts/NotoSansCJKsc-Regular.otf'),111)
 d=ImageDraw.Draw(im); d.rounded_rectangle((147,116,933,552),radius=35,fill='#fff2d8',outline='#b58c56',width=7)
 d.rounded_rectangle((167,136,913,532),radius=26,outline='#dbbe88',width=3)
 d.text((540,285),'谁把大家',font=font,anchor='mm',fill='#4f392b')
 d.text((540,425),'都吓跑了？',font=font,anchor='mm',fill='#4f392b')
 im.convert('RGB').save(O/'cover.png',optimize=True)
def file_info(path):
 data=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)],stdout=subprocess.PIPE).stdout)
 v,a=[next(s for s in data['streams'] if s['codec_type']==k) for k in ('video','audio')]
 assert (v['codec_name'],v['pix_fmt'],v['r_frame_rate'],int(v['nb_frames']))==('h264','yuv420p','25/1',N),v
 assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',1),a
 dim=(540,960) if path.name=='watch.mp4' else (1080,1920)
 assert (v['width'],v['height'])==dim
 run(['ffmpeg','-v','error','-xerror','-threads','3','-i',str(path),'-f','null','-'])
 digest=hashlib.sha256(run(['ffmpeg','-v','error','-i',str(path),'-map','0:a','-c','copy','-f','adts','pipe:1'],stdout=subprocess.PIPE).stdout).hexdigest()
 return {'file':path.name,'format':'H.264/yuv420p + AAC mono','video_size':dim,'fps':FPS,'frames':N,'duration_s':float(v['duration']),'audio_sample_rate':48000,'audio_duration_s':float(a['duration']),'aac_adts_sha256':digest,'sha256':sha(path),'bytes':path.stat().st_size,'full_decode':True}
def cards():
 cap=build(P,head); cards=cap.cues
 mid=[(c['start']+c['end'])//2 for c in cards]
 expr='+'.join(f'eq(n,{n})' for n in mid)
 cmd=['ffmpeg','-v','error','-threads','3','-i',str(O/'FR003_v002.mp4'),'-vf',f"select='{expr}',scale=540:960:flags=lanczos",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','pipe:1']
 pp=subprocess.Popen(cmd,stdout=subprocess.PIPE)
 scores=[]; sheet=Image.new('RGB',(180*9,337*((len(cards)+8)//9)),'#e9e2d3')
 dr=ImageDraw.Draw(sheet)
 for i,(c,n) in enumerate(zip(cards,mid)):
  raw=pp.stdout.read(540*960*3); assert len(raw)==540*960*3
  actual=Image.frombytes('RGB',(540,960),raw)
  render=frame(n/25)
  for part,xy in cap.patches(n):render.alpha_composite(part,xy)
  x,y,x1,y1=[round(a/2) for a in c['box']]
  a=np.array(actual.crop((x,y,x1,y1)),dtype=np.float32)
  b=np.array(render.convert('RGB').crop((x,y,x1,y1)),dtype=np.float32)
  mae=float(np.mean(np.abs(a-b))); assert mae<8.5,(c['id'],n,mae)
  scores.append({'id':c['id'],'frame':n,'mean_rgb_error':round(mae,4)})
  sx=i%9*180;sy=i//9*337;sheet.paste(actual.resize((180,320),Image.Resampling.LANCZOS),(sx,sy));dr.text((sx+3,sy+321),f'{i+1}  {n/25:.2f}s',fill='#332c25')
 assert pp.wait()==0 and len(scores)==len(cards)
 sheet.save(P/'checks/all-cards.jpg',quality=81,optimize=True)
 return scores
def listening_excerpt():
 choices=[(5,'挑豆子/哪儿/另一个'),(7,'倒扣/空木桶/晾干/闷闷'),(11,'扑棱/碰倒/草缝'),(19,'藏/卷叶/石缝/捡回来'),(25,'重新/空小碟'),(28,'一会儿/一声/啄')]
 tracks=[]; total=0; lines=['# 第三集听音卡','','以下均从本版成片音轨截取，供听审。技术对齐不能替代听辨和字典实查。','','| 试听起点 | 正片区间 | 读音重点 |','| --- | --- | --- |']
 for j,(n,msg) in enumerate(choices):
  u=U[n-1]; a=max(0,u['start_s']-.10); b=u['end_s']+.16
  tracks.append(f"[0:a]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS,apad=pad_dur=0.35[s{j}]")
  lines.append(f'| {total:.2f} 秒 | {a:.2f}–{b:.2f} 秒 | {msg} |')
  total+=b-a+.35
 filt=';'.join(tracks)+';'+''.join(f'[s{i}]' for i in range(len(tracks)))+f'concat=n={len(tracks)}:v=0:a=1[out]'
 run(['ffmpeg','-v','error','-y','-i',str(O/'FR003_v002.mp4'),'-filter_complex',filt,'-map','[out]','-c:a','libmp3lame','-b:a','96k',str(O/'readings.mp3')])
 (O/'听音卡.md').write_text('\n'.join(lines)+'\n')
cover()
infos=[file_info(O/n) for n in ['FR003_v002.mp4','FR003_v002_clean.mp4','watch.mp4']]
assert len(set(i['aac_adts_sha256'] for i in infos))==1
scores=cards()
listening_excerpt()
for f in ('subtitles.srt','subtitles.ruby.json'):
 (O/f).write_bytes((P/f).read_bytes())
dump(P/'checks/technical.json',{'status':'review_only','render_canvas':[540,960],'files':infos,'all_encoded_cards':scores,'max_mean_rgb_error':max(x['mean_rgb_error'] for x in scores),'official_identity_source':'官方角色表裁切；非逐帧人工合格签收','note':'一致性与解码检查非完整听看或用户验收'})
(P/'checks/审片待查.md').write_text('''# 审片待查
- 实际使用 27 句同音色 Edge-TTS 新录、2 句经原输入与声线参数核对的灰灰原音；灰灰新录请求未返回可用音频。未改变任何声线。新混音及动作、字幕时间均按这些实际音频重排。
- 本版粗口型以实测词边界控制，不是音素级对齐。用于审片；未做完整人工听看和指定版《新华字典》逐项实查。小乌鸦为原角色库的候选音色，不等于用户确认。
- 建议核看 重点时间由本集 [staging.json](../staging.json) 的 beats_absolute_s 记录。先看三次啄击到木桶停止，再核对矮枝找豆、合推、递接空碟以及结尾轻啄。
- 道具动画采用二维切层。未将耳姿、拾豆细节、干净的逐帧遮挡与所有跨镜状态标为合格。未验收、未发布。
''')
print(f'{len(scores)} cards, max MAE {max(x["mean_rgb_error"] for x in scores):.3f}')
