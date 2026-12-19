# 仓库制作工作台

跨系列剪辑先读[开书与翻页规范](StorybookMotion/TurningPages/README.md)。按本集设计三秒内的开场，按系列固定书封和内页，换画时翻页。

这是 Codex 在本仓库接单、续做和批量排期的唯一入口。工作台是仓库内的轻量队列和流程说明，不是独立剪辑软件，也不替代各系列的配音、绘图、渲染工具。

## 森林居民静态绘本制作入口

**森林居民后续制作：**以[用户认可的 FR004-v003](Outputs/2026-12-16/fr004-v003/README.md)为静态参考，根据[分集索引](README.md#森林居民分集索引)、[最新版制作规范](docs/production/PICTUREBOOK.md)相关章节和[逐字拼音规范](docs/production/SUBTITLE_SPEC.md)。采用[开书与翻页规范](StorybookMotion/TurningPages/README.md)。按本集情节在三秒内开书，随后随原声实测词时翻页换画。页内保持整幅静态水彩，不抠角色、不做角色动画或镜内运镜。对白用三个由小到大的静止圆点指向本镜说话角色，保留原配音。新绘本按[固定页眉与翻页规范](StorybookMotion/TurningPages/README.md)执行，以[《森林居民》第一集确认版](StorybookMotion/ForestPages/FR001/header-v1/RECORD.md)第 12 页为准。顶部 216 像素固定，皮皮妈妈讲述时显示一至两行汉字，其他时间显示本集标题和系列枝饰。下方插画统一满框，只有下方书页和印在页上的角色拼音气泡一起翻动。

下文 FR002 动态样片和第 7 节分层动画只用于历史或明确要求动态的任务；不适用《森林居民》当前批次。遇到冲突，以用户认可的 FR004-v003 及上述静态要求为先；其余角色连续性、配音、字幕、检查和交付规范照常执行。本段不改变其它系列。

## 新会话从这里开始

```bash
python3 workbench/workbench.py queue
python3 workbench/workbench.py show FR002-v002
python3 workbench/workbench.py check
```

上面的 FR002-v002 用于查看整集节奏和版式。角色表演另看[同集分层动作样片](Outputs/2026-12-14/fr002-motion-trial-v001/README.md)，执行[第 7 节](docs/production/PICTUREBOOK.md#7-动态水彩绘本)。实际制作时，另用 `show` 查看用户指定的任务 ID。新动态绘本先读[新会话剪辑指南](docs/production/PICTUREBOOK.md)，再按[新篇适配步骤](local/picturebook/README.md)处理本篇。

先看任务队列，再读对应 profile 的规则、剧本稿源和单集 `RECORD.md`。如任务处于审片或等待授权状态，按该状态继续；不要凭旧聊天记录或目录里“看起来最新”的文件推断进度。

## 故事系列制作流程

| profile | 用途 | 主要规则/稿源 |
| --- | --- | --- |
| `west_wind` | 《西风妈妈》16篇绘本系列，编号 WMW001–WMW016 | `docs/production/PICTUREBOOK.md`、`docs/production/WEST_WIND_VOICE_CAST.md`、`docs/story-development/mother-west-wind/结构化JSON/series_v001.json` |
| `forest_residents` | 《森林居民》20篇绘本系列，编号 FR001–FR020 | `docs/production/PICTUREBOOK.md`、`docs/production/SUBTITLE_SPEC.md`、`docs/story-development/forest-residents/结构化JSON/series_v001.json` |
| `mainline_v5` | 原100集绘本主线，编号 ep001–ep100 | `docs/production/EPISODE_WORKFLOW.md`、`02_100集剧本/用户长稿v5/结构化JSON/epNNN.json`、`docs/production/EPISODE_STATUS.md` |
| `fable_pilot` | 独立寓言试行系列 | `docs/production/FABLE_PILOT_SPEC.md`、`02_100集剧本/寓言改编试行版/结构化JSON/` |

各系列编号和标准互不覆盖。`workbench/profiles.json` 记录目录路由与必读规则；一集的真实过程和产物清单以对应工程目录里的 `RECORD.md` 为准。

## 任务队列与权限门

`workbench/tasks.json` 是**当前任务队列的唯一权威状态**。`PROJECT_STATE.json` 和各导航文档只做项目摘要，不另行维护一份详细任务历史。

- 登记或批量排期只会创建 `intake` 任务，默认 `production_authorized: false`。
- 只有明确授权后才能进入 `in_progress`。授权证据写进任务记录；“排进队列”“脚本已存在”都不等于授权。
- 生成、技术检查、人工听看、用户验收、GitHub同步、平台发布分别记录。技术检查通过不代表用户验收；仓库同步不代表发布。
- `published` 需要单独的明确发布授权和发布凭据：先运行 `authorize-publish`，实际发布后再更新状态。工作台不会替用户发布到任何平台。
- 批量任务逐集落队列，按 profile 规则顺序处理；遇到剧本、角色、声音或样片确认门时暂停，不把未确认的后续集自动开工。
- 返工创建新的版本任务，保留旧工程和交付记录。不要覆盖旧版本或删除真实素材、成片、剧本快照和验收证据。

## 任务操作

运行 `python3 workbench/workbench.py --help` 查看命令。新增单篇用 new，批量登记用 batch。返工用 --version 指定未占用的版本号。先登记明确制作授权，再按状态转换写入具体证据。授权、改状态和平台发布分别使用 authorize、set-state、authorize-publish。每次更新后运行 check。没有用户确认不要登记验收。

## 新增绘本与返工

按本书新建一个系列目录，在 profiles.json 登记唯一编号规则、JSON 和必读文件，新绘本设置 `picturebook` 为 true。每篇分配唯一 ID，返工指定新版本。先读[统一制作规范](docs/production/PICTUREBOOK.md)与[工具说明](local/picturebook/README.md)。每集按原文、口播、审音、动作分镜、分层备图、文字、动画合成顺序工作。进入审片前运行一致性检查，正式验收前须核对听审记录。当前状态只查队列，媒体证据见对应版本 RECORD。
