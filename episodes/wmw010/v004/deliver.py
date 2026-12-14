"""Assemble the specified paired videos, preview, captions and review evidence."""
from pathlib import Path
import json,shutil,subprocess as sp,sys,numpy as np
P=Path(__file__).resolve().parent;R=P.parents[2];D=R/'Outputs/2026-12-15/wmw010-v004';D.mkdir(exist_ok=True,parents=True);WORK=R/'work/wmw010-v004'
sys.path.insert(0,str(R/'local/picturebook'))
from reading import read,write,digest
for src,dst in [('full.mp4','WMW010_v004.mp4'),('full_clean.mp4','WMW010_v004_clean.mp4'),('sample.mp4','动作与气泡样段.mp4')]:shutil.copy2(WORK/src,D/dst)
sp.run(['ffmpeg','-v','error','-y','-i',str(D/'WMW010_v004.mp4'),'-vf','scale=540:960:flags=lanczos','-c:v','libx264','-threads','2','-preset','veryfast','-crf','23','-c:a','copy','-movflags','+faststart',str(D/'watch.mp4')],check=True)
for name in ['cover.jpg','subtitles.srt','subtitles.ruby.json','口播稿.md','发布文案.md','rig.json','continuity.json','staging.json']:
 shutil.copy2(P/name,D/name)
tl=read(P/'audio/timeline.json');chunks=[];cursor=0;md=['# 重点读音试听','','这些是本次成片所用音轨的实际片段，用于核听；尚未认证实际发音。新华字典版次与义项实查待完成。','']
for title,a,b,reading in [('干叶',47.7,51.2,'gān yè，干燥的叶片；显示干，合成用甘'),('还得',54.48,58.4,'hái děi，仍然必须；保留得字送读'),('补给你',88.35,92.3,'bǔ gěi nǐ，补偿给对方，给读gěi'),('数了数',106.4,110.8,'shǔ le shǔ，逐一清点；显示数，合成用鼠'),('两处短卡',82.9,85.0,'83.28–83.76秒把榛子仅0.48秒；另一处107.76–108.24秒，待审阅读节奏')]:
 raw=sp.check_output(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',str(P/'audio/dialogue.flac'),'-f','f32le','-'])
 arr=np.frombuffer(raw,'<f4');chunks.extend([arr,np.zeros(24000,dtype='<f4')]);md+=['- '+title+f'：成片 {a:.2f}–{b:.2f}s；试听 {cursor:.2f}–{cursor+len(arr)/48000:.2f}s。'+reading];cursor+=len(arr)/48000+.5
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','-','-c:a','libmp3lame','-b:a','160k',str(D/'readings.mp3')],input=np.concatenate(chunks).astype('<f4').tobytes(),check=True)
(D/'听音卡.md').write_text('\n'.join(md)+'\n')
from review import check
result=check()
(D/'README.md').write_text('''# 西风妈妈第十集｜树洞里的榛子去哪儿了？｜v004

本次重剪保留原定稿22句、381个汉字和已确认的角色声线。旧版保留；本版按远端最新分层动作规范重排口播与分镜，修正空筐、旧巢、两片叶和三颗新榛子的连续性。

- `WMW010_v004.mp4`：1080×1920带字主片，汉字与逐字拼音，人物圆/椭圆气泡、三个连接点，旁白固定正方形。
- `WMW010_v004_clean.mp4`：同画面同音轨无字母版。
- `watch.mp4`：540×960完整手机预览。
- `cover.jpg`：竖屏封面；`发布文案.md`含抖音、B站、微信视频号的标题、正文和标签。
- `subtitles.srt`为纯汉字副本；`subtitles.ruby.json`为可编辑逐字字幕；`口播稿.md`区分原文、显示与合成输入。
- `动作与气泡样段.mp4`覆盖28.40–59.20秒；`readings.mp3`与`听音卡.md`供核听重点读音和短卡。
- `rig.json`、`staging.json`、`continuity.json`保存动作关节、镜头、时间与物件状态；`technical.json`保存编码、音轨与逐卡检查。

片长118.84秒，25fps、H.264/yuv420p、AAC 48kHz单声道。末句后约8秒无字安静尾声，无配乐。

技术检查通过，76卡实际编码帧逐卡对照，三版完整解码，带字/无字使用同一AAC音轨。12个二维部件用于探爪、寻找、指向、拦巢、低头、振翅、收果和点头；另有一次落枝与一片线索叶的运动。大幅转身和姿势改变用同场景关键姿势承接，未实现完整行走周期或音素级口型。

本版为审片交付：新华字典版次与逐义项实查、全部实际发音核听、全片人工听看及用户验收仍待完成。两处“把榛子”卡为0.48秒，见听音卡。没有将程序检查冒写为听审通过，未作平台发布。

工程：`episodes/wmw010/v004/`。复现：仓库根目录运行 `bash episodes/wmw010/v004/render.sh`。Python依赖见 `local/picturebook/requirements.txt`。已有原音会复用；修改送读文本或声音参数后才重新请求Edge-TTS。
''')
write(D/'SHA256.json',{f.name:digest(f) for f in sorted(D.iterdir()) if f.is_file() and f.name!='SHA256.json' and f.suffix!='.zip'})
print('DELIVERED',D,flush=True)
