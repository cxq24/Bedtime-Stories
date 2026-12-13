# 仓库制作工作台

这是 Codex 在本仓库接单、续做和批量排期的唯一入口。工作台是仓库内的轻量队列和流程说明，不是独立剪辑软件，也不替代各系列的配音、绘图、渲染工具。

## 新会话从这里开始

```bash
python3 workbench/workbench.py queue
python3 workbench/workbench.py show WMW005-v002
python3 workbench/workbench.py check
```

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

## 常用命令

```bash
python3 workbench/workbench.py queue
python3 workbench/workbench.py show WMW005-v002
python3 workbench/workbench.py check
python3 workbench/workbench.py new --profile west_wind --item WMW006 --title "故事标题"
python3 workbench/workbench.py batch --profile west_wind --items WMW006,WMW007
python3 workbench/workbench.py authorize WMW006-v001 --evidence "用户于YYYY-MM-DD明确要求制作WMW006"
python3 workbench/workbench.py set-state WMW006-v001 --state script_review --evidence "已核对系列剧本和改编来源"
python3 workbench/workbench.py set-state WMW006-v001 --state ready --evidence "稿件、角色、目标和参考素材已核对"
python3 workbench/workbench.py set-state WMW006-v001 --state in_progress --evidence "授权已登记，开始制作"
python3 workbench/workbench.py authorize-publish WMW006-v001 --evidence "用户于YYYY-MM-DD明确授权发布至指定平台"
```

如果只是讨论想法，不要创建生产授权；若用户要求排队，可创建未授权任务。每次改状态后运行 `check`，并在交付时更新单集 `RECORD.md`、交付 README 和必要的简短导航摘要。

## 新增绘本与返工

按本书新建一个系列目录，在 profiles.json 登记唯一编号规则、JSON 和必读文件，新绘本设置 `picturebook` 为 true。每篇分配唯一 ID，返工指定新版本。先读[统一制作规范](docs/production/PICTUREBOOK.md)与[工具说明](local/picturebook/README.md)。每集按原文、口播、审音、分镜、文字、动效顺序工作。进入审片前运行一致性检查，正式验收前须核对听审记录。当前状态只查队列，媒体证据见对应版本 RECORD。
