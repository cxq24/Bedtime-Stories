# 文件放在哪里

平时从[故事库](../../故事库/README.md)读故事，从[剪辑素材库](../../剪辑素材库/README.md)找成片。两个目录只存阅读稿和索引，按相同的系列名、篇号互相链接。

| 内容 | 存放位置 | 维护方式 |
|---|---|---|
| 故事原稿与分镜计划 | [系列稿源](../story-development/) | 每个系列一份结构化 JSON，改完按[工作台](../../workbench/README.md#选书与归档)重建故事库 |
| 原 100 集与独立寓言 | [原剧本目录](../../02_100集剧本/) | 保留各自稿源和编号 |
| 角色、衣着、声线 | [共用素材](../../03_素材与参数/README.md) | 按角色 ID 复用，系列目录不另存角色库 |
| 单集素材与证据 | [episodes](../../episodes/) | 按集号和版本存原画、声音、词时、快照及 RECORD.md |
| 剪辑规则、模板和新成片 | [StorybookMotion](../../StorybookMotion/README.md) | 按系列、集号、版本存放，交付后[更新剪辑素材库](../../StorybookMotion/README.md#交付后更新剪辑素材库) |
| 既有交付与来源 | [Outputs](../../Outputs/) · [downloads](../../downloads/README.md) | 保留已分享地址和原始材料，新成片不重复上传到多个目录 |
| 制作规则与工具 | [专项手册](README.md) · [本地工具](../../local/README.md) | 旧版复现脚本单独放在 local/legacy 下 |
| 制作状态与目录登记 | [工作台](../../workbench/README.md) | [任务队列](../../workbench/tasks.json)记授权和状态，[系列配置](../../workbench/profiles.json)记入口和稿源 |

## 新增系列

按[故事与素材 Skill](../../.agents/skills/bedtime-story-studio/SKILL.md)处理选书、改写、分镜和配音准备。用[剪辑 Skill](../../StorybookMotion/.agents/skills/storybook-motion-editor/SKILL.md)接手已授权制作。没有交付成片的系列只进故事库。

临时下载、依赖安装包、一次性迁移脚本和试验缓存放在仓库外。归档前确认重要内容已有唯一来源，旧稿和历史说明按 Git 版本回查。保留原始文件、许可、交付记录和验收依据。
