# 森林居民 · 翻页绘本

[全 20 集成片、封面与文案](../../剪辑素材库/森林居民/README.md) · [故事库](../../故事库/森林居民/README.md) · [系列工具](tools/)

按集号进入 FR001–FR020。每集 README 提供当前正片和交付记录。第 1–10 集的固定页眉版在各集 header-v1 下，第 11–20 集仍指向旧版。保留原有正式视频地址，避免复制大文件。

[当前 20 集发布物](../../剪辑素材库/森林居民/README.md)随各集存入 publish-v1，含独立水彩封面、可编辑排版及抖音、B站、微信视频号文案。按发布标题取用，原片片名保留。历史 RECORD、旧封面脚本和原交付包仅对应当时版本。独立封面只用于发布，片内保留原书名。

[第四集](FR004/README.md)包含早期水彩工程与两版翻页试片，[第十九集](FR019/README.md)包含《第一片雪》动画试片。历史试片放在对应集的 legacy 下，不能作为当前剪辑模板。

**当前制作入口**　先读[固定页眉与翻页规范](../TurningPages/README.md)，看[第一集确认版](FR001/header-v1/RECORD.md)。上方按原声切换旁白和题签，下方插画满框，角色气泡随纸页卷走。

[第二至第五集固定页眉版、开场合辑及复现步骤](HeaderBatch.md)

[第六至十集的开场、用图与原声](HeaderBatch.md#第六至十集)

## 原声和时间线依赖

第一轮四集的工程、音轨和时序仍供固定页眉版读取。原始输入和技术证据见[制作记录](RECORD.md)。旧版无法用作新片样式参考。需要还原生成过程时在独立副本执行以下步骤。

## 复现第一轮工程

在独立工作副本操作，下面命令会重新生成同名成片。需完整取到[原始剧本](../../docs/story-development/forest-residents/结构化JSON/series_v001.json)、[记录中的分集输入](RECORD.md)、[第四集水彩工程](FR004/legacy/watercolor/)的 src、art 和[翻页样片代码](FR004/legacy/page-tests/sample.py)。使用 Linux、Python 3、NumPy、SciPy、OpenCV、Pillow、FFmpeg（含 libx264、AAC）、ffprobe、Noto Sans/Serif CJK 和 DejaVu Sans。字体路径见 tools/build.py、tools/covers.py 和 FR004/legacy/watercolor/src/paint.py。

```bash
set -e
cd StorybookMotion/ForestPages
for i in 1 2 3 4; do
  python3 tools/build.py "$i" proof open
  python3 tools/build.py "$i" render
  python3 tools/verify.py "$i"
done
python3 tools/covers.py
python3 tools/reel.py
```

先看 tmp 下的 proof 和 start 预览，再核对导出后的 intro、speech、curl 和 still 抽帧。检查片头前三秒、纯旁白页、同页换人、气泡被页背遮挡及翻完后的下一页。每集的 checks.json 存解码、音轨一致性、文件摘要与需要复看的提示。自动检查无法替代逐句听审和真机试看。
