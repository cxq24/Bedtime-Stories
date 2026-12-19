# 统一角色库｜形象、服装与声音

2026-12-11 · v001

本页把既有角色与《森林居民》新增角色放在一起：角色身份图、可变服装、固定声线、试听和断句参数都从同一份总清单读取。

**先看总表，再按角色看图试听。** 下载离线包[第1部分](统一角色库_v001_1of2.zip)和[第2部分](统一角色库_v001_2of2.zip)，两个都解压到同一个位置后，打开 `角色总览与试听.html`，即可在同一页面查看图片、播放音色与断句试听；也可[单独下载页面](角色总览与试听.html)，但须与本目录中的“角色”文件夹一起保留。

当前共 **43项角色身份**：21项既有身份、22项新增身份（含两组无对白幼鸟）。19套已确认声音原样保留；本轮为19名新增说话角色、无对白小兔妹妹的预留声线，以及圆圆和芽芽补齐了22套音色与断句试听。

## 跨系列复用

皮皮是新故事的默认主角。全季可有零至两篇由伙伴主演。沿用原角色 ID、身份图与声线，角色库只新增角色。先按名字和别名查询，禁止用新名字重复建立同一人物。新增角色另建 ID，分别记录身份图、声音和试听状态，沿用角色不得被覆盖。

## 使用约定

- **初始身份图锁定本体，衣着是唯一可变外观项。** 所有角色都按最初确认的官方身份参考图制作；脸型、五官、毛色/羽色、耳朵形状/数量/位置、尾巴、斑纹、肢体数量和身体比例均禁止修改或重新设计。衣服可按故事、季节与活动选择，但不能改变本体轮廓，同一篇和连续场景保持一致。出图同时加载身份图与该套服装参考。
- **禁止重复或增删身体部位。** 皮皮身份图中只有一对长兔耳；出现四只耳朵、额外叠加一对耳朵或其他身体部位重复/错位，都是生成错误，必须重做该图。所有角色逐张对照身份图检查，封面和成片抽帧也要复核；错误图不能进入后续制作。
- 新角色以自然身体为身份基准。鸟、虫、鱼不强行套人类衣服。兔妈妈、土拨鼠伯伯另有日常与冬日换装参考；更多服装先登记设计，生成真实图后再标为有图可用。
- 皮皮妈妈是画外旁白；FR011的兔妈妈是另一位剧情角色。圆圆、猫头鹰爸爸、猫头鹰妈妈也各自独立。
- 既有已确认声音不重选。新声线是助手设定的当前默认方案，已生成真实试听；生成与解码成功不等于用户已听审确认。部分不同角色共享底层声源，已分开保存语速/音高，并检查同篇声源区分；最终可辨识度仍以听审为准。
- 语速以自然口语为基准，按短语和回应留白，不统一拉慢整条录音。Edge-TTS没有专用情绪指令接口，文字表演意图不能充当情绪已实现的证据。

## 全体角色总表

