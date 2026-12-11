# 《西风妈妈》｜剧本与配音素材总索引

> **2026-12-11：**新旧角色的身份图、服装与声音现统一从[角色库总表](../../03_素材与参数/角色库/README.md)查看；本索引保留历史样片及工程来源。

2026-12-09。仓库：`cxq24/Bedtime-Stories`，分支`main`。后续执行[制作与剪辑统一标准](WEST_WIND_VIDEO_STANDARD.md)。此索引引用已上传的真实文件，不另建一份相互独立的可编辑剧本。

## 最新完整第2篇 WMW002 v005｜角色身份锁定与动作对齐

- [成片、配音、封面与交付包](../../Outputs/2026-12-09/wmw002-v005/README.md)
- [配音及时间轴](../../episodes/wmw002/v005/audio/timeline.json) · [制作记录及身份/动作核查](../../episodes/wmw002/v005/RECORD.md)
- 11.545秒“蹲下身”时切双足蹲姿；14.640秒皮皮提问时回到站立。末镜按固定身份参考复核脸型、耳型、毛色、绒毛质感和头身比例。音频/剧本/字幕沿用v004。身份一致和动作对应均为硬性标准。

## WMW002 v004｜历史版：姿态与服装修正

- [历史交付](../../Outputs/2026-12-09/wmw002-v004/README.md) · [制作记录](../../episodes/wmw002/v004/RECORD.md)
- v004修复了原四足姿态问题，但未按口播画出蹲姿，且末镜角色身份比例/画法漂移；均由v005修正。

## WMW002 v003｜最新角色声线重制历史版

- [v003历史交付](../../Outputs/2026-12-09/wmw002-v003/README.md)
- [125.64秒配音](../../episodes/wmw002/v003/audio/dialogue.mp3) · [37发言/73短语时间轴](../../episodes/wmw002/v003/audio/timeline.json)
- [逐短语原音](../../episodes/wmw002/v003/audio/phrases) · [逐发言原音](../../episodes/wmw002/v003/audio/source) · [工程记录与检查](../../episodes/wmw002/v003/RECORD.md)
- 旁白、皮皮、栗栗、青蛙爷爷、小蝌蚪均按最新批准参数重新配音；“睡了一觉”仍读jiào。其四足画面问题已在v004修正。

## WMW002 v002｜历史读音修正版

- [成片、配音、封面与三平台标题/正文/标签](../../Outputs/2026-12-08/wmw002-v002/README.md)
- [完整138.40秒配音](../../episodes/wmw002/v002/audio/dialogue.mp3) · [37发言/73短语时间轴](../../episodes/wmw002/v002/audio/timeline.json)
- [逐短语原音](../../episodes/wmw002/v002/audio/phrases) · [逐发言原音](../../episodes/wmw002/v002/audio/source) · [工程与检查](../../episodes/wmw002/v002/RECORD.md)
- 角色为妈妈旁白、皮皮、栗栗、青蛙爷爷、小蝌蚪，各自使用角色包既有声源。技术通过、完整人工听审未认证，用户待审，未发布。其他14篇完整音轨未生成。

## 已完成第一篇 WMW001 v001

- [整集成片、无字幕母版、封面与阅读稿](../../Outputs/2026-12-07/wmw001-v001/README.md)
- [完整133.44秒配音](../../episodes/wmw001/v001/audio/dialogue.mp3) · [33单元/72短语时间轴](../../episodes/wmw001/v001/audio/timeline.json)
- [72段短语原音](../../episodes/wmw001/v001/audio/phrases) · [33段发言原音](../../episodes/wmw001/v001/audio/source) · [工程与技术检查](../../episodes/wmw001/v001/RECORD.md)
- 五个声源沿用样片，用于本次已授权整集；技术通过、完整人工听审未认证、用户待审。另有第2篇完整音轨见上方；其他14篇未生成。

## 故事剧本

- [16篇完整阅读稿](../story-development/mother-west-wind/全系列16篇改编审阅稿_v001.md)：按原书16章排列，含原作、改编说明、梗概、旁白与角色对白。
- [唯一可编辑JSON](../story-development/mother-west-wind/结构化JSON/series_v001.json)：16篇、347条口播单元，保留说话人、台词和表演提示。
- [导出程序](../story-development/mother-west-wind/export_review.py)：改JSON后导出Markdown，再运行`python docs/story-development/mother-west-wind/export_review.py --check`。
- 16篇正文未改；JSON只同步第一篇制作与音轨状态，Markdown由JSON导出，不把已完成配音误写成未生成音频。

## 角色声音试听（20份）

19个身份＋皮皮B备选。妈妈旁白声源已确认，其余候选不等于最终定声；试听中的rate/pitch为该文件参数，不是全季表演模板。

