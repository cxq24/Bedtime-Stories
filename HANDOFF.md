# 会话交接入口

新会话请从[仓库工作台](WORKBENCH.md)开始，并以 [`workbench/tasks.json`](workbench/tasks.json) 为当前任务状态。运行：

```bash
python3 workbench/workbench.py queue --active
python3 workbench/workbench.py check
```

## 当前需要记住的决定

- 《西风妈妈》最新制作：WMW016 v001《小乌龟怎么先到了？》，技术制作完成、等待用户审片；用户授权的WMW006–WMW016已全部制作并同步仓库。完整听审与用户验收仍待完成。
- 原100集v5主线最新完成ep063 v001；ep064只是候选，尚未获制作授权。
- 寓言试片fable001 v001已完成，等待用户审看；它与前两条线独立编号。
- 《西风妈妈》角色声音已确定。旁白是皮皮妈妈；角色音色见[角色配音清单](docs/production/WEST_WIND_VOICE_CAST.md)。小鳟鱼已确认B方案：Edge-TTS `zh-TW-HsiaoYuNeural`，rate `+5%`、pitch `+0Hz`；不要重新询问是否定稿。

逐集制作、技术检查、人工听看、用户验收、GitHub同步与平台发布状态，以队列链接到的单集 `RECORD.md` 和对应交付说明为准。不要从旧版交接文档摘录进度。
