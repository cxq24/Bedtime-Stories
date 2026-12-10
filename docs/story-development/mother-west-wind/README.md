# 《西风妈妈》绘本系列入口

本系列依据 Thornton W. Burgess 的 *Old Mother West Wind* 第一册改编，共16篇，使用独立编号WMW001–WMW016，不改变原100集主线编号。当前系列标准见[绘本视频统一标准](../../production/WEST_WIND_VIDEO_STANDARD.md)，声音见[角色配音清单](../../production/WEST_WIND_VOICE_CAST.md)。

## 剧本稿源

- 唯一可编辑稿源：[结构化JSON](结构化JSON/series_v001.json)
- 阅读审阅稿：[全系列16篇改编审阅稿](全系列16篇改编审阅稿_v001.md)
- 导出与一致性检查：`python3 docs/story-development/mother-west-wind/export_review.py --check`
- 角色身份参考、声音配置及资产索引见[绘本素材索引](../../production/WEST_WIND_ASSET_INDEX.md)。

## 当前状态

- 最新篇目WMW005 v002《再玩一会儿就回家》已制作，等待用户审片和听审；未发布。长度义“长”读cháng的修正已记录。
- WMW004 v002“往盘里数”读shǔ的修正、WMW003 v002画面版均已获用户确认；这些局部/单篇确认不等于已发布。
- 用户已授权本系列每天制作两集，从WMW006《小狐狸说，他会捉鱼》开始；首批WMW006和WMW007已登记。后续继续按编号顺序，单日不超过两集，见[工作台队列](../../../workbench/tasks.json)。
- 角色视觉与已选Edge-TTS主声线已经确认。小鳟鱼已采用B方案：`zh-TW-HsiaoYuNeural`，rate `+5%`、pitch `+0Hz`。音色确认不等于新篇逐句音轨已生成。

## 单篇记录

每个版本分别保存于`episodes/wmwNNN/vNNN/`和`Outputs/YYYY-MM-DD/wmwNNN-vNNN/`。版本变化、发音覆盖、技术检查、用户反馈和GitHub同步证据写在该单篇`RECORD.md`与交付README中；旧版保留供追溯，不在本入口重复列长时间线。
