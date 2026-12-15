# FR003 v002｜谁把大家都吓跑了？

[审片交付](../../../Outputs/2026-12-16/fr003-v002/README.md)。本次用户明确授权制作《森林居民》第三集并同步到 cxq24/Bedtime-Stories。保留 [v001](../v001/RECORD.md)、第二集和其他系列既有记录；未授权、未执行平台发布。

## 制作

- 唯一稿源是[系列 JSON](../../../docs/story-development/forest-residents/结构化JSON/series_v001.json) 中 FR003，29 句、524 字。沿用《Among the Forest People》原改编稿，不改角色、词句或结尾。剧本快照、[带调口播稿](口播稿.md)、读音表保留原文、屏显和实际合成输入。
- 官方统一角色库为皮皮、栗栗、灰灰和小乌鸦的造型基准，皮皮妈妈为画外旁白。沿用统一角色库声线，小乌鸦是候选音色。保持原声线的 27 句用 Edge-TTS 新录；灰灰两句的新录请求未返回音频，核对文本、声线参数、词边界和原音 SHA-256 后引用 v001 的两条原音，未改变角色音色。新录 MP3 及词边界缓存在 audio/takes。依据全部 29 句实际原音重建 149.72 秒混音，并按实测时长重新编排各句、停顿及约 8 秒片尾留白。详见[声音时间轴](audio/timeline.json)。
- 参考 FR002 v002 的读字节奏与方框/三点对白样式，以及独立 11.36 秒动作样片。复用官方身份原画做可编辑剪纸部件；从第三集旧版水彩原画重建无角色空底并抽取木桶、藤篮、筛、石与碟等道具。拆分来源、坐标、蒙版轮廓记录在 [assets/sources.json](assets/sources.json) 和 [assets.py](assets.py)。
- 以实测词边界排首落桩、移动篮子、飞往木桶、三次啄击、桶歪滑落、枝上停靠、扶筛、撞篮和散豆、灰灰扶桶及空碟交接。二维部件与容器用独立图层；[staging.json](staging.json) 和 [continuity.json](continuity.json) 记录秒点、父层/支点与状态。[试剪画面](checks/motion-contact.jpg) 可查主要接触前后。局部动作和遮挡是简化二维处理，不标记为全部严格通过。
- 气泡按出声角色的动态头顶位置布三圆点，画外旁白用固定无尾正方形。每卡逐字拼音与汉字同位，画面不烧合成替代字。无字母版和带字版共用相同动画帧序与同一音轨；横竖屏未拉伸。工作帧 540×960，主出片等比例扩至 1080×1920。
- 三平台标题均与封面的故事名一致；文案放在交付目录，仅供日后发布使用。

## 检查与复现

[技术记录](checks/technical.json) 记载三版完整解码、视频规格、完全一致的 AAC 码流、实际编码帧逐卡比较、视频哈希。 [审片待查](checks/审片待查.md) 与 [重点听音](../../../Outputs/2026-12-16/fr003-v002/听音卡.md) 单独列出尚未完成的耳姿、动作细节、指定版字典查证、真实听审和用户验收。本轮仅为审片，不标为已验收或已发布。GitHub 同步以远端提交和校验清单为证。

从仓库根目录执行下列命令；Python 3.12，依赖见 `local/picturebook/requirements.txt`，需 FFmpeg/ffprobe。严格使用本集新目录，勿运行历史整集脚本覆盖旧版。

```bash
export PYTHONPATH=local/picturebook
P=episodes/fr003/v002
O=Outputs/2026-12-16/fr003-v002
python3 "$P/prepare.py"
python3 "$P/voice_fresh.py"
python3 "$P/assets.py"
python3 "$P/render.py" --trial
python3 "$P/render.py" --out "$O"
python3 "$P/verify.py" "$O"
python3 local/picturebook/gate.py "$P"
python3 workbench/workbench.py check
```

## GitHub 同步核对

GitHub main 已核验制作提交 425b6b00cea5f86519a7cf761968bdbf5b11d715，交付目录11个文件的Git blob与字节数均与本地逐项一致。GitHub同步独立于用户验收和平台发布。
