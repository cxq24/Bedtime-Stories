# 森林居民 · 翻页绘本

**版本提示**　故事库的 V7.1 文稿含新开场与故事寄语。本目录已交付的影片、配音及工程仍对应[历史正文](../../docs/story-development/forest-residents/结构化JSON/series_v001.json)，仅按原记录复现。

[全 20 集成片、封面与文案](../../剪辑素材库/森林居民/README.md) · [故事库](../../故事库/森林居民/README.md) · [系列工具](tools/)

按集号进入 FR001–FR020。每集 README 提供当前正片和交付记录。第 1–10 集统一使用[窄边版 header-v6](FR001/header-v6/RECORD.md)，第 11–20 集仍指向旧版。第 1–4 集外层的 video.mp4 和 phone.mp4 是原下载地址，须与当前高清版和手机版逐字节相同。旧版视频、无字版和原时间线收在各集的 initial-v1。新集只保留版本目录和分集导航。

**快速核对**　打开第 1–4 集任一正片，到 00:07.5 可看到页眉中的旁白。角色说话时，顶部换成本集题签，气泡留在下方书页上。更新这四集时，同步原下载地址，暂存后运行 `python3 StorybookMotion/catalog.py check` 核对。

[当前 20 集发布物](../../剪辑素材库/森林居民/README.md)随各集存入对应的发布目录（第 1 集为 publish-v2，其余为 publish-v1），含独立水彩封面、可编辑排版及抖音、B站、微信视频号文案。按发布标题取用，原片片名保留。历史 RECORD、旧封面脚本和原交付包仅对应当时版本。独立封面只用于发布，片内保留原书名。

[第四集](FR004/README.md)包含早期水彩工程与两版翻页试片，[第十九集](FR019/README.md)包含《第一片雪》动画试片。历史试片放在对应集的 legacy 下，不能作为当前剪辑模板。

**当前制作入口**　先读[固定页眉与翻页规范](../TurningPages/README.md)，看[第一集尺寸确认版](FR001/header-v6/RECORD.md)和[页内母版](FR001/header-v1/RECORD.md)。上方按原声切换旁白和题签，下方插画满框，角色气泡随纸页卷走。

[第二至第五集固定页眉版、开场合辑及复现步骤](HeaderBatch.md)

[第六至十集的开场、用图与原声](HeaderBatch.md#第六至十集)

## 第 1–10 集的窄边版（当前 V6）

第一集确认的书框尺寸为 954 × 1696，画布为 1080 × 1920，左上角为 (62, 164)。第 2–10 集只调整整书尺寸与位置，复用本集固定页眉母版及其最终混音。各集的 header-v6 统一表示版式，历史版本号不必补齐。新剪辑采用[相同几何参数](../TurningPages/README.md)，不要再叠一层纸边。

在独立副本的本目录复现。备好本集 header-v1 下的高清、手机版、时间线与检查记录，第 1–4 集还需要 initial-v1/video.mp4 对照原声。目标版本目录需为空。以下用第 2 集举例。

```sh
mkdir -p tmp
python3 tools/page_margin.py 2 header-v6
python3 tools/audit_margin.py 2 tmp header-v6
```

## 第 1–4 集的留白版（历史 v2）

[第一集](FR001/header-v2/RECORD.md) · [第二集](FR002/header-v2/RECORD.md) · [第三集](FR003/header-v2/RECORD.md) · [第四集](FR004/header-v2/RECORD.md)

在独立副本中以 header-v1 高清成片为输入，保留原音轨及每一帧的相对位置。新建空的目标版本目录后，在本目录执行 `python3 tools/page_margin.py 1 header-v2` 和 `python3 tools/audit_margin.py 1 tmp header-v2`，数字换成对应集号。生成器拒绝覆盖成片。复核脚本还需要 initial-v1 的原片和 header-v1 的手机预览、时间线及检查记录。仅供复现历史文件。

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
