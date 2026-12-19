# 检查工具

选书、已用故事检索和全季主演检查见[书目工具](library.md)。以下 story.py 使用 Python 3.9 或更新版本，无第三方依赖。脚本只读取指定材料，向标准输出写 JSON，错误返回非零。写故事不必先运行脚本。

在 Bedtime-Stories 根目录尝试以下命令。

```sh
S=.agents/skills/bedtime-story-studio
SRC=docs/story-development/forest-residents/结构化JSON/series_v001.json
python3 "$S/scripts/story.py" init "$SRC" FR005
python3 "$S/scripts/story.py" check "$SRC" FR005 --card "$S/examples/forest-05.json"
```

上例为选择型。将 init 输出另存为新的故事卡，填写年龄、孩子会问的问题、核心想法、可能的误读、消除误读的证据和睡前收束。为尝试、发现、选择、结果各填句 ID、动作和一处可见细节。available_units 仅供选句，核对时重新读取稿源。check 输出四处原文，供作者逐一确认解释是否成立。非顺叙故事可直接人工审读。

体验型可用下方命令。只需填写年龄、主题、睡前收束和开端、发现、回声三处证据。无需寓意、纠错或反例。示例只审读旧篇，不据此调整新系列的主角比例。

```sh
python3 "$S/scripts/story.py" init "$SRC" FR019 --kind experience
python3 "$S/scripts/story.py" check "$SRC" FR019 --card "$S/examples/forest-19.json"
```

本地有完整第五集素材时，可进一步运行以下检查。

```sh
python3 "$S/scripts/story.py" check "$SRC" FR005 --card "$S/examples/forest-05.json" \
  --assets episodes/fr005/v001 --manifest 03_素材与参数/角色库/manifest.json
```

此素材核对针对第五集 v001 同结构工程。需要 audio/timeline.json、整段 dialogue 音频、subtitles.ruby.json、storyboard.json 和 images 下对应图。检查句序、文字、说话人、起止、词边界是否存在、字位注音和分镜覆盖。加 --manifest 时按仓库标准层级查发声角色的登记和参考图摘要，需同时给出 --assets。不会核实实际画面内容、声音表现或词时精度。

独立使用可将 S 改成解压后的 Skill 目录。指定自己的 JSON 稿源和集号，顶层为单集对象或含 episodes 数组。每集含 id、title、utterances 或 narration_paragraphs 数组，每句含 id 和 text。只校对故事卡时不需媒体、仓库或角色库。
