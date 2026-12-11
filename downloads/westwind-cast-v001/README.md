> **状态更新（2026-12-09）：**用户已听审本包主声线试听并认可沿用Edge-TTS方案。19个主身份的角色音色已确认；第10号小鳟鱼采用B方案（rate +5%、pitch +0Hz），其他声线参数不变。该包是历史角色图/试听资料，不是每集完整台词音轨；逐角色当前状态和剪辑配音流程见[角色配音清单](../../docs/production/WEST_WIND_VOICE_CAST.md)，小鳟鱼新样片见[最新版v005](../../Outputs/2026-12-09/wmw-role-voice-prosody-v005/README.md)。

> **统一角色库已建立：**今后从[全部角色的形象、服装与声音总表](../../03_素材与参数/角色库/README.md)查看和调用。本包为原有角色的历史试听快照，已确认原图与声音均保留。

# 《西风妈妈》角色与声音试样 v001

> 2026-12-06 · 8个角色复用原图，10个新角色候选，19个身份的配音试听（含皮皮妈妈旁白）＋皮皮B候选。角色主声线已于2026-12-09由用户听审认可；新增角色图仍按视觉审阅状态跟踪。

## 建议先看这几项

1. 下载并解压完整ZIP后，打开 [角色与声音试听.html](角色与声音试听.html)，可直接看图、逐个播放声音。HTML不需要联网或安装依赖；请先解压，不要在压缩包内直接打开。
2. 先比较 [皮皮A](audio/皮皮A对比.mp3) 和 [皮皮B](audio/roles/20_pipi_B.mp3)。两版对比文件使用相同的情绪、对白两段文本；角色列表中的皮皮A另有中性段。
3. 听 [第一篇多人对话试配](audio/第一篇多人对话试配.mp3)，判断旁白与角色切换；它只是约20多秒的声音试配，不是完整故事或第一条成片。
4. 再看新增角色图及其配音。可只回复角色名和意见，例如“小狐狸图保留，声音再年轻一点”。

## 声音安排与当前状态

- 19个主身份声线已由用户听审确认，均继续使用此角色包记录的Edge-TTS主声线。具体声线、speaker_id与参数以[当前cast_manifest.json](cast_manifest.json)和[角色配音清单](../../docs/production/WEST_WIND_VOICE_CAST.md)为准。
- 旁白使用已确认的皮皮妈妈/晓晓声线；皮皮使用角色表中的主声线Yunxia。皮皮B是额外试听备选，不作为主声线。
- 第10号小鳟鱼改用已选定的v005 B参数：zh-TW-HsiaoYuNeural，rate +5%、pitch +0Hz、volume +0%。本README中旧小鳟鱼试听音频是历史基准，最新试听请看[v005](../../Outputs/2026-12-09/wmw-role-voice-prosody-v005/README.md)。
- 角色试听MP3是声线样本，不是每集完整口播。每篇按已确认稿件和speaker_id重新合成实际旁白/对白，再做发音、拼音和时间轴校对。
- 本系列使用Edge-TTS；当前角色主声线流程没有调用Qwen/MOSS表达指令。Edge-TTS不接收自然语言情绪指令，表演意图需由台词、节奏和剪辑表达，并以实际音频听审。
- 本次声音确认不自动确认角色新图或所有剧本终稿。
## 角色图总览

![已有8个角色](已有8个角色总览.jpg)

![新增10个角色](新增10个角色总览.jpg)

## 逐个角色审阅

