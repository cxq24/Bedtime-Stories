# 当前制作工具入口

原 100 集采用 v5，唯一JSON源在`02_100集剧本/用户长稿v5/结构化JSON/`。旧版剧本导出器已从当前工具集移除。

- `export_opening_scripts.py --validate-only`：校验100集v5 JSON、开场标记、逐集摘要和片头独立配图要求。
- `export_opening_scripts.py --output-dir <02_100集剧本/阅读与审校下的v5目录>`：从唯一JSON源导出合集、片头清单、100份单集Markdown和一致性报告。
- `cloud_preflight.py`：检查云端制作依赖、v5稿源、角色参考素材及004基准工程；不调用TTS或图片生成，不渲染视频。
- `setup_cloud.sh`：准备云端Python和系统依赖。

视频制作按[视频工作台](../StorybookMotion/README.md)执行。历史单集目录中的工具快照仅用于解释对应版本，不覆盖`local/`当前工具。

## 系列工具

- [故事与素材](../.agents/skills/bedtime-story-studio/SKILL.md)与[剪辑](../StorybookMotion/.agents/skills/storybook-motion-editor/SKILL.md)分开调用。
- [历史复现脚本](legacy/fr002-fr005-v001/)仅用于《森林居民》第 2–5 集 v001，保留原有输出路径。不要在含已有交付物的工作区直接运行。

## 历史参考包 · 第 001 集复现

将 ZIP 完整解压到任意可写目录，在 Codex 中打开解压后的 `Bedtime-Stories-local` 文件夹（包含 AGENTS.md 的根目录）。不要只打开 local 或 episodes 子目录。此指南的`run.py`仅用于复现第001集历史参考成片。新故事从[工作台](../workbench/README.md)按系列进入。

第一次需要安装 Python 3.12 和 FFmpeg，并通过网络下载 Python 依赖；之后使用已有素材渲染不需要访问微软。工具、素材、字体与规范均在包内。包不包含 Python/FFmpeg 安装程序、所有系统的离线 wheels、微软语音模型或图像生成模型。

### Windows

1. 安装 Python 3.12 和 FFmpeg，并将 FFmpeg 的 bin 目录加入 PATH（含 ffmpeg.exe 和 ffprobe.exe）。可以使用 `winget install -e --id Python.Python.3.12` 和 `winget install -e --id Gyan.FFmpeg`，安装后重新打开终端。FFmpeg 须支持 libx264、AAC、ass/libass、xfade。
2. 在项目根目录运行：

```powershell
py -3.12 local/setup.py
.\.venv\Scripts\python.exe local/run.py doctor
.\.venv\Scripts\python.exe local/run.py render
```

### macOS / Linux

安装 Python 3.12 与带上述功能的 FFmpeg。macOS 可用 `brew install python@3.12 ffmpeg`；Linux 使用发行版的软件包管理器。

```sh
python3.12 local/setup.py
.venv/bin/python local/run.py doctor
.venv/bin/python local/run.py render
```

路径含中文或空格可以使用；所有命令从项目根目录运行。脚本根据自身位置定位项目，不依赖 `/workspace`、`/tmp` 或系统字体路径。

### 输出目录

按[目录规范](../docs/production/DIRECTORY_SPEC.md)分开共用资料、制作工程和最终交付：

```text
02_100集剧本/                    # 唯一v5 JSON源与导出的阅读稿
03_素材与参数/角色参考图库/      # 共用角色图
episodes/epNNN/vNNN/            # 制作源、音轨、分镜、字幕、字体与检查
Outputs/北京时间日期/epNNN-vNNN/
  epNNN.mp4 / epNNN_clean.mp4
  cover.png
  发布文案.md
  README.md
```

日期目录只放单集最终文件，初始日期按北京时间任务启动日，跨天新任务建新日期。渲染中间文件和全集资料不写入Outputs。

直接取出已有交付而不重新渲染，可运行 `local/run.py export-reference`（仍使用上述虚拟环境 Python），同样会复制到当天 Outputs 下并做完整解码检查。

### 历史第一集效果

基准为 `episodes/ep001/v005/output/ep001.mp4`：99.88秒、1080×1920、25fps，晓晓 rate=-35% / pitch=-2Hz / volume=+0%，48kHz，九镜水彩静态画面，镜间0.96秒叠化，末4秒渐暗。字幕37条，汉字76px、拼音48px。独立封面只显示“晚安星光”。现有配音、音乐和混音复用；新编码视频可能因 FFmpeg 版本有字节差异，不要求 MP4 哈希完全相同。用户对完整视频的最终验收仍以 RECORD 为准。

本包保留 v005 的原始来源、许可证、技术报告和校验清单。排除 .git 历史、v003/v004 重复媒体、原Windows/Python3.10离线轮子及运行缓存，完整原仓库仍可在 GitHub 查询。

打包大小控制：包内保留完整的带字幕参考成片；未附可重新生成的参考无字幕母版 `episodes/ep001/v005/output/ep001_clean.mp4`。运行 `render` 会重新输出无字幕母版与带字幕版；`export-reference` 只复制包内已有文件。原始SHA256清单仍保留，doctor只允许这一项母版缺省，其余文件逐项校验。
