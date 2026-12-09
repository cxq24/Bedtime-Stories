# 项目交接入口

## 当前权威决定：小鳟鱼声音已定（2026-12-09）

小鳟鱼采用用户已选定的B方案：Edge-TTS zh-TW-HsiaoYuNeural，rate +5%、pitch +0Hz、volume +0%。**此声音已确认，不要在新会话再次询问是否定稿，也不要建议先重听v003。**v002/v003/v004均为历史试听记录；当前唯一有效设置见[v005交付](Outputs/2026-12-09/wmw-role-voice-prosody-v005/README.md)和[角色配置](downloads/westwind-cast-v001/cast_manifest.json)。其余角色沿用已认可的Edge-TTS声线。角色音色已定不代表后续每集实际台词音轨都已生成；逐句流程见[角色配音清单](docs/production/WEST_WIND_VOICE_CAST.md)。


本文件只作兼容入口。新会话请按[云端接手说明](云端接手.md)操作，并优先读取[制作主控](CHANNEL_MASTER.md)、[机器状态](PROJECT_STATE.json)、[v5稿库索引](02_100集剧本/00_总目录.md)和[媒体台账](docs/production/EPISODE_STATUS.md)。

第026集《水壶旁的小云》v001（v5）已产出：276.40秒、29镜，逐字拼音字幕130条；29幅插画和封面已完成，连续性联系表与技术检查通过。人工完整听看和用户验收待审，未发布、未同步GitHub。详见`episodes/ep026/v001/RECORD.md`及`Outputs/2026-11-16/ep026-v001/README.md`。

最新制作第027集《雨后的干袜子》v001（v5）：232.20秒、32镜，技术检查通过；末8镜存在画风差异，人工完整听看与用户验收待审，未发布、已同步GitHub main。详见`episodes/ep027/v001/RECORD.md`及`Outputs/2026-11-16/ep027-v001/README.md`。

第026集《水壶旁的小云》v001（v5）已完成并同步GitHub main：276.40秒、29镜，联系表与技术检查通过；人工完整听看与用户验收待审，未发布。详见`episodes/ep026/v001/RECORD.md`及`Outputs/2026-11-16/ep026-v001/README.md`。

当前唯一有效剧本为v5；下一次新制作只读`02_100集剧本/用户长稿v5/结构化JSON/epNNN.json`。第006集v002获用户认可但尚未发布；第016集曾列为候选，后续集数以用户当前指定为准。旧版来源只在历史单集快照中保留，不用于新任务。


最新制作第046集《小熊借来的绒毯》v001（v5）已完成并同步GitHub main：266.48秒、28镜、710字、124条拼音字幕；技术检查及主视频、无字幕母版全片解码通过。人工完整听看未认证、用户验收待审、未发布。详见`episodes/ep046/v001/RECORD.md`与`Outputs/2026-11-28/ep046-v001/README.md`。


最新制作第054集《小芽换了个位置》v001（v5）已完成：326.28秒、46镜、920字、158条拼音字幕；技术检查和双版本全片解码通过，按用户要求同步完整工程及两版视频至GitHub main。人工完整听看未认证、用户验收待审、平台未发布。详见`episodes/ep054/v001/RECORD.md`与`Outputs/2026-12-01/ep054-v001/README.md`。

## 《西风妈妈》小鳟鱼配音 B 方案 v005｜用户已选

2026-12-09：用户选择了小鳟鱼吐字对照试听中的B方案。继续使用 Edge-TTS `zh-TW-HsiaoYuNeural`，rate `+5%`、pitch `+0Hz`、volume `+0%`。v002、v003仍作为失败的历史版本保留，不再使用。其他18个角色的音色和声音记录不变。所有角色声音已由用户听审认可；逐角色参数与逐句配音制作流程见[角色配音清单](docs/production/WEST_WIND_VOICE_CAST.md)。

最新版试听与参数：[v005 交付包](Outputs/2026-12-09/wmw-role-voice-prosody-v005/README.md)。角色配置见[cast_manifest.json](downloads/westwind-cast-v001/cast_manifest.json)。本次只锁定小鳟鱼配音参数，不代表完整视频已制作或发布。

## 《西风妈妈》WMW002 v003｜角色声线重制历史版

2026-12-09按用户指示，依最新批准声线重录第二篇全篇旁白和对白并重新渲染视频；正文保持原稿，保留“睡了一觉”读jiào的既有修正。125.64秒、3141帧、75条拼音气泡；双视频、112个MP3解码及12个编码手机样本通过。原10个场景插画沿用，未重绘。完整人工听审未认证、用户验收待定、未发布。交付与制作工程已同步GitHub main（`2c9e94c`），视频和工程包远端哈希核验通过。见[交付](Outputs/2026-12-09/wmw002-v003/README.md)、[制作记录](episodes/wmw002/v003/RECORD.md)。

## 《西风妈妈》WMW002 v005｜身份与动作一致性修正版

2026-12-09：按用户复核修正“蹲下身”却仍站立、末镜角色形象漂移的问题。11.545秒切双足蹲姿，14.640秒恢复站立；末镜按固定身份参考复核。强制身份与动作规则已写入`docs/production/WEST_WIND_VIDEO_STANDARD.md`和`docs/production/STORYBOARD_SPEC.md`。交付与制作记录：[v005交付](Outputs/2026-12-09/wmw002-v005/README.md)、[工程记录](episodes/wmw002/v005/RECORD.md)。

## 《西风妈妈》WMW002 v004｜历史版

2026-12-09根据用户反馈修正皮皮四足爬行画面：身份参考不变，场景A-J及封面改为双足直立，末镜直立迈步；本篇皮皮穿浅蓝绿色小马甲。剧本、音轨、时间轴和字幕沿用v003。技术检查通过，完整人工听审未认证、用户待审、未发布。见[交付](Outputs/2026-12-09/wmw002-v004/README.md)及[制作记录](episodes/wmw002/v004/RECORD.md)。