| 角色 | 形象 | 已确认主声线 | 试听与注意事项 | 出场篇号 |
| --- | --- | --- | --- | --- |
| 皮皮妈妈／旁白 | 画外旁白，无需新增图 | `zh-CN-XiaoxiaoNeural` | [播放/下载](audio/roles/01_narrator.mp3)；旁白声源沿用 | 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16 |
| 皮皮 | [沿用原图](images/pipi_identity_v001.png) | `zh-CN-YunxiaNeural` | [播放/下载](audio/roles/02_pipi.mp3)；用户认可沿用的大陆中文声线 | 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16 |
| 栗栗 | [沿用原图](images/lili_identity_v001.png) | `zh-CN-XiaoyiNeural` | [播放/下载](audio/roles/03_lili.mp3)；用户认可沿用的大陆中文声线 | 01, 02, 03, 04, 05, 08, 11, 13, 14 |
| 小狐狸 | [新增候选图](images/young_fox_identity_v001.png) | `zh-CN-YunxiNeural` | [播放/下载](audio/roles/04_young_fox.mp3)；用户认可沿用的大陆中文声线 | 01, 03, 06, 09, 16 |
| 红翼鸟妈妈 | [新增候选图](images/redwing_mother_identity_v001.png) | `en-US-AvaMultilingualNeural` | [播放/下载](audio/roles/05_redwing_mother.mp3)；用户认可沿用的多语种中文声线 | 01, 04, 05 |
| 青蛙爷爷 | [新增候选图](images/grandfather_frog_identity_v001.png) | `zh-CN-YunyangNeural` | [播放/下载](audio/roles/06_grandfather_frog.mp3)；用户认可沿用的大陆中文声线，不强装沙哑 | 02, 06, 08 |
| 小蝌蚪 | [新增候选图](images/tadpole_identity_v001.png) | `zh-TW-HsiaoChenNeural` | [播放/下载](audio/roles/07_tadpole.mp3)；用户认可沿用的台湾国语声线 | 02 |
| 小臭鼬 | [新增候选图](images/young_skunk_identity_v001.png) | `ko-KR-HyunsuMultilingualNeural` | [播放/下载](audio/roles/08_young_skunk.mp3)；用户认可沿用的多语种中文声线 | 04, 07 |
| 山羊老师 | [沿用原图](images/goat_teacher_identity_v001.png) | `zh-CN-YunjianNeural` | [播放/下载](audio/roles/09_goat_teacher.mp3)；用户认可沿用的大陆中文声线 | 05, 13, 14, 16 |
| 小鳟鱼 | [新增候选图](images/young_trout_identity_v001.png) | `zh-TW-HsiaoYuNeural` | [最新B方案试听](../../Outputs/2026-12-09/wmw-role-voice-prosody-v005/audio/10_young_trout_edge_B.mp3)；rate +5%、pitch +0Hz | 06, 15 |
| 点点 | [沿用原图](images/diandian_identity_v001.png) | `pt-BR-ThalitaMultilingualNeural` | [播放/下载](audio/roles/11_diandian.mp3)；用户认可沿用的多语种中文声线 | 07, 12 |
| 团团 | [沿用原图](images/tuantuan_identity_v001.png) | `zh-CN-liaoning-XiaobeiNeural` | [播放/下载](audio/roles/12_tuantuan.mp3)；用户认可沿用的东北口音声线 | 07, 10, 11, 12, 13 |
| 米米 | [沿用原图](images/mimi_identity_v001.png) | `zh-CN-shaanxi-XiaoniNeural` | [播放/下载](audio/roles/13_mimi.mp3)；陕西口音试样，需确认是否适合系列 | 07 |
| 小水獭 | [新增候选图](images/young_otter_identity_v001.png) | `en-US-AndrewMultilingualNeural` | [播放/下载](audio/roles/14_young_otter.mp3)；用户认可沿用的多语种中文声线 | 08, 11, 14, 16 |
| 绒绒 | [沿用原图](images/rongrong_identity_v001.png) | `en-US-BrianMultilingualNeural` | [播放/下载](audio/roles/15_rongrong.mp3)；用户认可沿用的多语种中文声线 | 09, 13 |
| 松鸦 | [新增候选图](images/jay_identity_v001.png) | `en-AU-WilliamMultilingualNeural` | [播放/下载](audio/roles/16_jay.mp3)；用户认可沿用的多语种中文声线 | 10 |
| 鳟鱼妈妈 | [新增候选图](images/trout_mother_identity_v001.png) | `en-US-EmmaMultilingualNeural` | [播放/下载](audio/roles/17_trout_mother.mp3)；用户认可沿用的多语种中文声线 | 15 |
| 小乌龟 | [新增候选图](images/young_turtle_identity_v001.png) | `zh-TW-YunJheNeural` | [播放/下载](audio/roles/18_young_turtle.mp3)；用户认可沿用的台湾国语声线 | 16 |
| 灰灰 | [沿用原图](images/huihui_identity_v001.png) | `it-IT-GiuseppeMultilingualNeural` | [播放/下载](audio/roles/19_huihui.mp3)；用户认可沿用的多语种中文声线 | 12 |

## 使用方法与连续性

- [cast_manifest.json](cast_manifest.json) 记录角色ID、固定外形锚点、原图来源/哈希、声音参数、出现篇号、试听文本和音频时间点。身份参考图固定，不等于每集固定表情；面部、耳姿、视线、动作和声气须随剧情变化。
- 角色图中的四个视图是同一角色的参考，不是四个不同角色。新角色身高比例仅是候选设计值，后续构图按场景透视调整。
- 红翼鸟妈妈按雌鸟棕褐条纹设计，不把雄鸟红肩章强加给她；小蝌蚪固定两条小后腿的生长阶段；小鳟鱼和鳟鱼妈妈保留水生鱼体与亲子差异。
- 每句对白按 speaker_id 选声。narrator=皮皮妈妈旁白；pipi=皮皮；lili=栗栗。同镜多角色必须逐句切换音色，不能整镜统一用旁白声音。
- 音色声源与合成参数用于后续重生成；试听MP3只是声音样本，不是能直接剪成所有新台词的完整录音，也不是声音克隆模型。生成新台词要使用同一已确认声源，并记录文本、语速、音高、缓存摘要和情绪状态。
- 旁白不需要出镜妈妈角色；芽芽、圆圆未在本系列稿内使用，本轮不额外设计或选声。

## 开场试行

已按本轮讨论记录“约2秒：先看清本集人物场景＋皮皮妈妈一句短引子，再接角色对白”。第一篇试配用“鸟蛋能拿吗？”。不加长自我介绍，不为了卡秒加快标题；每篇具体引子及实测时长在制作分镜前确认。

## 当前阶段与下一步

主角色声线已确认；实际剧集音轨仍需在对应剧本逐句定稿后生成。新会话先读[项目交接](../../HANDOFF.md)、[制作主控](../../CHANNEL_MASTER.md)、[状态台账](../../docs/production/EPISODE_STATUS.md)、[配音清单](../../docs/production/WEST_WIND_VOICE_CAST.md)和[绘本视频统一标准](../../docs/production/WEST_WIND_VIDEO_STANDARD.md)。之后只按用户指定篇目执行，角色试听不当作整集配音，也不推断用户已批准自动制作下一篇。

## 文件说明

- images/：18张身份图，8张原图不改，10张新增候选。
- audio/roles/：19个身份试听＋皮皮B，共20个MP3。
- audio/全部角色连续试听.mp3：按角色顺序连播，时间表在 audition_manifest.json 中。
- audio/第一篇多人对话试配.mp3：旁白及角色相邻对话试听。
- audio/source/：逐句源MP3及请求参数、边界、缓存摘要。
- prompts/：新角色出图提示词与来源记录。
- checks/：技术检查记录。
