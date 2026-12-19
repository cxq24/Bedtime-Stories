# 《森林居民》翻页版 · 第一至四集

> 此处记录无顶部旁白的初版，仅用于追溯。下载带旁白的成片请看[当前版本](README.md)。

用户已确认第二版试片的页内对白方案，并明确要求按此剪辑第 1–4 集，开头须各自吻合剧本。授权范围为四集翻页重剪及剪辑文档更新，未授权发布。独立归档至 StorybookMotion，不覆盖原版工程与任务记录。

## 输入与时间

以 `docs/story-development/forest-residents/结构化JSON/series_v001.json` 逐条核对四集的 script.snapshot.json。各集校验字幕合并文本与原稿，按真实说话人取出角色对白。保留整段原声，整体偏移 51 帧（2.04 秒），并加入弱开书提示音与翻纸声。第 71 帧（2.84 秒）首幅画可读，第 73 帧（2.92 秒）进入第一张对白卡。结尾用原有留白缓慢收暗。

| 集 | 分集输入和处理 | 页数 | 对白卡 | 带对白翻页抽查起点 |
|---|---|---:|---:|---:|
| 01 | episodes/fr001/v001 的 storyboard.json、images 和 audio/dialogue.mp3。依据 audio/timeline.json 的原始词边界重新断行，合并落单标点。 | 22 | 38 | 44.84 秒 |
| 02 | episodes/fr002/v003 的字幕和 audio/dialogue.flac。按剧情取 fr002/v001/images 的 11 幅整画，守巢换人时回到对应视角。 | 14 | 34 | 25.68 秒 |
| 03 | episodes/fr003/v003 的 art、audio/dialogue-aac.m4a 和 checks/source-stills.json。按“再问问旁边的人”衔接下一幅画。 | 12 | 26 | 77.84 秒 |
| 04 | episodes/fr004/v003 的字幕和 render.py 页序，StorybookMotion/ForestPages/FR004/legacy/watercolor/art 的原画与 dialogue-aac.m4a。保留已确认的开书及前五次翻页时机。 | 19 | 25 | 16.84 秒 |

每集的 initial-v1 目录附 timeline.json 和 checks.json。前者给出原画路径、每张角色卡与翻页帧号，后者记录输入音轨和输出文件的 SHA-256。开场合辑依次保留 159、172、169、171 帧，连续播放 26.84 秒。

## 复核范围

[四集翻页抽帧对照](turn-check.jpg)按第一至第四集自上而下排列。每行选取上表时间前 3 帧、后 6、11、18、33 帧，对照起角、卷页、遮挡及新页状态。

四集共 12 个 MP4 均通过 FFmpeg 完整解码和时长、画幅、编码检查。每集三个版本的 AAC 摘要一致。按台词中点自动抽查角色卡和纯旁白画面，未触发异常提示。另已检查四集开书、部分换页和对白画面，试听各集开头。合辑亦已完整解码。未做全片逐句听审、实体手机测试或平台发布。待用户审阅。
