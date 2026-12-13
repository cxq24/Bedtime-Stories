# 动态绘本工具

每本绘本登记一个工作台 profile，设置 `picturebook` 为 true，登记唯一稿源及编号。沿用[统一制作规范](../../docs/production/PICTUREBOOK.md)，每篇开新版本，历史 v001 脚本不作模板。以下命令从仓库根目录执行。Python 3.12、FFmpeg 与 ffprobe 可用时，在虚拟环境安装 `pip install -r local/picturebook/requirements.txt`。

## 先读音

```bash
.venv/bin/python local/picturebook/reading.py docs/story-development/forest-residents/结构化JSON/series_v001.json FR002 /tmp/FR002-draft.json
.venv/bin/python local/picturebook/test_reading.py
```

草稿文件须为新路径。读音库每条依次保存目标字、语义、读音、语境匹配式、可选同音输入。只作提示。不要把“长草”等歧义词按整串锁死。inspect 给出候选字位置，可能含罕用音，逐个结合本句分析。核对整句后才可标记 context_reviewed。例外在 exceptions 中按十进制字位说明理由。每个口播替换用 overrides 保存原字、新字、目标音、位置与理由。确认口播稿后以 reading.json 为主，按句 ID 和字位生成画面内容。

## 配音、分镜与合成

- [FR002 工程](../../episodes/fr002/v002/RECORD.md)展示一个具体接入。prepare.py 仅为本篇复建已审阅的文字决策，不能拿来自动通过下一篇。修改 reading.json 后不要再次覆盖。voice.py 对比合成输入，复用对应原音或按角色重录。Edge-TTS 只接收 tts。听音前不视为发音达标。
- motion.py 使用分镜数组。每镜依次为起点秒数、图片编号、初末缩放、纵向留白、眼部坐标及角度、按角色 ID 索引的头顶坐标、动作描述。坐标相对 360×640 的中心裁切图。每个故事重新标点，禁止复制其他故事的坐标。动效包含平滑镜头、眼睑、流萤、落叶、月光、星光、短叠化和片尾渐暗。按实际场景选择效果。当前夜林素材路径及动效参数针对本集，其他系列需适配。
- bubbles.py 按真实词边界对时，词内按字数插值。phrasing.txt 每句一行，竖线换卡，斜线换行。合并后必须等于显示原文。检查字格、标点、曲线边界及说话人头顶。旁白为固定方形。想象段应另备透明插画和时间段，单独调用 thought_layer，不能把普通对白自动转成想象。
- 输出层不得从 tts 重做字幕。FR002 的 render.sh 读取已保存的 reading.json 和已缓存音频。需要新声音时才连接服务。复现请在副本中执行，避免覆盖已交付版本。

## 两种检查

```bash
.venv/bin/python local/picturebook/gate.py episodes/fr002/v002
.venv/bin/python local/picturebook/gate.py episodes/fr002/v002 --release
```

第一条检查原稿、字位、音频文件指纹、合成词边界、字幕及气泡结构。第二条还要求 checks/listening.json。缺少字典依据或实际核听证据就会返回非零。新绘本进入 user_review 运行前者，进入 accepted、synced、published 运行后者。GitHub 试剪同步单独记录，不能冒充用户验收。平台发布还须明确授权。

听审文件根字段为 reviewer、dictionary_edition、full_watch、reading_sha256、mix_sha256、ruby_sha256 和 units。每个句 ID 下保存 heard、screen 两个复核结果，words 对应每个 inspect 和 hints 原文位置，保存 reading、sense、reference、heard。参考证据应写清字典字头与义项。工具只能检查记录是否完整，审核人必须真正听看，禁止批量预填通过。
