# WMW006 v001｜《小狐狸说，他会捉鱼》制作记录

- 制作来源：`docs/story-development/mother-west-wind/结构化JSON/series_v001.json` 的 WMW006；本集沿用既有候选稿，不改变剧情文字。
- 依据：Thornton W. Burgess《Old Mother West Wind》第六章《Reddy Fox Goes Fishing》；按稿源记录为大幅改编，保留夸口、尝试失败和承认不会的主线，避免落水羞辱与体罚。
- 角色/音色：旁白 `zh-CN-XiaoxiaoNeural`；皮皮 `zh-CN-YunxiaNeural`；小狐狸 `zh-CN-YunxiNeural`；青蛙爷爷 `zh-CN-YunyangNeural`；小鳟鱼 `zh-TW-HsiaoYuNeural`（+5%）。
- 插画：采用四名角色官方身份参考图生成六格水彩场景板，拆分为六个场景并输出竖屏背景。原始场景板、参考路径和提示记录已保存。
- 音频：59个Edge-TTS短语已合成，混音时长104.16秒。场景开场、音频边界和字幕时间已对齐。
- 拼音：全文370字。已人工按语境把“你数到三”的“数”标为shǔ；技术生成的拼音和气泡边界见 `subtitles.ruby.json`、`checks/layout_metrics.json`。
- 已完成：剧本快照、配音、分镜、连续性、场景图、逐字拼音、SRT、封面及平台文案。
- 技术检查：带字幕版与无气泡母版均为1080×1920、25fps、104.16秒；视频H.264、音频AAC/48kHz；双版本全片解码通过，已核对5个编码后手机尺寸抽样与封面排版。
- 人工完整听审/观看：待用户审片；本记录不将技术检查视作人工听审或用户验收。
- 发布：未发布；平台发布仍须另行授权。
- GitHub同步：已推送到 `cxq24/Bedtime-Stories` 的 `main` 分支并从远端核验双视频对象完整；提交 `16418759cc2f6c6873e5d49c28b420665280e080`。

## 用户反馈（2026-12-12）

用户明确表示WMW006–WMW016 v001均不接受，指出视频虽然为竖屏编码，但绘本主体只在中间横带、上下用模糊背景填充，实际观感像半屏。按要求从WMW006开始重剪；后续各集在用户确认WMW006新版达标前暂停。v001保留，不覆盖。
