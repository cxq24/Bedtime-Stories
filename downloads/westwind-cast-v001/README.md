> **状态更新（2026-12-09）：**用户已听审本包主声线试听并认可沿用Edge-TTS方案。19个主身份的角色音色已确认；第10号小鳟鱼采用B方案（rate +5%、pitch +0Hz），其他声线参数不变。该包是历史角色图/试听资料，不是每集完整台词音轨；逐角色当前状态和剪辑配音流程见[角色配音清单](../../docs/production/WEST_WIND_VOICE_CAST.md)，小鳟鱼新样片见[最新版v005](../../Outputs/2026-12-09/wmw-role-voice-prosody-v005/README.md)。

# 《西风妈妈》角色与声音试样 v001

> 2026-12-06 · 8个角色复用原图，10个新角色候选，19个身份的配音试听（含皮皮妈妈旁白）＋皮皮B候选。所有新图与角色声音待用户确认。

## 建议先看这几项

1. 下载并解压完整ZIP后，打开 [角色与声音试听.html](角色与声音试听.html)，可直接看图、逐个播放声音。HTML不需要联网或安装依赖；请先解压，不要在压缩包内直接打开。
2. 先比较 [皮皮A](audio/皮皮A对比.mp3) 和 [皮皮B](audio/roles/20_pipi_B.mp3)。两版对比文件使用相同的情绪、对白两段文本；角色列表中的皮皮A另有中性段。
3. 听 [第一篇多人对话试配](audio/第一篇多人对话试配.mp3)，判断旁白与角色切换；它只是约20多秒的声音试配，不是完整故事或第一条成片。
4. 再看新增角色图及其配音。可只回复角色名和意见，例如“小狐狸图保留，声音再年轻一点”。

## 声音安排与真实状态

- 皮皮妈妈／旁白继续使用已确认的 `zh-CN-XiaoxiaoNeural` 声源，正常语速；本包生成了新试听片段，没有更换旁白基础音色。
- 皮皮A为 `zh-CN-YunxiaNeural`；B为 `zh-TW-YunJheNeural`。都是候选，尚未确认。B与小乌龟主候选使用同一基础声源，若选B给皮皮，需重新为小乌龟选声，不把变调当作两种独立基础音色。
- 19个主候选使用19个不同基础音色，未用同一声音仅改音高冒充不同模型；角色的具体性别/年龄感只是本次选型提案，不改动已有角色身份。
- 声库有限：部分候选为台湾国语、东北/陕西口音或多语种中文。其标准程度、角色年龄感和自然度均待你听审，不能因文件生成成功就认定合适。若不接受某个口音或成人感，需要换候选。
- 19个主候选文件依次包含中性、情绪、剧情对白三段，间隔0.6秒；皮皮B提供情绪和对白两段；无配乐，做统一响度整理，不拉伸音轨。情绪样本使用相应台词和标点；当前工具没有专用情感风格控制，不承诺已经实现真人表演。
- 已做全文件解码、非静音、文件完整性检查；没有认证完整人工听审或你的试听验收。

## 角色图总览

![已有8个角色](已有8个角色总览.jpg)

![新增10个角色](新增10个角色总览.jpg)

## 逐个角色审阅

