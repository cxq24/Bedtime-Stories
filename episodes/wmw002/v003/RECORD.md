# WMW002 v003｜按最新角色配音重制

日期：2026-12-09。基于唯一剧本源 `docs/story-development/mother-west-wind/结构化JSON/series_v001.json` 的 WMW002。保留正文与既有读音修正，按 2026-12-09 已确认角色声线重新合成全部37个发言单元、73个语音短语并重新渲染两版视频。

## 本版变更

- 旁白 `zh-CN-XiaoxiaoNeural`（+0% / -2Hz）；皮皮 `zh-CN-YunxiaNeural`（+0% / +0Hz）；栗栗 `zh-CN-XiaoyiNeural`（+0% / +0Hz）；青蛙爷爷 `zh-CN-YunyangNeural`（+0% / -12Hz）；小蝌蚪 `zh-TW-HsiaoChenNeural`（+0% / +6Hz）。所有声线均使用最新用户确认的 Edge-TTS 角色配置。
- 本篇没有小鳟鱼角色；小鳟鱼B方案不适用。
- 保留“我睡了一觉”，字幕为 jiào；TTS输入覆盖为“我睡了一叫”，只用于合成，不改剧本与屏幕文字。
- 重新生成全篇配音并按真实词边界重建时间轴、75条拼音气泡及字幕；画面沿用 v002 已完成的10个场景状态、连续性设计和角色身份参考图，未重新绘制插画。

## 交付与检查

- [发布版、无字幕母版、配音、封面与发布文案](../../../Outputs/2026-12-09/wmw002-v003/README.md)
- 技术报告：`checks/technical_report.json`；编码后手机抽帧：`checks/encoded_phone_contact.jpg`；拼音覆盖：441个汉字；最终时长125.64秒、3141帧、1080×1920、25fps。
- 两支MP4完整解码通过，112个MP3完整解码通过；两支视频的解码音轨逐样本一致；共抽取12帧做手机尺寸检查，字体基线检查通过。
- 全片人工听审未认证；用户对 v003 的验收待定；未发布到社交平台。
- GitHub同步完成：成片、无字幕母版、制作工程包与交付说明已同步至main；远端文件SHA256/大小核验记录见 `checks/github-sync-verification.json`。