| 身份 | 声源候选 | 试听参数rate / pitch | 试听文件 |
| --- | --- | --- | --- |
| 皮皮妈妈／旁白 | `zh-CN-XiaoxiaoNeural` | `+0% / -2Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/01_narrator.mp3) |
| 皮皮 | `zh-CN-YunxiaNeural` | `+0% / +0Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/02_pipi.mp3) |
| 栗栗 | `zh-CN-XiaoyiNeural` | `+0% / +0Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/03_lili.mp3) |
| 小狐狸 | `zh-CN-YunxiNeural` | `+0% / +0Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/04_young_fox.mp3) |
| 红翼鸟妈妈 | `en-US-AvaMultilingualNeural` | `+0% / +0Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/05_redwing_mother.mp3) |
| 青蛙爷爷 | `zh-CN-YunyangNeural` | `+0% / -12Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/06_grandfather_frog.mp3) |
| 小蝌蚪 | `zh-TW-HsiaoChenNeural` | `+0% / +6Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/07_tadpole.mp3) |
| 小臭鼬 | `ko-KR-HyunsuMultilingualNeural` | `+0% / +4Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/08_young_skunk.mp3) |
| 山羊老师 | `zh-CN-YunjianNeural` | `+0% / -4Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/09_goat_teacher.mp3) |
| 小鳟鱼 | `zh-TW-HsiaoYuNeural` | `+0% / +4Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/10_young_trout.mp3) |
| 点点 | `pt-BR-ThalitaMultilingualNeural` | `+0% / +2Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/11_diandian.mp3) |
| 团团 | `zh-CN-liaoning-XiaobeiNeural` | `+0% / +0Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/12_tuantuan.mp3) |
| 米米 | `zh-CN-shaanxi-XiaoniNeural` | `+0% / +0Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/13_mimi.mp3) |
| 小水獭 | `en-US-AndrewMultilingualNeural` | `+0% / +6Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/14_young_otter.mp3) |
| 绒绒 | `en-US-BrianMultilingualNeural` | `+0% / +2Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/15_rongrong.mp3) |
| 松鸦 | `en-AU-WilliamMultilingualNeural` | `+0% / +2Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/16_jay.mp3) |
| 鳟鱼妈妈 | `en-US-EmmaMultilingualNeural` | `+0% / -2Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/17_trout_mother.mp3) |
| 小乌龟 | `zh-TW-YunJheNeural` | `+0% / +10Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/18_young_turtle.mp3) |
| 灰灰 | `it-IT-GiuseppeMultilingualNeural` | `+0% / +0Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/19_huihui.mp3) |
| 皮皮B备选 | `zh-TW-YunJheNeural` | `+0% / +10Hz` | [播放／下载](../../downloads/westwind-cast-v001/audio/roles/20_pipi_B.mp3) |

皮皮B与小乌龟候选存在同声源冲突，若选B须为小乌龟另选；YunJhe部分新句请求曾返回空音频，批量稳定性需复测。部分候选有地区口音或来自多语种模型，按年龄感、角色区分和普通话自然度听审。

- [所有角色连续试听](../../downloads/westwind-cast-v001/audio/全部角色连续试听.mp3)
- [角色清单：声源、参数、文本、出场篇号、原音路径](../../downloads/westwind-cast-v001/cast_manifest.json)
- [图与声音离线审阅说明](../../downloads/westwind-cast-v001/README.md) · [完整角色包ZIP](../../downloads/westwind-cast-v001/westwind-character-voice-audition-v001.zip)

## 最新样片实际配音

- [v004纯对白混音MP3](../../episodes/wmw001/bubble_trial_v004/audio/dialogue.mp3)：27.88秒版本实际使用音轨。
- [逐句口播稿与真实时间轴](../../episodes/wmw001/bubble_trial_v004/audio/timeline.json)：9个发言单元、5个身份，包含停顿和短语参数。
- [逐句原音及边界元数据](../../episodes/wmw001/bubble_trial_v004/audio/source) · [14段短语原音及元数据](../../episodes/wmw001/bubble_trial_v004/audio/phrases)
- [分镜](../../episodes/wmw001/bubble_trial_v004/storyboard.json) · [表演意图](../../episodes/wmw001/bubble_trial_v004/performance_plan.json) · [逐字拼音与气泡时间](../../episodes/wmw001/bubble_trial_v004/subtitles.ruby.json)
- [MP4与排版近图](../../Outputs/2026-12-07/wmw001-bubble-trial-v004/README.md)

以上为短样片实际音频，不是16篇完整成片配音。完整系列逐集声音需在剧本/音色与分镜确认后按制作任务生成，不能把试听包当作已完成整季音轨。

## 远端核验

本次先从远端内容提交`ac2e1a20fe3674184ab77298b86058523dc23285`完整读取核对214个既有剧本、导出程序、音频及元数据文件，合计15,170,515字节；其中115个MP3包含试听、源句、短语和混音，不代表115个角色。全部HTTP 200，Git blob身份一致；有本地原件的声音文件逐字节一致。

详细路径、大小及SHA256见[核验记录](west-wind-assets-verification-v001.json)。该记录对应文档状态刷新前的既有素材提交；本次更新后的规范、索引和阅读稿另在推送后核验。声音文件与唯一剧本JSON没有重新合成或改写。

2026-12-09：第2篇按最新批准角色声线全篇重制，v003后由v004修正画面姿态；当前成片入口转向v004，v003为历史声线重制版。v002保留为jiào读音修正版历史记录，见[修正句试听](../../Outputs/2026-12-08/wmw002-v002/修正句试听.mp3)。


## 小鳟鱼配音参数更新｜v005

- 用户已选择B方案：Edge-TTS `zh-TW-HsiaoYuNeural`，rate `+5%`、pitch `+0Hz`、volume `+0%`。
- [B方案试听与参数记录](../../Outputs/2026-12-09/wmw-role-voice-prosody-v005/README.md)。仅更新第10号小鳟鱼；其余18个角色声音不变。


## 全角色配音状态与新会话入口｜2026-12-09

用户已认可角色包主声线，继续Edge-TTS；小鳟鱼改用B方案，其他角色声源和参数保持原样。[逐角色声线与剪辑推进清单](WEST_WIND_VOICE_CAST.md)是新会话的配音执行入口。试听MP3只是音色参考；每篇定稿后需为实际台词生成新的逐句音轨。
