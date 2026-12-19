# 森林居民 · 第一片雪

[返回第十九集](../../README.md) · [原工程包](FirstSnow-project.zip) · [动画版](films/FirstSnow.mp4)　[拼音跟读版](films/FirstSnow-read.mp4)　[手机预览](films/FirstSnow-mobile.mp4)

竖屏 9∶16，58.60 秒，25 帧/秒。两个主版本均为 720 × 1280，手机预览为 432 × 768。可用本地播放器直接打开。此目录为独立试片，所有输入、程序与成片在目录内自足。

## 镜头与表演

| 成片位置 | 动作与声音 |
| --- | --- |
| 00–03 秒 | 精装书打开，雪松和林中一家立起来。第 2.52 秒切入小松鸡的近景，雪花在第 3 秒落到喙上。 |
| 03–14 秒 | 小松鸡向上看，抬头时头部先动，胸口随后挺起。雪晶化成水珠，下一片雪压弯草叶，草叶慢慢停住。 |
| 14–21 秒 | 妈妈低头回答。小松鸡正面看雪，转向父母追问。 |
| 21–31 秒 | 爸爸迈向灌木，低头看空地，再从侧面换到回头的姿势招呼大家。 |
| 31–39 秒 | 小松鸡交替迈步，脚边扬起雪粉。回头时先看到自己的小脚印，再看到妈妈的大脚印。 |
| 39–45 秒 | 小松鸡蓄力抬腿，够向大脚印，脚落下后身体前倾，展开翅膀，补一步才站稳。 |
| 45–49 秒 | 妈妈低头安慰，小松鸡抬头回应。 |
| 49–58.6 秒 | 看松枝和干叶。小松鸡走进爸妈中间，歪着头听轻微的沙响。 |

## 素材与处理

- 角色和开场画取自原仓库的三张身份图及 FR019 v001 原画 01。原声来自 original-dialogue-aac.m4a。五个文件的仓库位置、版本和哈希见 [来源表](art/sources.json)。
- 三幅新环境画由原画引导生成。path 是林间小径，field 是侧向行走用的雪地，den 是灌木内部。鸟的形象直接来自设定图。立体书为透视投影的纸页与树片。角色是分层关节动画，大角度转身由不同姿势切镜完成，喙部跟随对应角色的语音能量。近景有原始分辨率与剪纸关节的限制。
- 原录音从成片第 2 秒开始，保留前 56.32 秒，未重新配音，未改变语速、音高和停顿。第一句实际发声约在成片第 3.05 秒。art/effects.wav 为独立音效，含开书声、脚步、风声、羽毛和干叶摩擦声。没有背景音乐。
- 拼音取自恢复资料中的早期草稿，时间已换算到成片帧，见 [字幕](art/cues.json)。正式发布前宜再校对轻声、多音字和声调。试片没有改变正式剧集、历史试片或任务状态。

## 重新渲染

仅观看不需要安装依赖。工程已包含原有绘本程序中需要的基础绘图和字幕函数，放在 base/source。src/actors.py 管理关节、头部、眼睛与脚爪。src/film.py 编排角色、足迹、镜头和雪景。src/opening.py 管理片头。src/audio_mix.py 生成音效并混入原声。

在本目录使用 Python 3.12、FFmpeg、ffprobe、Noto CJK 和 DejaVu Sans。字体路径按 Debian 系统设置，可在 base/source/render.py 内调整。以下命令会覆盖本目录的同名输出。review 仅作中间渲染缓存。

```bash
python -m pip install -r src/requirements.txt
python -B src/export.py
ffmpeg -v error -y -i films/FirstSnow.mp4 -vf scale=432:768 -c:v libx264 -preset veryfast -threads 3 -crf 22 -maxrate 850k -bufsize 1300k -movflags +faststart -c:a aac -b:a 96k films/FirstSnow-mobile.mp4
python -B src/verify.py
```

[检查报告](checks.json) 记录解码、时长、帧数、原声对齐相关系数、快速起播和成片哈希。
