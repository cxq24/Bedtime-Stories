# FR002 v001｜制作记录

- **稿源：** `docs/story-development/forest-residents/结构化JSON/series_v001.json` 中 FR002《今晚谁来守着蛋？》。依据 Clara Dillingham Pierson《Among the Forest People》(1898) 自行改写；本次沿用稿源台词，不改写正文。原作：https://www.gutenberg.org/ebooks/34971。
- **授权范围：** 用户明确要求制作森林居民第二至第五集，即 FR002–FR005。此授权不包含平台发布；本集未发布。
- **对白与音频：** 28个对白单元，音轨总长 164.6624 秒，Edge-TTS 合成并按 WordBoundary 对齐，48kHz 单声道，片尾约8秒留白。已确认角色沿用角色库声线。新增试听声线：猫头鹰爸爸：en-US-AndrewMultilingualNeural（试听待用户确认）；猫头鹰妈妈：en-US-EmmaMultilingualNeural（试听待用户确认）；圆圆：zh-TW-HsiaoChenNeural（试听待用户确认）。新角色声线仍待用户试听确认。
- **画面与连续性：** 11个静态绘本镜头，竖屏裁切至1080×1920；按分镜保留主要场景与道具连续性。镜头接触表已检查，明显角色身份、道具或分格构图错误已替换并重渲染。接触表：`Outputs/2026-12-13/fr002-v001/contact_sheet.png`。连续性记录：`continuity.json`。
- **字幕：** 90张逐字拼音卡，无角色名标题；交付 `subtitles.ruby.json`、`subtitles.srt` 和 `episode.ass`。拼音为自动生成；多音字、轻声及与音频的逐句核校待人工完成。
- **成片：** 带气泡与拼音版 `FR002_v001.mp4`；无气泡母版 `FR002_v001_clean.mp4`。两版均为 H.264/AAC、1080×1920、25fps、48kHz，时长约 164.662 秒。
- **技术检查：** 两个MP4均完整解码通过；ffprobe参数检查通过；镜头接触表和封面已检查。用户听审、拼音逐句人工复核及最终验收待完成。工作台状态：`user_review`。
- **工程文件：** `series_v001.json` 为本篇稿源快照；`script.snapshot.json`、`storyboard_plan.json`、`storyboard.json`、`continuity.json`、`voice_cast.json`、`audio/`、`images/`、`fonts/`、`checks/` 保存制作输入与记录。共享合成脚本 `local/legacy/fr002-fr005-v001/synthesize_forest_episodes.py`；共享渲染脚本 `local/legacy/fr002-fr005-v001/render_forest_episode.py`。
- **交付目录：** `Outputs/2026-12-13/fr002-v001/`，包括两版成片、封面、镜头总览、对白音频、发布文案草稿和说明文件。
- **平台发布：** 未发布。
