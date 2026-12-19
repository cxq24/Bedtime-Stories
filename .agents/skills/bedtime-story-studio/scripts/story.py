"""Read-only source checks. Writes only to stdout. Python 3.9+, standard library."""
import argparse
import hashlib
import json
import sys
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def text(value):
    return isinstance(value, str) and value.strip() and value.strip() not in {"待填", "待定", "TODO", "..."}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(source, item):
    data = read(source)
    matches = [s for s in data.get("episodes", [data]) if str(s.get("id", "")).lower() == item.lower()]
    require(len(matches) == 1, f"{item} 无法唯一定位")
    episode = matches[0]
    rows = episode.get("utterances") or episode.get("narration_paragraphs")
    require(text(episode.get("title")) and rows, "缺标题或逐句稿")
    require(all(text(row.get("id")) and text(row.get("text")) for row in rows), "句 ID 或正文为空")
    require(len({row["id"] for row in rows}) == len(rows), "句 ID 重复")
    return episode, rows


def draft(episode, rows, kind='choice'):
    if kind == 'experience':
        return {"episode": episode["id"], "title": episode["title"], "kind": kind,
                "age": "", "core_idea": "", "bedtime_close": "",
                "evidence": [{"step": name, "unit": "", "action": "", "visible_detail": ""}
                             for name in ("opening", "discovery", "echo")],
                "available_units": [r["id"] for r in rows]}
    require(kind == "choice", "未知故事卡类型")
    return {"episode": episode["id"], "title": episode["title"], "age": "",
            "child_question": "", "core_idea": "", "possible_misreading": "",
            "counterexample": "", "bedtime_close": "",
            "evidence": [{"step": name, "unit": "", "action": "", "visible_detail": ""}
                         for name in ("first_try", "notice", "choice", "result")],
            "available_units": [r["id"] for r in rows]}


def check(card, episode, rows):
    model = draft(episode, rows, card.get("kind", "choice"))
    order = model["available_units"]
    require(card["episode"] == episode["id"] and card["title"] == episode["title"], "卡片与稿源不符")
    for field in model.keys() - {"episode","title","kind","available_units","evidence"}:
        require(text(card.get(field)), f"待补内容 {field}")
    steps = card["evidence"]
    require([s["step"] for s in steps] == [s["step"] for s in model["evidence"]], "叙事节点与故事卡类型不一致")
    indexes = []
    quotes = []
    for step in steps:
        uid = step["unit"]
        require(uid in order, f"稿源中找不到 {uid!r}")
        require(text(step.get("action")) and text(step.get("visible_detail")), f"{uid} 缺行动或画面证据")
        indexes.append(order.index(uid))
        quotes.append({"step": step["step"], "unit": uid, "quote": rows[indexes[-1]]["text"]})
    require(indexes == sorted(indexes) and indexes[0] < indexes[2], "检查叙事节点顺序")
    return quotes


