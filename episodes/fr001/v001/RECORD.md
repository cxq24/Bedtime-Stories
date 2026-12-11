# FR001 v001｜制作记录

- 系列稿源：`docs/story-development/forest-residents/结构化JSON/series_v001.json` 的 FR001《团团的新家在哪儿？》。改编自 Clara Dillingham Pierson《Among the Forest People》(1898)，来源 https://www.gutenberg.org/ebooks/34971 。改编级别为大幅改写；只制作本篇，不自动授权其余19篇。
- 用户授权：2026-12-11，用户明确要求“直接制作第一集完整的”，本集全篇视频制作获授权；随后明确要求同步仓库。平台发布未授权。
- 台词：沿用唯一稿源，69句、974个汉字。对话稿面引号只作标记，不朗读、不上字幕。
- 角色与声源：旁白皮皮妈妈 `zh-CN-XiaoxiaoNeural` (+0%, -2Hz)；皮皮 `zh-CN-YunxiaNeural` (+0%, +0Hz)；团团 `zh-CN-liaoning-XiaobeiNeural` (+0%, +0Hz)，来自角色库已确认配置。实际台词音轨的完整人工听审尚未完成。
- 视觉：水彩绘本；沿用皮皮、团团官方身份图。皮皮本篇日间穿灰蓝背带裤、奶油色上衣、黄色背包和蓝鞋；团团戴暗赭色围巾。共22镜，故事动作和池塘、弯枝、树洞、干草、蓝毯、榛子按分镜连续。
- 音频：69句 Edge-TTS 原音和WordBoundary；48kHz单声道。混音总长272.9308秒，含约8秒安静尾声。
- 视频：带气泡/拼音版 `FR001_v001.mp4`；无气泡母版 `FR001_v001_clean.mp4`；H.264/AAC、1080×1920、25fps、272.931秒。交付目录为 `Outputs/2026-12-11/fr001-v001/`。
- 字幕：104张逐字拼音卡；Ruby JSON与SRT齐全。拼音自动注音并按规则处理“一”等变调；人工多音字、轻声、儿化及与实际音频逐句听核待完成，不标记为已审。
- 检查：两版MP4完整解码通过；编码后360×640抽取5帧已检查；镜头接触表、封面、技术参数已检查。人工完整听审、逐条拼音校对、用户验收待完成。
- 工程：见本目录的 `render_full.py`、`synthesize_full.py`、`requirements.txt`、`audio/`、`images/`和`checks/`。
- GitHub同步：已推送并从`origin/main`核验，提交`ebe925047adcdb2b23ca1fdbf022bf8f1e813be5`；带字幕版29,452,210字节、无气泡版27,528,854字节，raw下载可达。
- 平台发布：未发布。
