# 森林居民 · 翻页绘本

**当前制作入口**　先读[固定页眉与翻页规范](../TurningPages/README.md)，看[第一集确认版](FR001/header-v1/RECORD.md)。上方按原声切换旁白和题签，下方插画满框，角色气泡随纸页卷走。

[第二至第五集固定页眉版、开场合辑及复现步骤](HeaderBatch.md)

## 历史版 01–04（仅复现旧工程）

[四集开场连看，含每集第一句原声](openings.mp4) · [开书与翻页剪辑规范](../TurningPages/README.md) · [制作与验收记录](RECORD.md)

四集用同一套栗红布面精装书、烫金月牙、暖米纸和叶枝页码。片内书封随故事换画，另附同题竖版发布封面。开场合辑保留每集开书后的第一句，便于听出引子如何接上原声。

| 集名 | 原稿与开场的对应 | 时长 | 下载 |
|---|---|---|---|
| 01　团团的新家在哪儿？ | 团团找到了三棵树。三棵纸树依次从书脊边立起，接“我已经找到三棵了”。 | 4:35 | [正片](FR001/video.mp4) · [手机](FR001/phone.mp4) · [无对白字](FR001/clean.mp4) · [封面](FR001/cover.png) · [文案](FR001/发布文案.md) |
| 02　今晚谁来守着蛋？ | 夜色中的书展开，纸巢托起两枚斑点蛋，接到猫头鹰守巢的水彩画。 | 2:46.72 | [正片](FR002/video.mp4) · [手机](FR002/phone.mp4) · [无对白字](FR002/clean.mp4) · [封面](FR002/cover.png) · [文案](FR002/发布文案.md) |
| 03　谁把大家都吓跑了？ | 书封选木桶画面。三圈金色声纹呼应乌鸦的嗓门，开书后听它说大家都让路了。 | 2:31.76 | [正片](FR003/video.mp4) · [手机](FR003/phone.mp4) · [无对白字](FR003/clean.mp4) · [封面](FR003/cover.png) · [文案](FR003/发布文案.md) |
| 04　红羽毛照够了吗？ | 复用已确认的红叶开场。跟着红叶进入秋林水洼，听小啄木鸟问皮皮头顶那一撮红羽毛。 | 2:48.28 | [正片](FR004/video.mp4) · [手机](FR004/phone.mp4) · [无对白字](FR004/clean.mp4) · [封面](FR004/cover.png) · [文案](FR004/发布文案.md) |

## 打开工程

新会话先按根目录 [AGENTS.md](../../AGENTS.md) 进入，读[绘本制作手册](../../docs/production/PICTUREBOOK.md)、[对白规范](../../docs/production/SUBTITLE_SPEC.md)和[开书与翻页剪辑规范](../TurningPages/README.md)。本目录是四集完整实例，原工程与第二版试片仍可单独复现。

- 每集的 `timeline.json` 按 25 fps 记录成片帧号，从 0 起算，已含片头偏移。以 `pages[].source` 找原画，`turnBefore` 找进入该页的翻页区间，`dialogue` 找说话人、文本、拼音和画面锚点。旁白的时间保存在原集字幕，新版另由固定页眉显示旁白汉字。
- `build.py` 按本集原声、插图与脚本生成书页，`hooks.py` 负责前三集开场，第四集复用上级目录的 TurningPages 和 Woodpecker。角色气泡和三个圆点先合成在所属页，再由 `curl.py` 连同纸面一起弯曲、遮挡。页背保持干净。无对白字版保留片内书名、页码和原声。
- 新集先对照原稿选择引子，确定每页画面和声音，再重标角色与换页帧。请新建该集工程并校对第一句、转场及尾声。本工程只收录 1–4 集，不能将本集帧数、气泡坐标、画面路径或配色调整直接套到后续集。

## 复现本次导出

在独立工作副本操作，下面命令会重新生成同名成片。需完整取到[原始剧本](../../docs/story-development/forest-residents/结构化JSON/series_v001.json)、[记录中的分集输入](RECORD.md)、`StorybookMotion/Woodpecker/{src,art}` 和 `StorybookMotion/TurningPages`。使用 Linux、Python 3、NumPy、SciPy、OpenCV、Pillow、FFmpeg（含 libx264、AAC）、ffprobe、Noto Sans/Serif CJK 和 DejaVu Sans。字体路径见 build.py、covers.py 和 Woodpecker/src/paint.py。

```bash
set -e
cd StorybookMotion/ForestPages
for i in 1 2 3 4; do
  python3 build.py "$i" proof open
  python3 build.py "$i" render
  python3 verify.py "$i"
done
python3 covers.py
python3 reel.py
```

先看 tmp 下的 proof 和 start 预览，再核对导出后的 intro、speech、curl 和 still 抽帧。检查片头前三秒、纯旁白页、同页换人、气泡被页背遮挡及翻完后的下一页。每集的 checks.json 存解码、音轨一致性、文件摘要与需要复看的提示。自动检查无法替代逐句听审和真机试看。
