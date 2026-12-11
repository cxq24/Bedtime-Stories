# FR001 v001 工程

《团团的新家在哪儿？》完整配音绘本视频工程，供复核和再渲染使用。

## 输入与脚本

- `series_v001.json`：当前唯一系列稿源的只读快照。正文来自 `docs/story-development/forest-residents/结构化JSON/series_v001.json`，本次脚本内容未经改写。
- `synthesize_full.py`：逐句合成普通话角色音频；`render_full.py`：依实测时间轴输出带拼音版和无气泡版。
- `images/`：22张按镜号编号的竖屏场景图；`storyboard_plan.json`、`storyboard.json`与`continuity.json`记录镜头和连续性。
- `audio/phrases/`：逐句MP3及词边界元数据；`audio/dialogue.mp3`与`audio/timeline.json`是本次混音与时间轴。
- `fonts/`：字幕排版字体及许可；`checks/`保留提示词来源、拼音待审状态与技术记录。

## 本地再渲染

需要 Python、`ffmpeg` 和 `requirements.txt` 中的包。先生成音频（已存音频可直接沿用），再渲染两版：

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python synthesize_full.py
python render_full.py
python render_full.py --clean
```

结果输出到 `build_output/`。不要把重新生成的音轨或画面写回唯一稿源；任何新的台词或版本须按仓库工作台另立版本。

本集完整人工听审和用户验收仍待完成。
