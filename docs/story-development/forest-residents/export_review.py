#!/usr/bin/env python3
"""Export the Forest Residents reading manuscript from its single JSON source."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "结构化JSON" / "series_v001.json"
TARGET = ROOT / "全系列20篇改写审阅稿_v001.md"


def render(data):
    episodes = data["episodes"]
    lines = [
        "# 森林居民", "", "全20篇改写剧本审阅稿 · v001 · 2026-12-11", "",
        "原作：Clara Dillingham Pierson，*Among the Forest People*。依原书20篇顺序逐篇改写，系列名保持《森林居民》。", "",
        "[原作书目与公开全文](https://www.gutenberg.org/ebooks/34971) · [英文纯文本](https://www.gutenberg.org/ebooks/34971.txt.utf-8)", "",
        "## 阅读说明", "",
        "- 第01篇《团团的新家在哪儿？》保留用户已认可的试稿正文；第02—20篇为本次完成的改写稿，待整系列审阅。",
        "- 旁白由皮皮妈妈讲述，角色自己说对白。各篇是独立小故事：第01篇写皮皮与团团初识，第09篇写松鸦较年轻时的片段；不据此重排已有系列的时间线。",
        "- 每篇注明原作梗概和改编变化。大幅改写的内容不能当作原文复述；新角色是剧本候选，文末汇总其出场篇号。",
        "- 本文为完整故事正文，不是分镜或一分钟梗概。篇幅随故事展开，不统一添加说教或入睡结尾。配音、形象与视频制作另行推进。", "",
        "## 全系列目录", "",
        "| 篇号 | 改写篇名 | 新剧情梗概 |", "| --- | --- | --- |",
    ]
    for e in episodes:
        lines.append(f"| {e['number']:02d} | [{e['title']}](#fr{e['number']:03d}) | {e['synopsis']} |")
    lines += ["", "## 完整剧本", ""]
    for e in episodes:
        lines += [
            f'<a id="fr{e["number"]:03d}"></a>', "",
            f"### {e['number']:02d}｜{e['title']}", "",
            f"**原作对应：**第{e['number']}篇，*{e['original_title']}*。", "",
            f"**原作梗概：**{e['original_synopsis']}", "",
            f"**改编说明（{e['adaptation_level']}）：**{e['adaptation_notes']}", "",
            f"**有对白的角色：**{'、'.join(e['cast'])}。另有皮皮妈妈旁白。", "",
            "#### 故事正文", "",
        ]
        for u in e["utterances"]:
            label = u["speaker"]
            if u["delivery_hint"]:
                label += "，" + u["delivery_hint"]
            lines += [f"**{label}：**", "", u["text"], ""]
        lines += ["---", ""]
    lines += [
        "## 角色审阅清单", "",
        "下表按有对白的身份汇总。既有角色保留现有身份；新增候选先随剧本审阅，不据此直接新增正式角色形象或改动已确认声线。皮皮妈妈仍为画外讲述者。", "",
        "| 角色 | 当前性质 | 出场篇号 |", "| --- | --- | --- |",
    ]
    for role in data["cast"]:
        numbers = "、".join(f"{n:02d}" for n in role["episodes"])
        lines.append(f"| {role['name']} | {role['status']} | {numbers} |")
    lines += ["", "**没有独立对白的角色或群体：**", ""]
    for role in data["silent_characters"]:
        numbers = "、".join(f"{n:02d}" for n in role["episodes"])
        lines.append(f"- {role['name']}（第{numbers}篇）：{role['note']}")
    lines += [
        "", "## 稿源与修订", "",
        "本稿依据英文原作独立改写，没有使用现代中文译本或既有插画。原书中的自然描述不自动视为可靠科普；后续若增加知识性表述，须另行核实。", "",
        "请按篇号提出修改意见。第01篇的认可不自动扩展为其余19篇定稿。", "",
        "唯一可编辑稿源为同目录下的 `结构化JSON/series_v001.json`；本文由 `export_review.py` 同源导出，修订时从稿源更新后重新导出。", "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    assert data["series_title"] == "森林居民"
    assert [e["number"] for e in data["episodes"]] == list(range(1, 21))
    text = render(data)
    if args.check:
        assert TARGET.read_text(encoding="utf-8") == text, "Reading view differs from JSON source"
        print("Verified: 20 complete scripts; series title and reading view match the source.")
    else:
        TARGET.write_text(text, encoding="utf-8")
        print(TARGET)


if __name__ == "__main__":
    main()
