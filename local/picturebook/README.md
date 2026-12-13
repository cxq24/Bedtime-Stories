# 动态绘本剪辑工具

画面、声音和节奏见[新会话剪辑指南](../../docs/production/PICTUREBOOK.md)。以下命令使用 Bash，自仓库根目录运行。**制作其他故事用第一节，验证第二集原样片用第二节。** 参考工程中的路径与音轨经过单集适配，直接运行原片脚本会覆盖原有输出。

## 一、剪辑新故事

### 拿到正确的稿源

先在[工作台](../../WORKBENCH.md)查本次用户明确指定的故事和版本。[系列登记](../../workbench/profiles.json)中的 `source` 指向该书 JSON。取对应的 `episodes[].id`，核对标题、`utterances[].id`、说话人及原文。每本新绘本登记独立 profile 并设 `picturebook` 为 true。返工递增版本，已交付目录只读。

在 Python 3.12 环境安装 `local/picturebook/requirements.txt`，确认 FFmpeg 支持 libx264、AAC、FLAC、overlay，且 ffprobe 可用。下方三个变量分别来自任务记录的 source、item 和 episode_dir，赋值后执行。仅在新工程中生成一份初稿。

```bash
set -euo pipefail
: "${SOURCE:?请指定系列 JSON}" "${ITEM:?请指定故事 ID}" "${P:?请指定本次工程目录}"
mkdir -p "$P"
.venv/bin/python local/picturebook/reading.py "$SOURCE" "$ITEM" "$P/reading.json"
```

[reading.py](reading.py) 只生成待审候选。核对 `inspect` 和 `hints` 的每个位置，通读整句，查[语境纠错库](readings.json)和字典。复核后才能把该句 `context_reviewed` 设为 true。候选与语境不符时在 `exceptions` 里用十进制字位写明理由。合成替换写入 `overrides`，保留 index、original、replacement、sound 和 reason。将原文、拼音和合成专用文本分别导出供阅读。修改读音后重查音频和字幕，不可重跑初稿覆盖人工决策。

### 按顺序生成工程文件

| 结果 | 生成方式及依赖 |
| --- | --- |
| `script.snapshot.json`、`reading.json`、口播稿 | 快照取目标故事原对象，字位依据去掉不读引号的 display。不得从旧集复制台词或审校标记 |
| 原音、`audio/timeline.json`、`audio/dialogue.flac` | 从[角色库](../../03_素材与参数/角色库/manifest.json)取声线。逐句合成 tts，保留未裁原音、词边界、裁头量、停顿和混音。按样本数累计实际起止时间。混音为 48 kHz 单声道 |
| `continuity.json`、原画、`staging.json` | 先列场景、角色和关键物件状态，再为动作变化制作画面。按实际音频校准每镜起止和说话人头顶、眼睛坐标。示例见[样片分镜](../../episodes/fr002/v002/staging.json) |
| `phrasing.txt`、`subtitles.ruby.json`、`subtitles.srt`、透明图层 | 用 display 分卡，pinyin 同位置切片。每条卡记录 unit_id、speaker_id、起止帧、lines、kind、box、head、dots。时间按 25 fps 取整，上一卡不得跨入下一卡 |
| 无字母版、带字版、手机预览 | 先按整段混音长度渲染动效，再合成无字母版。将透明图层覆盖在无字母版之上，直接复制其音轨。逐卡抽查编码结果 |
| `checks/`、`RECORD.md` 与交付目录 | 保存技术检查、字典与听审资料、待查时间点及本次使用的命令。交付目录取任务记录 delivery_dir |

时间轴格式参见[样片文件](../../episodes/fr002/v002/audio/timeline.json)。根字段保留 source_path、duration_s、reading_sha256、mix_sha256、units。每段保留 unit_id、speaker、speaker_id、source_text、display、text、voice、start_s、end_s、trim_start_s、boundaries、source_mp3、hash。这里的 `text` 是 **tts**。原音和稿源路径相对仓库根目录，三个指纹分别对读音文件、混音文件和逐句原音文件的实际字节计算 SHA-256。

Edge-TTS 词起点按 `start_s + offset / 10000000 − trim_start_s` 换算为秒。样片用词内等分来估计单字时间，尽量在词边界分卡。卡首最多领先首字约 65 ms，与单元起点相比最多提前约 45 ms，末卡可留约 70 ms，下一段开口前清空。听到错位时重新定位，不能按整句字数平均分时间。

### 换故事前逐项改掉样片专用设置

优先在本集工程中适配脚本。共用工具若需扩展，应保留旧版回归测试。使用其他剪辑软件时也按同一份口播表、镜头表和文字卡时间合成。

