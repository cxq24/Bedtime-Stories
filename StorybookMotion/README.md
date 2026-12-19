# StorybookMotion · 视频剪辑工作台

接手已定稿的故事和素材，在此完成剪辑、模板、封面排版、成片技术检查与归档。这里是视频制作的唯一规范入口。根目录负责接单、授权、故事、资产和任务状态。仅做剪辑时无需从根目录其他 MD 推断版式。

## 按系列找工程

[森林居民 · FR001–FR020](ForestPages/README.md)　·　[第四集《红羽毛照够了吗？》](ForestPages/FR004/README.md)　·　[第十九集《第一片雪落下来了》](ForestPages/FR019/README.md)　·　[全部成片](../剪辑素材库/README.md)

- 单集文件统一放在 `系列/集号/版本/`，早期样片和可复现的历史工程放在同集的 `legacy/`。不得在此目录按单集标题、人物或物件另开文件夹。
- [TurningPages](TurningPages/README.md) 只维护跨系列的开书、翻页和固定页眉规范。各系列的共用脚本放在系列的 tools 下。
- 分集 README 由 catalog.py 根据成片登记生成。已有交付保留原文件，通过单集页查找。不要把试片或旧版无字幕视频当作当前版。

## 调用剪辑 Skill

使用 [storybook-motion-editor](.agents/skills/storybook-motion-editor/SKILL.md)。根目录的同名入口链接到这里。新系列先按集号取计划，已制作的旧集按实际工程取材。以下命令从仓库根目录执行，只检查和导出前期计划。

```sh
python3 StorybookMotion/.agents/skills/storybook-motion-editor/scripts/prepare.py --check-all
python3 StorybookMotion/.agents/skills/storybook-motion-editor/scripts/prepare.py ND001
```

## 新会话开始

1. 按授权范围定位系列、集号、素材版本和目标版本。先读[素材交接](HANDOFF.md)。输入按文件读取，缺件注明具体路径，禁止从其他集借台词、换声或覆盖原件。
2. 读[开书、页眉与翻页规范](TurningPages/README.md)。先看[第一集第 12 页](ForestPages/FR001/header-v1/page-12.mp4)和[三帧示例](ForestPages/FR001/header-v1/page-12.jpg)。这两个文件是现行版式基准。旧试片、旧命令和单集记录只说明当时的做法。
3. 读[剪辑与验收](EDITING.md)，再看[第 2–5 集完整实例](ForestPages/HeaderBatch.md)。本集首句和关键物件决定开场，画面位置根据本集实际角色重标。以已确认的声音和插画为准。
4. 新版存入本目录下的系列、集号、版本子目录。《森林居民》使用 `ForestPages/FRxxx/header-vN/`，新版本递增，旧工程只读。新系列使用独立目录与书装。将成片地址和检查结果回传工作台，发布需另有授权。

## 封面与发布文案

按[现行封面规范](guides/COVER_SPEC.md)和[文案规范](../docs/production/PUBLISH_COPY_SPEC.md)逐集从剧情设计。单独更新发布物时使用 系列目录/集号/publish-vN/，仅将完整的 cover.svg、cover.png、发布文案.md 纳入索引。先暂存三件套，再执行下方 catalog.py 的 build 和 check。原有视频登记、原故事名及历史交付保留。切换正片后需重新核对匹配的封面和文案。

## 交付后更新剪辑素材库

[剪辑素材库](../剪辑素材库/README.md)按系列、篇号与[故事库](../故事库/README.md)配对。每集只有一个阅读入口，保留历版正片。视频、原画与工程原位保存，目录页不存第二份大文件。只登记本次有权同步的完整交付。

1. 完成单集检查，使用 StorybookMotion/系列目录/篇号/版本/video.mp4。新版本同时保存 RECORD.md。可配 phone.mp4、clean.mp4、cover.png、发布文案.md、subtitles.srt、timeline.json 和 checks.json。沿用前三秒开场和固定页眉的制作规则。不要将预告、试音、无字版或局部试剪当成正片。
2. 在 [video_catalog.json](../workbench/video_catalog.json) 找到大写篇号，把本次主片的仓库相对路径放在列表第一位。其他版本按新到旧保留。只有指定为当前交付时才更换首项。新系列须在故事库登记。先将本次交付文件加入 Git 索引，注意只添加已授权的视频。
3. 在仓库根目录执行以下命令。先更新故事库，再生成剪辑素材库。两份目录、更新过的 ForestPages/FRxxx/README.md 和登记表与成片同次提交。不要手动修改生成的 Markdown。

```sh
python3 .agents/skills/bedtime-story-studio/scripts/library.py build
git add 故事库
python3 StorybookMotion/catalog.py build
python3 StorybookMotion/catalog.py check
python3 .agents/skills/bedtime-story-studio/scripts/library.py check
```

4. 检查系列页、单集页、封面与视频的对应关系。目录校验检查分集路径、链接目标和版本。推送后确认远端路径及权限，完整解码、试听和验收仍按剪辑规范执行。

## 分工与示例

| 请求 | 去哪里 |
|---|---|
| 重剪、调整页眉、改气泡、翻页或音画同步 | 留在本目录。先查看该集的 RECORD、timeline 和 checks |
| 改寓意、改剧本、新增插画、换声音、修正原音或补真实词时 | 交回[故事与素材制作](../.agents/skills/bedtime-story-studio/SKILL.md)，锁定新素材版本后再接回 |
| 仅复现旧工程或明确要求动态表演 | 查[历史技术参考](guides/README.md)，按实际授权选用。旧模板不覆盖当前版式 |

可以直接交给新会话的指令：

> 请从 StorybookMotion/README.md 加载现行剪辑规范，使用我指定的系列、集号及已定稿素材，按第一集固定页眉样式剪辑。保留原稿、原画、原声，用本集情节设计开场，另存新版本，完成抽帧、试听和完整解码，保留旧版，不发布。
