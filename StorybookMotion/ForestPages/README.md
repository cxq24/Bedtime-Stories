# 森林居民 · 翻页绘本

**当前制作入口**　先读[固定页眉与翻页规范](../TurningPages/README.md)，看[第一集确认版](FR001/header-v1/RECORD.md)。上方按原声切换旁白和题签，下方插画满框，角色气泡随纸页卷走。

[第二至第五集固定页眉版、开场合辑及复现步骤](HeaderBatch.md)

## 原声和时间线依赖

第一轮四集的工程、音轨和时序仍供固定页眉版读取。原始输入和技术证据见[制作记录](RECORD.md)。旧版无法用作新片样式参考。需要还原生成过程时在独立副本执行以下步骤。

## 复现第一轮工程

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