| 角色 | 形象 | 声音候选 | 试听与注意事项 | 出场篇号 |
| --- | --- | --- | --- | --- |
| 皮皮妈妈／旁白 | 画外旁白，无需新增图 | `zh-CN-XiaoxiaoNeural` | [播放/下载](audio/roles/01_narrator.mp3)；旁白声源沿用 | 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16 |
| 皮皮 | [沿用原图](images/pipi_identity_v001.png) | `zh-CN-YunxiaNeural` | [播放/下载](audio/roles/02_pipi.mp3)；大陆中文优先候选 | 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16 |
| 栗栗 | [沿用原图](images/lili_identity_v001.png) | `zh-CN-XiaoyiNeural` | [播放/下载](audio/roles/03_lili.mp3)；大陆中文优先候选 | 01, 02, 03, 04, 05, 08, 11, 13, 14 |
| 小狐狸 | [新增候选图](images/young_fox_identity_v001.png) | `zh-CN-YunxiNeural` | [播放/下载](audio/roles/04_young_fox.mp3)；大陆中文优先候选 | 01, 03, 06, 09, 16 |
| 红翼鸟妈妈 | [新增候选图](images/redwing_mother_identity_v001.png) | `en-US-AvaMultilingualNeural` | [播放/下载](audio/roles/05_redwing_mother.mp3)；多语种中文试样，须听审口音 | 01, 04, 05 |
| 青蛙爷爷 | [新增候选图](images/grandfather_frog_identity_v001.png) | `zh-CN-YunyangNeural` | [播放/下载](audio/roles/06_grandfather_frog.mp3)；大陆中文，长者感待听审，不强装沙哑 | 02, 06, 08 |
| 小蝌蚪 | [新增候选图](images/tadpole_identity_v001.png) | `zh-TW-HsiaoChenNeural` | [播放/下载](audio/roles/07_tadpole.mp3)；台湾国语声线，口音与幼龄感待听审 | 02 |
| 小臭鼬 | [新增候选图](images/young_skunk_identity_v001.png) | `ko-KR-HyunsuMultilingualNeural` | [播放/下载](audio/roles/08_young_skunk.mp3)；多语种中文试样，年龄感及口音待听审 | 04, 07 |
| 山羊老师 | [沿用原图](images/goat_teacher_identity_v001.png) | `zh-CN-YunjianNeural` | [播放/下载](audio/roles/09_goat_teacher.mp3)；大陆中文优先候选 | 05, 13, 14, 16 |
| 小鳟鱼 | [新增候选图](images/young_trout_identity_v001.png) | `zh-TW-HsiaoYuNeural` | [播放/下载](audio/roles/10_young_trout.mp3)；台湾国语声线，幼龄感待听审 | 06, 15 |
| 点点 | [沿用原图](images/diandian_identity_v001.png) | `pt-BR-ThalitaMultilingualNeural` | [播放/下载](audio/roles/11_diandian.mp3)；多语种中文试样，口音与年龄感待听审 | 07, 12 |
| 团团 | [沿用原图](images/tuantuan_identity_v001.png) | `zh-CN-liaoning-XiaobeiNeural` | [播放/下载](audio/roles/12_tuantuan.mp3)；东北口音试样，需确认是否适合系列 | 07, 10, 11, 12, 13 |
| 米米 | [沿用原图](images/mimi_identity_v001.png) | `zh-CN-shaanxi-XiaoniNeural` | [播放/下载](audio/roles/13_mimi.mp3)；陕西口音试样，需确认是否适合系列 | 07 |
| 小水獭 | [新增候选图](images/young_otter_identity_v001.png) | `en-US-AndrewMultilingualNeural` | [播放/下载](audio/roles/14_young_otter.mp3)；多语种中文试样，可能偏成年，待听审 | 08, 11, 14, 16 |
| 绒绒 | [沿用原图](images/rongrong_identity_v001.png) | `en-US-BrianMultilingualNeural` | [播放/下载](audio/roles/15_rongrong.mp3)；多语种中文试样，少年感待听审 | 09, 13 |
| 松鸦 | [新增候选图](images/jay_identity_v001.png) | `en-AU-WilliamMultilingualNeural` | [播放/下载](audio/roles/16_jay.mp3)；多语种中文试样，口音与年龄感待听审 | 10 |
| 鳟鱼妈妈 | [新增候选图](images/trout_mother_identity_v001.png) | `en-US-EmmaMultilingualNeural` | [播放/下载](audio/roles/17_trout_mother.mp3)；多语种中文试样，须听审口音 | 15 |
| 小乌龟 | [新增候选图](images/young_turtle_identity_v001.png) | `zh-TW-YunJheNeural` | [播放/下载](audio/roles/18_young_turtle.mp3)；台湾国语声线，可能偏成年，待听审 | 16 |
| 灰灰 | [沿用原图](images/huihui_identity_v001.png) | `it-IT-GiuseppeMultilingualNeural` | [播放/下载](audio/roles/19_huihui.mp3)；多语种中文试样，年龄感及口音待听审 | 12 |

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

用户已听审并认可主角色声线，当前按Edge-TTS固定使用；小鳟鱼改用v005 B方案。角色图片和每篇的分镜、情绪状态仍按各自审稿与制作记录管理。角色试听不是全剧台词录音，实际视频配音须按定稿逐句合成。

## 文件说明

- images/：18张身份图，8张原图不改，10张新增候选。
- audio/roles/：19个身份试听＋皮皮B，共20个MP3。
- audio/全部角色连续试听.mp3：按角色顺序连播，时间表在 audition_manifest.json 中。
- audio/第一篇多人对话试配.mp3：旁白及角色相邻对话试听。
- audio/source/：逐句源MP3及请求参数、边界、缓存摘要。
- prompts/：新角色出图提示词与来源记录。
- checks/：技术检查记录。
