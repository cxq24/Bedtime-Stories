# 《西风妈妈》角色配音清单与制作流程

> **2026-12-11统一入口：**全部既有声音已原样接入[统一角色库](../../03_素材与参数/角色库/README.md)，新增角色的音色、断句与试听也在同一处。新制作以统一`manifest.json`为当前配置；下文保留《西风妈妈》已确认声线的历史说明。

更新：2026-12-09。本文是系列角色音色与每集配音衔接的当前说明；逐角色参数以[cast_manifest.json](../../downloads/westwind-cast-v001/cast_manifest.json)为准，剪辑版式以[绘本视频制作标准](WEST_WIND_VIDEO_STANDARD.md)为准。

## 当前结论

用户已听过角色包里的角色声音试听，并确认除小鳟鱼需调整吐字外，其余角色沿用原有Edge-TTS声线。小鳟鱼已选择B方案：保留原声线，rate +5%、pitch +0Hz、volume +0%。这确定了**角色声音设置**，不代表每一集的台词音轨已经全部制作完成。

角色试听包里的MP3是音色参考，不是每集可直接复用的完整台词。每集仍需在剧本、分镜和说话角色确认后，按真实台词逐句生成、听审、同步拼音和时间轴。

## 角色声线总表

| 角色 | speaker_id | Edge-TTS声线 | rate | pitch | volume | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| 皮皮妈妈／旁白 | `narrator` | `zh-CN-XiaoxiaoNeural` | +0% | -2Hz | +0% | 已确认沿用 |
| 皮皮 | `pipi` | `zh-CN-YunxiaNeural` | +0% | +0Hz | +0% | 用户认可沿用 |
| 栗栗 | `lili` | `zh-CN-XiaoyiNeural` | +0% | +0Hz | +0% | 用户认可沿用 |
| 小狐狸 | `young_fox` | `zh-CN-YunxiNeural` | +0% | +0Hz | +0% | 用户认可沿用 |
| 红翼鸟妈妈 | `redwing_mother` | `en-US-AvaMultilingualNeural` | +0% | +0Hz | +0% | 用户认可沿用 |
| 青蛙爷爷 | `grandfather_frog` | `zh-CN-YunyangNeural` | +0% | -12Hz | +0% | 用户认可沿用 |
| 小蝌蚪 | `tadpole` | `zh-TW-HsiaoChenNeural` | +0% | +6Hz | +0% | 用户认可沿用 |
| 小臭鼬 | `young_skunk` | `ko-KR-HyunsuMultilingualNeural` | +0% | +4Hz | +0% | 用户认可沿用 |
| 山羊老师 | `goat_teacher` | `zh-CN-YunjianNeural` | +0% | -4Hz | +0% | 用户认可沿用 |
| 小鳟鱼 | `young_trout` | `zh-TW-HsiaoYuNeural` | +5% | +0Hz | +0% | 用户选定 B |
| 点点 | `diandian` | `pt-BR-ThalitaMultilingualNeural` | +0% | +2Hz | +0% | 用户认可沿用 |
| 团团 | `tuantuan` | `zh-CN-liaoning-XiaobeiNeural` | +0% | +0Hz | +0% | 用户认可沿用 |
| 米米 | `mimi` | `zh-CN-shaanxi-XiaoniNeural` | +0% | +0Hz | +0% | 用户认可沿用 |
| 小水獭 | `young_otter` | `en-US-AndrewMultilingualNeural` | +0% | +6Hz | +0% | 用户认可沿用 |
| 绒绒 | `rongrong` | `en-US-BrianMultilingualNeural` | +0% | +2Hz | +0% | 用户认可沿用 |
| 松鸦 | `jay` | `en-AU-WilliamMultilingualNeural` | +0% | +2Hz | +0% | 用户认可沿用 |
| 鳟鱼妈妈 | `trout_mother` | `en-US-EmmaMultilingualNeural` | +0% | -2Hz | +0% | 用户认可沿用 |
| 小乌龟 | `young_turtle` | `zh-TW-YunJheNeural` | +0% | +10Hz | +0% | 用户认可沿用 |
| 灰灰 | `huihui` | `it-IT-GiuseppeMultilingualNeural` | +0% | +0Hz | +0% | 用户认可沿用 |

皮皮B是试听中的额外备选，不作为角色主声线；皮皮沿用角色表中的主候选。所有主角色试听都采用Edge-TTS；本系列本轮没有采用Qwen或MOSS-TTS表达控制。

## 每集配音与剪辑步骤

1. 新会话先读[HANDOFF](../../HANDOFF.md)、[CHANNEL_MASTER](../../CHANNEL_MASTER.md)、[PROJECT_STATE](../../PROJECT_STATE.json)、[单集状态台账](EPISODE_STATUS.md)、[本系列入口](../story-development/mother-west-wind/README.md)、[视频制作标准](WEST_WIND_VIDEO_STANDARD.md)与当前唯一剧本JSON。WMW001–WMW016是绘本系列编号，与主线第063/064集分开。WMW006脚本已有，但采用状态按系列稿库/用户审稿决定；小鳟鱼B音色已经锁定，不需要重听v003。
2. 只按用户指定的篇目推进；剧本定稿后为每句建立speaker_id、文本、情绪意图、拼音、镜头和时间关系。旁白由皮皮妈妈配音；角色对白用说话者自己的声线。
3. 按本表和cast_manifest的声线参数合成。未经用户同意不换声线、不改变其他角色参数；小鳟鱼采用B参数。Edge-TTS不支持自然语言情绪指令，不能把脚本里的情绪标签当成模型已演出来。
4. 每句保存文本、实际声线、rate/pitch/volume、发音覆盖、多音字核对、原音文件和实际时间边界。试听片段不得充当整集新台词；正式对白从定稿文本重新合成。
5. 对齐实际音频与台词、字幕拼音、气泡内容、表情动作和画面切换；发音检查与技术解码分开记录。发现错读或逐字机械吐字时，修声音并重新对齐时间轴。
6. 按规范完成旁白/对白气泡、想象画面、逐字拼音、字幕在框内检查、封面和三平台标题正文标签。交付前更新工程记录、交付README、EPISODE_STATUS和本系列入口；同步仓库后核验文件可读。

## 关联资产

- [全体角色参考与试听包（v001历史试听）](../../downloads/westwind-cast-v001/README.md)
- [小鳟鱼B方案试听及下载](../../Outputs/2026-12-09/wmw-role-voice-prosody-v005/README.md)
- [故事与剧本入口](../story-development/mother-west-wind/README.md)
- [配音和剧本素材索引](WEST_WIND_ASSET_INDEX.md)