| 参考文件 | 必须核对的差异 |
| --- | --- |
| [prepare.py](../../episodes/fr002/v002/prepare.py)、[voice.py](../../episodes/fr002/v002/voice.py) | 前者内置第二集的文字修订。后者复用 v001 的 WAV、时间槽和 23 段声音，只重录 5 段。新故事要从新录音生成整条时间轴。不能沿用第二集时间槽或批量确认读音 |
| [motion.py](motion.py) | 改为本篇图片路径和本次混音时长。按场景选择色调、留白与动效。第 4、8 张图的月亮位置、第 6 张图跳过眨眼、夜林星光与落叶均属于本例。其他故事先看画面再选择 |
| [bubbles.py](bubbles.py) | 改字体路径、角色 ID 到配色的映射、头顶留白及末镜结束时间。按实际内容重算版面。圆圆的特殊留白不可照搬。想象画面需另备插画并在对应区间叠入 `thought_layer`，本例没有想象段 |
| [render.sh](../../episodes/fr002/v002/render.sh)、[review.py](../../episodes/fr002/v002/review.py)、[listen.py](../../episodes/fr002/v002/listen.py) | 更新输入输出路径、集号、版本和抽帧时刻。根据实际卡数生成接触表，试听从本集成片按疑难词位置截取。禁用旧缓存，不复用 164.68 秒片长或固定 100 卡的布局 |

## 二、在隔离副本复查 FR002 v002

只需参考风格时，直接看[交付目录](../../Outputs/2026-12-14/fr002-v002/README.md)。要验证程序能否复现，可在含以下历史提交的仓库执行本段。它从固定提交提取必需文件，包含 v001 的图、字体、原音与 v002 的修订录音，完整缓存不需要重新请求配音。需要 Python 3.12、venv、FFmpeg、ffprobe 和依赖包来源。若浅克隆没有该提交，先取得对应版本。

```bash
set -euo pipefail
ref=cd3c36bd7ad99ffff7bdc0b950baa39f19c20290
box=$(mktemp -d)
echo "$box"
git archive "$ref" local/picturebook local/requirements-lock.txt \
  episodes/fr002/v001 episodes/fr002/v002 \
  docs/story-development/forest-residents/结构化JSON/series_v001.json | tar -x -C "$box"
cd "$box"
python3.12 -m venv .venv
.venv/bin/python -m pip install --no-cache-dir -r local/picturebook/requirements.txt
.venv/bin/python -m pip check
.venv/bin/python local/picturebook/test_reading.py
P=episodes/fr002/v002
.venv/bin/python local/picturebook/gate.py "$P"
cp "$P/subtitles.ruby.json" original.json
cp "$P/subtitles.srt" original.srt
.venv/bin/python "$P/voice.py"
.venv/bin/python local/picturebook/bubbles.py "$P" layers
cmp original.json "$P/subtitles.ruby.json"
cmp original.srt "$P/subtitles.srt"
.venv/bin/python local/picturebook/motion.py "$P" frames --samples
.venv/bin/python local/picturebook/gate.py "$P"
```

预期为 3 项测试通过、28 句、537 个汉字、100 卡，两次 cmp 均无差异。`frames/` 有 19 段共 38 张底图预览，`layers/` 有文字层和圆点入场图。底图预览仅供定位，正式切点和叠化以视频为准。

如需从头重渲染，**留在上面的副本中**继续执行。命令会在副本内生成并检查双版视频、试听、手机预览。不同 FFmpeg 版本可能产生不同的编码字节，应比较时长、图像、声音和字幕。

```bash
test "$PWD" = "$box" && USE_EXISTING_BASE=0 bash episodes/fr002/v002/render.sh
```

样片技术基准为 4117 帧，视频 164.68 秒，音轨约 164.66 秒。可对照[技术记录](../../episodes/fr002/v002/checks/technical.json)与[逐卡画面](../../episodes/fr002/v002/checks/all-cards.jpg)。旧样片的正式审校记录未齐，检查审片数据即可。

## 三、检查当前故事

从实际仓库根目录运行。将 P 设为需要检查的工程目录。审片阶段只运行第一条，正式验收前再运行第二条。

```bash
.venv/bin/python local/picturebook/gate.py "$P"
.venv/bin/python local/picturebook/gate.py "$P" --release
```

第一条检查原稿、字位、音频文件指纹、合成词边界、字幕及气泡结构。第二条还要求 checks/listening.json。缺少字典依据或实际核听证据就会返回非零。新绘本进入 user_review 运行前者，进入 accepted、synced、published 运行后者。GitHub 试剪同步单独记录，不能冒充用户验收。平台发布还须明确授权。

听审文件根字段为 reviewer、dictionary_edition、full_watch、reading_sha256、mix_sha256、ruby_sha256 和 units。每个句 ID 下保存 heard、screen 两个复核结果，words 对应每个 inspect 和 hints 原文位置，保存 reading、sense、reference、heard。参考证据应写清字典字头与义项。工具只能检查记录是否完整，审核人必须真正听看，禁止批量预填通过。
