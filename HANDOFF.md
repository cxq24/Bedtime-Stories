# 会话交接入口

新会话请从[仓库工作台](WORKBENCH.md)开始，并以 [`workbench/tasks.json`](workbench/tasks.json) 为当前任务状态。运行：

```bash
python3 workbench/workbench.py queue --active
python3 workbench/workbench.py check
```

逐集制作、技术检查、人工听看、用户验收、GitHub同步与平台发布状态，以队列链接到的单集 `RECORD.md` 和对应交付说明为准。不要从旧版交接文档摘录进度。