def inspect_assets(folder, rows, manifest=None):
    """Match existing single-episode storyboard/audio/ruby bundles. Never infer approval."""
    ids = [row["id"] for row in rows]
    files = []
    def add(path):
        path = path.resolve()
        require(folder.resolve() in path.parents, f"素材路径越界 {path.name}")
        require(path.is_file() and path.stat().st_size, f"缺少素材或空文件 {path}")
        files.append({"path": str(path.relative_to(folder.resolve())), "sha256": sha(path)})
        return path
    track = read(add(folder / "audio/timeline.json"))["units"]
    require([u["unit_id"] for u in track] == ids, "配音句 ID 或顺序不匹配")
    voice = [folder / "audio" / f for f in ["dialogue.mp3","dialogue.wav","dialogue.flac","dialogue-aac.m4a"]]
    masters = [f for f in voice if f.is_file()]
    require(masters, "未找到可核对的整段原声")
    for f in masters:
        add(f)
    last = 0
    for u, row in zip(track, rows):
        require(u["source_text"] == row["text"], f"{row['id']} 文本不一致")
        if row.get("speaker_id"):
            require(u["speaker_id"] == row["speaker_id"], f"{row['id']} 声音身份不匹配")
        elif row.get("speaker"):
            require(row["speaker"] in (u.get("speaker"),u.get("speaker_id")), f"{row['id']} 说话人不匹配")
        require(last <= u["start_s"] < u["end_s"] and u.get("boundaries"), f"{row['id']} 时间或词边界缺失")
        last = u["end_s"]
    cards = read(add(folder / "subtitles.ruby.json"))["cues"]
    seen = {k: "" for k in ids}
    last = -1
    for c in cards:
        uid = c["unit_id"]
        require(uid in seen and ids.index(uid) >= last, f"读音卡句 ID 或顺序错误 {uid}")
        last = ids.index(uid)
        require(c["speaker_id"] == track[last]["speaker_id"], f"读音卡角色不匹配 {uid}")
        tokens = c.get("tokens") or sum(c["lines"], [])
        require("".join(t["hanzi"] for t in tokens) == c["text"], f"{uid} 字位不匹配")
        require(all(text(t.get("pinyin")) for t in tokens if "一" <= t["hanzi"] <= "鿿"), f"{uid} 缺注音")
        seen[uid] += c["text"]
    for row in rows:
        require(seen[row["id"]] == row["text"].strip("“”"), f"{row['id']} 读音卡与稿源不同")
    shots = read(add(folder / "storyboard.json"))["shots"]
    covered = set()
    for shot in shots:
        a,b = ids.index(shot["start_unit"]), ids.index(shot["end_unit"])
        require(a <= b and text(shot.get("action")), f"分镜范围或动作错误 {shot['id']}")
        covered.update(ids[a:b+1])
        add(folder / "images" / shot["image"])
    require(set(ids) == covered, "有台词未分配画面")
    roster = []
    if manifest:
        library = {c["id"]:c for c in read(manifest)["characters"]}
        for speaker in sorted({u["speaker_id"] for u in track}):
            require(speaker in library, f"未登记角色 {speaker}")
            c = library[speaker]
            ref = c["identity"]["reference"]
            if speaker != "narrator":
                require(ref and ref.get("path"), f"缺角色参考 {speaker}")
                base = manifest.resolve().parents[2]
                image = (base / ref["path"]).resolve()
                require(base in image.parents and image.is_file() and sha(image)==ref["sha256"], f"参考图缺失或版本不同 {speaker}")
            roster.append({"id":speaker,"identity":ref and ref["path"],"voice_status":c["voice"].get("status")})
    return {"files":files,"units":len(ids),"shots":len(shots),"reading_cards":len(cards),
            "speakers":roster,"identity_files_checked":bool(manifest),
            "review":"只核文件与结构。实际声线、读音、构图、连续性、孩子能否理解及用户验收均须另审。"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["init","check"])
    p.add_argument("source", type=Path)
    p.add_argument("item")
    p.add_argument("--kind", choices=["choice","experience"])
    p.add_argument("--card", type=Path)
    p.add_argument("--assets", type=Path)
    p.add_argument("--manifest", type=Path)
    a = p.parse_args()
    episode, rows = load(a.source, a.item)
    if a.mode == "init":
        require(not (a.card or a.assets or a.manifest), "init 只生成空白故事卡")
        result = draft(episode, rows, a.kind or "choice")
    else:
        require(a.kind is None, "check 从卡片读取类型，--kind 只用于 init")
        require(a.card and (not a.manifest or a.assets), "check 需要 --card，使用 --manifest 时还要给出 --assets")
        result = {"id":episode["id"], "title":episode["title"], "source":str(a.source),
                  "evidence_for_review":check(read(a.card),episode,rows),
                  "assets_checked":bool(a.assets),"status":"仅结构核对，待审阅"}
        if a.assets:
            result["materials"]=inspect_assets(a.assets,rows,a.manifest)
            result["asset_version"]=str(a.assets)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError,KeyError,ValueError,TypeError,IndexError,AttributeError) as e:
        print(f"未通过核对 {e}",file=sys.stderr)
        sys.exit(1)
