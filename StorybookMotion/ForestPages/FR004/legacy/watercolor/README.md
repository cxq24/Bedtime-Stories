# 森林居民 第 4 集《红羽毛照够了吗？》

[返回第四集](../../README.md) · [水彩旧版](films/FR004-read.mp4) · [无字幕版](films/FR004-art.mp4) · [手机预览](films/FR004-phone.mp4) · [原工程包](FR004-project.zip)

微动态水彩绘本 · 竖屏 9∶16 · 历史审片工程。art 和 src 仍供翻页版使用。

## 如何观看

成片单独交付。FR004-read.mp4 含汉字与逐字拼音，FR004-phone.mp4 是同一版的小文件。FR004-art.mp4 保留书封和配音，移除了正文字幕。时长均为 2 分 48 秒 9 帧，25 fps。片头从书封进入插画，第一张拼音卡在第 3 秒出现。

## 画面和声音

- 底稿取自 cxq24/Bedtime-Stories 的 FR004 v003。19 张整画、原始中文 AAC 和 93 条拼音卡的来源及校验值见 art/manifest.json。
- 新增的 art/peers.png 和 art/veins.png 为 AI 辅助生成的整幅插画，分别用于低头辨认三枚枫叶和观察残叶叶脉。原有插图与人物未被覆盖。镜头只对整幅画取景，角色动作通过相邻画面表达。
- 原配音前补 53 帧时间，未变调或变速。另混入翻页、树叶、水面和铅笔拟音。原声单轨在 art/dialogue-aac.m4a。片尾用原录音最后的留白收书。
- 3 秒为第一句，约 1 分 01 秒一起观察红叶，1 分 32 秒出现铅笔轮廓，1 分 58 秒进入叶脉特写，2 分 26 秒开始等待黄叶落下。
- 字幕继承逐字读音和出入帧。少数近景改为下方排版以保护视线，三枚枫叶的特写合并为单行。无新录旁白。

## 本地重建

用 Python 3.12、FFmpeg 7 和 ffprobe，安装 Noto CJK 常规黑体、粗宋体和 DejaVu Sans。默认字体路径为 Debian 布局，可调整 src/paint.py 和 src/ruby.py。打开此目录后运行以下命令。

```sh
python -m pip install -r requirements.txt
python src/render.py
python src/sound.py
python src/ruby.py
python src/package.py
python src/check.py
```

review 只存放临时文件，成片和核验记录写入 films。重建无需访问仓库其他目录。相同文件名将被重建，保留旧版请另存一份。检查包括全部拷贝解码、帧数、音轨时长、封装、源文件校验以及手机成片每张字幕中间帧与无字幕版对比。

镜头顺序与取景中心在 src/camera.py，时间均以原声起点为零。翻书透视在 src/book.py，水面、树梢、光照、叶片轨迹和纸上笔迹在 src/motion.py，拼音卡在 src/ruby.py。封面和红叶的基础绘制沿用 StorybookMotion 早期试片代码并在本工程内修改。
