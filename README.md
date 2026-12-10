# 晚安绘本馆｜项目入口

新会话和批量制作从[仓库内工作台](WORKBENCH.md)开始。它汇总任务队列、系列路由、授权门和接手命令。

```bash
python3 workbench/workbench.py queue --active
python3 workbench/workbench.py check
```

## 当前进度

- 《西风妈妈》：最新WMW005 v002，等待用户审片；用户已授权每日制作两集，从WMW006开始。
- 原100集主线：ep063 v001为最新完成；ep064是候选、未授权。
- 寓言试片：fable001 v001已制作，等待用户审看。

查看[`workbench/tasks.json`](workbench/tasks.json)获取队列状态，查看各自`episodes/.../RECORD.md`获取单集制作证据。三条线使用不同编号、剧本和制作标准；不要将它们合并计数。

## 规范与工具

- [接手规则](AGENTS.md) · [项目摘要](PROJECT_STATE.json) · [状态导航](CHANNEL_MASTER.md)
- [原100集v5制作流程](docs/production/EPISODE_WORKFLOW.md)
- [《西风妈妈》制作标准](docs/production/WEST_WIND_VIDEO_STANDARD.md)
- [角色声音清单](docs/production/WEST_WIND_VOICE_CAST.md)
- [寓言试行标准](docs/production/FABLE_PILOT_SPEC.md)

工作台可持续登记、排序和审计任务，并让Codex按profile读取正确的制作资产。它不是独立剪辑软件；视频生成仍依赖具体任务可用的TTS、图像、渲染工具和单集工程。
