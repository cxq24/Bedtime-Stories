# 仓库制作工作台

**V7.1 故事稿**　森林居民和五个皮皮系列的当前正文在各系列的 series_v002.json。任务编号里的版本指制作任务，旧成片按原记录回查。重制时另建任务，保留旧声轨、时间轴和验收记录。

[剪辑素材库](../剪辑素材库/README.md)按系列和集号查成片。新交付后按[归档步骤](../StorybookMotion/README.md#交付后更新剪辑素材库)更新两套索引。

故事创作、改稿、原画和原声先读[故事与素材 Skill](../.agents/skills/bedtime-story-studio/SKILL.md)。视频剪辑、模板、页眉、封面排版、导出及成片验收统一从 [StorybookMotion](../StorybookMotion/README.md) 进入。

## 选书与归档

改写之前查[已用故事库](../故事库/README.md)。新系列按[选书流程](../.agents/skills/bedtime-story-studio/references/library.md)核对原作和全季主角分配。故事正文或主题更新后，运行以下命令维护只读阅读稿。

```sh
python3 .agents/skills/bedtime-story-studio/scripts/library.py build
python3 .agents/skills/bedtime-story-studio/scripts/library.py check
```

## 新系列从改写到分镜

前期稿按系列 JSON 的 `episodes[].utterances` 和 `handoff` 维护，未投产的篇目没有单集工程。改稿后重建故事库，再运行 [剪辑 Skill](../StorybookMotion/.agents/skills/storybook-motion-editor/SKILL.md) 的检查。单集导出用于制作准备。首次出图前须按手册补齐逐镜道具状态和身份锚点，实际声音、读音卡、词时与插画验收后再按授权进入剪辑。

```sh
python3 workbench/workbench.py show SW001-v001 --stage editing
python3 StorybookMotion/.agents/skills/storybook-motion-editor/scripts/prepare.py --check-all
python3 StorybookMotion/.agents/skills/storybook-motion-editor/scripts/prepare.py SW001
```

## 森林居民

[分集索引](../README.md#森林居民分集索引) · [故事与素材手册](../docs/production/PICTUREBOOK.md) · [制作交接](../StorybookMotion/HANDOFF.md) · [视频与实例](../StorybookMotion/ForestPages/HeaderBatch.md)

## 新会话从这里开始

```bash
python3 workbench/workbench.py queue
python3 workbench/workbench.py show FR005-v001 --stage story
python3 workbench/workbench.py show FR005-v001 --stage editing
python3 workbench/workbench.py check
```

show 不带 --stage 时显示完整任务，指定阶段时只列对应文档。实际接手时填入目标任务 ID。根据请求选择 profile 的 story_reads 或 editing_reads，完整制作依次读取两组。required_reads 仅保留共同入口。

先看任务队列，再读对应 profile 的规则、剧本稿源和单集 `RECORD.md`。如任务处于审片或等待授权状态，按该状态继续；不要凭旧聊天记录或目录里“看起来最新”的文件推断进度。

## 故事系列制作流程

| profile | 用途 | 主要规则/稿源 |
| --- | --- | --- |
| `west_wind` | 《西风妈妈》16篇绘本系列，编号 WMW001–WMW016 | `docs/production/PICTUREBOOK.md`、`docs/production/WEST_WIND_VOICE_CAST.md`、`docs/story-development/mother-west-wind/结构化JSON/series_v001.json` |
| `forest_residents` | 《森林居民》20篇绘本系列，编号 FR001–FR020 | `docs/production/PICTUREBOOK.md`、`docs/production/SUBTITLE_SPEC.md`、`docs/story-development/forest-residents/结构化JSON/series_v002.json` |
| `mainline_v5` | 原100集绘本主线，编号 ep001–ep100 | `docs/production/EPISODE_WORKFLOW.md`、`02_100集剧本/用户长稿v5/结构化JSON/epNNN.json`、`docs/production/MAINLINE_V5.md` |
| `fable_pilot` | 独立寓言试行系列 | `docs/production/FABLE_PILOT_SPEC.md`、`02_100集剧本/寓言改编试行版/结构化JSON/` |
| `pipi_sunset` | 《皮皮的日落愿望》14 篇，编号 SW001–SW014 | [系列设计](../docs/story-development/pipi-sunset/README.md) · [稿源](../docs/story-development/pipi-sunset/结构化JSON/series_v002.json) |
| `pipi_notebook` | 《皮皮的自然发现簿》16 篇，编号 ND001–ND016 | [系列设计](../docs/story-development/pipi-notebook/README.md) · [稿源](../docs/story-development/pipi-notebook/结构化JSON/series_v002.json) |
| `pipi_journeys` | 《皮皮的奇妙旅行》12 篇，编号 JT001–JT012 | [系列设计](../docs/story-development/pipi-journeys/README.md) · [稿源](../docs/story-development/pipi-journeys/结构化JSON/series_v002.json) |
| `pipi_river` | 《皮皮和河岸边的朋友》10 篇，编号 RB001–RB010 | [系列设计](../docs/story-development/pipi-river/README.md) · [稿源](../docs/story-development/pipi-river/结构化JSON/series_v002.json) |
| `pipi_bluebird` | 《皮皮寻找幸福的旅程》8 篇，编号 BB001–BB008 | [系列设计](../docs/story-development/pipi-bluebird/README.md) · [稿源](../docs/story-development/pipi-bluebird/结构化JSON/series_v002.json) |

各系列编号和标准互不覆盖。`workbench/profiles.json` 记录目录路由与必读规则；一集的真实过程和产物清单以对应工程目录里的 `RECORD.md` 为准。

## 任务队列与权限门

技术通过指检查与解码通过，用户审片与验收只认实际反馈。仓库同步需核实远端，平台发布另需授权和发布凭据。单集依据见对应版本的 RECORD.md、检查记录及交付说明。

`workbench/tasks.json` 是**当前任务队列的唯一权威状态**。各导航文档只做项目摘要，不另行维护一份详细任务历史。

- 登记或批量排期只会创建 `intake` 任务，默认 `production_authorized: false`。
- 只有明确授权后才能进入 `in_progress`。授权证据写进任务记录；“排进队列”“脚本已存在”都不等于授权。
- 生成、技术检查、人工听看、用户验收、GitHub同步、平台发布分别记录。技术检查通过不代表用户验收；仓库同步不代表发布。
- `published` 需要单独的明确发布授权和发布凭据：先运行 `authorize-publish`，实际发布后再更新状态。工作台不会替用户发布到任何平台。
- 批量任务逐集落队列，按 profile 规则顺序处理；遇到剧本、角色、声音或样片确认门时暂停，不把未确认的后续集自动开工。
- 返工创建新的版本任务，保留旧工程和交付记录。不要覆盖旧版本或删除真实素材、成片、剧本快照和验收证据。

## 任务操作

运行 `python3 workbench/workbench.py --help` 查看命令。新增单篇用 new，批量登记用 batch。返工用 --version 指定未占用的版本号。先登记明确制作授权，再按状态转换写入具体证据。授权、改状态和平台发布分别使用 authorize、set-state、authorize-publish。每次更新后运行 check。没有用户确认不要登记验收。

## 新增绘本与返工

新系列在 profiles.json 登记唯一编号规则、稿源、分阶段入口和系列目录。每篇一个 ID，返工另建版本。故事、角色和音轨由原工程维护，视频交付按 [StorybookMotion](../StorybookMotion/README.md) 的路径归档。原有队列与历史记录保持不变。

## 云端准备与预检

在仓库根目录运行：

```sh
bash local/setup_cloud.sh
.venv/bin/python local/cloud_preflight.py
```

云端制作还需Edge TTS连接和可加载参考图的插画生成能力。不要将密钥或Cookie写入仓库；能力不可用时记录实际阻塞，不替换服务或声音。