| 角色 | 身份图与服装 | 声音试听 | 声线设置 | 当前状态 |
| --- | --- | --- | --- | --- |
| 皮皮妈妈／旁白 | 画外讲述 · [档案](%E8%A7%92%E8%89%B2/narrator/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/narrator/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | zh-CN-XiaoxiaoNeural；语速 +0%，音高 -2Hz，音量 +0% | 声音已确认，原设置保留 |
| 皮皮 | [身份图](%E8%A7%92%E8%89%B2/pipi/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/pipi/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/pipi/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | zh-CN-YunxiaNeural；语速 +0%，音高 +0Hz，音量 +0% | 声音已确认，原设置保留 |
| 栗栗 | [身份图](%E8%A7%92%E8%89%B2/lili/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/lili/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/lili/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | zh-CN-XiaoyiNeural；语速 +0%，音高 +0Hz，音量 +0% | 声音已确认，原设置保留 |
| 小狐狸 | [身份图](%E8%A7%92%E8%89%B2/young_fox/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/young_fox/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/young_fox/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | zh-CN-YunxiNeural；语速 +0%，音高 +0Hz，音量 +0% | 声音已确认，原设置保留 |
| 红翼鸟妈妈 | [身份图](%E8%A7%92%E8%89%B2/redwing_mother/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/redwing_mother/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/redwing_mother/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | en-US-AvaMultilingualNeural；语速 +0%，音高 +0Hz，音量 +0% | 声音已确认，原设置保留 |
| 青蛙爷爷 | [身份图](%E8%A7%92%E8%89%B2/grandfather_frog/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/grandfather_frog/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/grandfather_frog/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | zh-CN-YunyangNeural；语速 +0%，音高 -12Hz，音量 +0% | 声音已确认，原设置保留 |
| 小蝌蚪 | [身份图](%E8%A7%92%E8%89%B2/tadpole/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/tadpole/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/tadpole/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | zh-TW-HsiaoChenNeural；语速 +0%，音高 +6Hz，音量 +0% | 声音已确认，原设置保留 |
| 小臭鼬 | [身份图](%E8%A7%92%E8%89%B2/young_skunk/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/young_skunk/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/young_skunk/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | ko-KR-HyunsuMultilingualNeural；语速 +0%，音高 +4Hz，音量 +0% | 声音已确认，原设置保留 |
| 山羊老师 | [身份图](%E8%A7%92%E8%89%B2/goat_teacher/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/goat_teacher/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/goat_teacher/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | zh-CN-YunjianNeural；语速 +0%，音高 -4Hz，音量 +0% | 声音已确认，原设置保留 |
| 小鳟鱼 | [身份图](%E8%A7%92%E8%89%B2/young_trout/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/young_trout/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/young_trout/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | zh-TW-HsiaoYuNeural；语速 +5%，音高 +0Hz，音量 +0% | 声音已确认，原设置保留 |
| 点点 | [身份图](%E8%A7%92%E8%89%B2/diandian/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/diandian/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/diandian/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | pt-BR-ThalitaMultilingualNeural；语速 +0%，音高 +2Hz，音量 +0% | 声音已确认，原设置保留 |
| 团团 | [身份图](%E8%A7%92%E8%89%B2/tuantuan/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/tuantuan/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/tuantuan/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | zh-CN-liaoning-XiaobeiNeural；语速 +0%，音高 +0Hz，音量 +0% | 声音已确认，原设置保留 |
| 米米 | [身份图](%E8%A7%92%E8%89%B2/mimi/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/mimi/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/mimi/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | zh-CN-shaanxi-XiaoniNeural；语速 +0%，音高 +0Hz，音量 +0% | 声音已确认，原设置保留 |
| 小水獭 | [身份图](%E8%A7%92%E8%89%B2/young_otter/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/young_otter/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/young_otter/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | en-US-AndrewMultilingualNeural；语速 +0%，音高 +6Hz，音量 +0% | 声音已确认，原设置保留 |
| 绒绒 | [身份图](%E8%A7%92%E8%89%B2/rongrong/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/rongrong/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/rongrong/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | en-US-BrianMultilingualNeural；语速 +0%，音高 +2Hz，音量 +0% | 声音已确认，原设置保留 |
| 松鸦 | [身份图](%E8%A7%92%E8%89%B2/jay/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/jay/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/jay/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | en-AU-WilliamMultilingualNeural；语速 +0%，音高 +2Hz，音量 +0% | 声音已确认，原设置保留 |
| 鳟鱼妈妈 | [身份图](%E8%A7%92%E8%89%B2/trout_mother/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/trout_mother/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/trout_mother/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | en-US-EmmaMultilingualNeural；语速 +0%，音高 -2Hz，音量 +0% | 声音已确认，原设置保留 |
| 小乌龟 | [身份图](%E8%A7%92%E8%89%B2/young_turtle/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/young_turtle/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/young_turtle/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | zh-TW-YunJheNeural；语速 +0%，音高 +10Hz，音量 +0% | 声音已确认，原设置保留 |
| 灰灰 | [身份图](%E8%A7%92%E8%89%B2/huihui/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/huihui/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [已确认声音参考](%E8%A7%92%E8%89%B2/huihui/%E5%A3%B0%E9%9F%B3/%E6%97%A2%E6%9C%89%E5%B7%B2%E7%A1%AE%E8%AE%A4%E8%AF%95%E5%90%AC.mp3) | it-IT-GiuseppeMultilingualNeural；语速 +0%，音高 +0Hz，音量 +0% | 声音已确认，原设置保留 |
| 芽芽 | [身份图](%E8%A7%92%E8%89%B2/yaya/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/yaya/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/yaya/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/yaya/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-CN-XiaoyiNeural；语速 -8%，音高 +3Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 圆圆 | [身份图](%E8%A7%92%E8%89%B2/yuanyuan/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/yuanyuan/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/yuanyuan/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/yuanyuan/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-TW-HsiaoChenNeural；语速 -6%，音高 -4Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 猫头鹰爸爸 | [身份图](%E8%A7%92%E8%89%B2/owl_father/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/owl_father/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/owl_father/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/owl_father/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | en-US-AndrewMultilingualNeural；语速 -8%，音高 -10Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 猫头鹰妈妈 | [身份图](%E8%A7%92%E8%89%B2/owl_mother/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/owl_mother/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/owl_mother/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/owl_mother/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | en-US-EmmaMultilingualNeural；语速 -10%，音高 +0Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 小乌鸦 | [身份图](%E8%A7%92%E8%89%B2/young_crow/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/young_crow/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/young_crow/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/young_crow/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-CN-YunxiNeural；语速 +4%，音高 +6Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 小啄木鸟 | [身份图](%E8%A7%92%E8%89%B2/young_woodpecker/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/young_woodpecker/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/young_woodpecker/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/young_woodpecker/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-TW-HsiaoYuNeural；语速 +2%，音高 +4Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 小棕蛾 | [身份图](%E8%A7%92%E8%89%B2/brown_moth/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/brown_moth/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/brown_moth/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/brown_moth/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-CN-YunxiNeural；语速 -4%，音高 +8Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 小夜蛾 | [身份图](%E8%A7%92%E8%89%B2/night_moth/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/night_moth/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/night_moth/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/night_moth/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-TW-HsiaoYuNeural；语速 -10%，音高 -1Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 小工蜂 | [身份图](%E8%A7%92%E8%89%B2/young_worker_bee/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/young_worker_bee/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/young_worker_bee/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/young_worker_bee/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-CN-XiaoyiNeural；语速 -5%，音高 +8Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 蜂姐姐 | [身份图](%E8%A7%92%E8%89%B2/bee_sister/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/bee_sister/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/bee_sister/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/bee_sister/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-TW-HsiaoChenNeural；语速 -12%，音高 +0Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 斑鸠妈妈 | [身份图](%E8%A7%92%E8%89%B2/dove_mother/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/dove_mother/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/dove_mother/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/dove_mother/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | en-US-AvaMultilingualNeural；语速 -12%，音高 -4Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 小兔弟弟 | [身份图](%E8%A7%92%E8%89%B2/rabbit_boy/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/rabbit_boy/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/rabbit_boy/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/rabbit_boy/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-CN-YunxiNeural；语速 -8%，音高 +12Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 兔妈妈 | [身份图](%E8%A7%92%E8%89%B2/rabbit_mother/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/rabbit_mother/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/rabbit_mother/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/rabbit_mother/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-TW-HsiaoChenNeural；语速 -8%，音高 -6Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 小兔妹妹 | [身份图](%E8%A7%92%E8%89%B2/rabbit_girl/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/rabbit_girl/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/rabbit_girl/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/rabbit_girl/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-TW-HsiaoYuNeural；语速 -10%，音高 +8Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 蝙蝠妈妈 | [身份图](%E8%A7%92%E8%89%B2/bat_mother/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/bat_mother/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/bat_mother/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/bat_mother/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | pt-BR-ThalitaMultilingualNeural；语速 -10%，音高 -4Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 小蝙蝠 | [身份图](%E8%A7%92%E8%89%B2/young_bat/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/young_bat/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/young_bat/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/young_bat/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-CN-YunxiNeural；语速 +0%，音高 +14Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 土拨鼠伯伯 | [身份图](%E8%A7%92%E8%89%B2/groundhog_uncle/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/groundhog_uncle/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/groundhog_uncle/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/groundhog_uncle/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-CN-YunyangNeural；语速 -12%，音高 -8Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 火鸡阿姨 | [身份图](%E8%A7%92%E8%89%B2/turkey_aunt/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/turkey_aunt/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/turkey_aunt/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/turkey_aunt/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | en-US-EmmaMultilingualNeural；语速 -5%，音高 -6Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 小松鸡 | [身份图](%E8%A7%92%E8%89%B2/grouse_chick/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/grouse_chick/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/grouse_chick/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/grouse_chick/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-TW-HsiaoYuNeural；语速 +2%，音高 +7Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 松鸡妈妈 | [身份图](%E8%A7%92%E8%89%B2/grouse_mother/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/grouse_mother/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/grouse_mother/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/grouse_mother/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | en-US-AvaMultilingualNeural；语速 -8%，音高 -2Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 松鸡爸爸 | [身份图](%E8%A7%92%E8%89%B2/grouse_father/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/grouse_father/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/grouse_father/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/grouse_father/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | en-US-BrianMultilingualNeural；语速 -6%，音高 -8Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 雪鹀 | [身份图](%E8%A7%92%E8%89%B2/snow_bunting/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/snow_bunting/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | [音色基准](%E8%A7%92%E8%89%B2/snow_bunting/%E5%A3%B0%E9%9F%B3/%E9%9F%B3%E8%89%B2%E5%9F%BA%E5%87%86.mp3) · [断句与语气](%E8%A7%92%E8%89%B2/snow_bunting/%E5%A3%B0%E9%9F%B3/%E6%96%AD%E5%8F%A5%E4%B8%8E%E8%AF%AD%E6%B0%94.mp3) | zh-TW-HsiaoChenNeural；语速 +3%，音高 +6Hz，音量 +0% | 本轮默认方案，待看图听审 |
| 幼火鸡群 | [身份图](%E8%A7%92%E8%89%B2/young_turkey_group/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/young_turkey_group/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | 无独立对白 | 本稿无独立对白，不合成角色朗读 | 无对白群体 |
| 小红翼鸟群 | [身份图](%E8%A7%92%E8%89%B2/young_redwing_group/%E8%BA%AB%E4%BB%BD%E5%9B%BE/v001.png) · [完整档案](%E8%A7%92%E8%89%B2/young_redwing_group/%E8%A7%92%E8%89%B2%E8%AF%B4%E6%98%8E.md) | 无独立对白 | 本稿无独立对白，不合成角色朗读 | 无对白群体 |

## 森林居民逐篇角色对应

| 篇号 | 角色身份ID |
| --- | --- |
| 01 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、团团 `tuantuan` |
| 02 | 皮皮妈妈／旁白 `narrator`、圆圆 `yuanyuan`、猫头鹰爸爸 `owl_father`、猫头鹰妈妈 `owl_mother` |
| 03 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、栗栗 `lili`、灰灰 `huihui`、小乌鸦 `young_crow` |
| 04 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、米米 `mimi`、小啄木鸟 `young_woodpecker` |
| 05 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、栗栗 `lili`、小棕蛾 `brown_moth`、小夜蛾 `night_moth` |
| 06 | 皮皮妈妈／旁白 `narrator`、小工蜂 `young_worker_bee`、蜂姐姐 `bee_sister` |
| 07 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、红翼鸟妈妈 `redwing_mother`、小乌鸦 `young_crow` |
| 08 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、栗栗 `lili`、团团 `tuantuan`、斑鸠妈妈 `dove_mother` |
| 09 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、松鸦 `jay`、圆圆 `yuanyuan` |
| 10 | 皮皮妈妈／旁白 `narrator`、团团 `tuantuan`、松鸦 `jay` |
| 11 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、小兔弟弟 `rabbit_boy`、兔妈妈 `rabbit_mother`、小兔妹妹 `rabbit_girl` |
| 12 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、蝙蝠妈妈 `bat_mother`、小蝙蝠 `young_bat` |
| 13 | 皮皮妈妈／旁白 `narrator`、小工蜂 `young_worker_bee`、蜂姐姐 `bee_sister` |
| 14 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、栗栗 `lili`、土拨鼠伯伯 `groundhog_uncle` |
| 15 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、栗栗 `lili`、米米 `mimi` |
| 16 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、栗栗 `lili`、点点 `diandian` |
| 17 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、土拨鼠伯伯 `groundhog_uncle`、火鸡阿姨 `turkey_aunt`、幼火鸡群 `young_turkey_group` |
| 18 | 皮皮妈妈／旁白 `narrator`、皮皮 `pipi`、栗栗 `lili`、红翼鸟妈妈 `redwing_mother`、团团 `tuantuan`、小红翼鸟群 `young_redwing_group` |
| 19 | 皮皮妈妈／旁白 `narrator`、小松鸡 `grouse_chick`、松鸡妈妈 `grouse_mother`、松鸡爸爸 `grouse_father` |
| 20 | 皮皮妈妈／旁白 `narrator`、团团 `tuantuan`、绒绒 `rongrong`、松鸦 `jay`、雪鹀 `snow_bunting` |

## 历史占位配角

以下称谓曾在原100集登记，但尚未建立正式图声；也统一登记在总清单内。它们不自动替代本次森林居民的新角色。

| ID | 称谓 | 状态 |
| --- | --- | --- |
| owl_aunt | 猫头鹰阿姨，非圆圆 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| magpie_postman | 喜鹊邮差叔叔 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| pipi_mother | 皮皮妈妈 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| pipi_father | 皮皮爸爸 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| bear_father | 绒绒的熊爸爸 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| bear_mother | 绒绒的熊妈妈 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| squirrel_mother | 团团妈妈 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| pipi_grandmother | 皮皮的外婆 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| squirrel_grandmother | 团团的外婆 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| pipi_cousin | 皮皮的表姐 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| ticket_inspector | 车站检票员叔叔，物种未定 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| snail_ep015 | 015无名小蜗牛，不自动等同慢慢 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| butterfly_ep055 | 055小蝴蝶 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |
| swallow_ep059 | 059小燕子 | 历史占位，未建立正式图/声；不自动并入森林居民角色 |

## 制作调用

唯一配置源：[manifest.json](manifest.json)。各角色说明、网页和角色档案JSON均从它导出。原图、原音及历史工程不删除；新制作统一查这里。

```bash
python3 local/role_library.py --characters pipi young_crow
python3 local/role_library.py --voice owl_father
python3 local/role_library.py --characters rabbit_mother --outfits rabbit_mother=day_v001
python3 local/role_library.py --validate
python3 03_素材与参数/角色库/tools/export_library.py
```

角色声线只保证使用固定参数，不把试听当作新故事的正式台词。实际视频还需按定稿重新生成原音、校音、拼音和音画对应。
