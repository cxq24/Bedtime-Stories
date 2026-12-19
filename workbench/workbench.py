#!/usr/bin/env python3
"""Small, dependency-free task queue and workflow guard for the story repository."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS_FILE = ROOT / "workbench/tasks.json"
PROFILES_FILE = ROOT / "workbench/profiles.json"
ALLOWED_TRANSITIONS = {
    "intake": {"script_review", "blocked"},
    "script_review": {"ready", "blocked"},
    "ready": {"in_progress", "blocked"},
    "in_progress": {"technical_review", "blocked"},
    "technical_review": {"in_progress", "user_review", "blocked"},
    "user_review": {"accepted", "blocked"},
    "accepted": {"synced"},
    "synced": {"published"},
    "published": set(),
    "blocked": {"intake", "script_review", "ready"},
}


def load_json(path: Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def today():
    return dt.date.today().isoformat()


def get_task(data, task_id):
    for task in data["tasks"]:
        if task["id"].lower() == task_id.lower():
            return task
    raise ValueError(f"任务不存在：{task_id}")


def template_path(profile, item, version, date):
    item_lower = item.lower()
    return profile["episode_dir"].format(item=item, item_lower=item_lower, version=version, date=date), profile[
        "delivery_dir"
    ].format(item=item, item_lower=item_lower, version=version, date=date)


def show_task(task):
    for key in (
        "id", "profile", "item", "version", "title", "state", "production_authorized",
        "authorization_evidence", "episode_dir", "delivery_dir", "source", "evidence", "notes",
    ):
        print(f"{key}: {json.dumps(task.get(key), ensure_ascii=False)}")


def cmd_queue(args):
    data = load_json(TASKS_FILE)
    tasks = data["tasks"]
    if args.profile:
        tasks = [t for t in tasks if t["profile"] == args.profile]
    if args.active:
        tasks = [t for t in tasks if t["state"] not in ("accepted", "synced", "published")]
    if not tasks:
        print("队列为空。")
        return
    print(f"{'ID':18} {'STATE':18} {'AUTH':6} TITLE")
    for task in tasks:
        print(f"{task['id']:18} {task['state']:18} {str(task['production_authorized']):6} {task.get('title', '')}")


def cmd_show(args):
    task = get_task(load_json(TASKS_FILE), args.task_id)
    if args.stage:
        profile = load_json(PROFILES_FILE)["profiles"][task["profile"]]
        print(json.dumps(profile[args.stage + "_reads"], ensure_ascii=False, indent=2))
        return
    show_task(task)


def check_data():
    errors = []
    profiles = load_json(PROFILES_FILE)
    data = load_json(TASKS_FILE)
    for name, spec in profiles["profiles"].items():
        for key in ("required_reads", "story_reads", "editing_reads"):
            paths = spec.get(key)
            if not isinstance(paths, list) or not paths:
                errors.append(f"{name} 缺少 {key} 文档")
                continue
            for path in paths:
                if not isinstance(path, str) or Path(path).is_absolute() or ".." in Path(path).parts:
                    errors.append(f"{name} 文档路径无效 {path}")
                elif path.startswith("StorybookMotion/") != (key == "editing_reads"):
                    errors.append(f"{name} 文档阶段不符 {path}")
    allowed_states = set(profiles["states"])
    seen = set()
    for task in data.get("tasks", []):
        task_id = task.get("id", "")
        if task_id.lower() in seen:
            errors.append(f"重复任务ID：{task_id}")
        seen.add(task_id.lower())
        profile_id = task.get("profile")
        profile = profiles["profiles"].get(profile_id)
        if not profile:
            errors.append(f"{task_id}: 未知profile {profile_id}")
            continue
        if task.get("state") not in allowed_states:
            errors.append(f"{task_id}: 未知状态 {task.get('state')}")
        if not re.fullmatch(profile["item_pattern"], task.get("item", "")):
            errors.append(f"{task_id}: item不符合profile格式")
        if task.get("state") in ("in_progress", "technical_review", "user_review", "accepted", "synced", "published"):
            if not task.get("production_authorized") or not task.get("authorization_evidence"):
                errors.append(f"{task_id}: 已进入制作后阶段，但缺少明确授权证据")
        if task.get("state") in ("accepted", "synced", "published") and not task.get("evidence"):
            errors.append(f"{task_id}: 已验收或之后的状态必须有证据")
        if task.get("state") == "published":
            if not task.get("publication_authorized") or not task.get("publication_authorization_evidence"):
                errors.append(f"{task_id}: published状态缺少单独的平台发布授权")
            if not any("发布" in str(x) for x in task.get("evidence", [])):
                errors.append(f"{task_id}: published状态必须记录平台发布证据")
        for key in ("episode_dir", "delivery_dir"):
            value = task.get(key, "")
            if value.startswith("Outputs/YYYY-MM-DD/"):
                continue
            if value and Path(value).is_absolute():
                errors.append(f"{task_id}: {key}必须是仓库相对路径")
    return errors


def cmd_check(_args):
    errors = check_data()
    if errors:
        print("工作台检查失败：")
        for error in errors:
            print(f"- {error}")
        return 1
    data = load_json(TASKS_FILE)
    print(f"工作台检查通过：{len(data['tasks'])}项任务，任务ID、profile、状态和授权门均有效。")
    print("提示：稿源/媒体存在性和制作产物完整性仍需按profile及单集RECORD检查。")
    return 0


def cmd_new(args):
    profiles = load_json(PROFILES_FILE)["profiles"]
    if args.profile not in profiles:
        raise ValueError(f"未知profile：{args.profile}")
    data = load_json(TASKS_FILE)
    profile = profiles[args.profile]
    item = args.item
    if not re.fullmatch(profile["item_pattern"], item):
        raise ValueError(f"{item}不符合profile {args.profile} 的编号格式")
    version = args.version
    task_id = f"{item}-{version}"
    if any(t["id"].lower() == task_id.lower() for t in data["tasks"]):
        raise ValueError(f"任务已存在：{task_id}；返工请增加版本号")
    date = today()
    episode_dir, delivery_dir = template_path(profile, item, version, date)
    task = {
        "id": task_id,
        "profile": args.profile,
        "item": item,
        "version": version,
        "title": args.title or "",
        "state": "intake",
        "production_authorized": False,
        "authorization_evidence": None,
        "publication_authorized": False,
        "publication_authorization_evidence": None,
        "created_on": date,
        "updated_on": date,
        "episode_dir": episode_dir,
        "delivery_dir": delivery_dir,
        "source": profile["source"].format(item_lower=item.lower()),
        "evidence": [],
        "notes": [],
    }
    if profile.get("picturebook"):
        task["reading_gate"] = True
    data["tasks"].append(task)
    data["updated_on"] = date
    save_json(TASKS_FILE, data)
    print(f"已登记 {task_id}（intake，未授权）。先核对稿源和确认范围；不会自动开工。")
    print(f"工程目录：{episode_dir}\n交付目录：{delivery_dir}")


def cmd_batch(args):
    items = [value.strip() for value in args.items.split(",") if value.strip()]
    if not items:
        raise ValueError("请提供至少一个编号")
    existing = {t["id"].lower() for t in load_json(TASKS_FILE)["tasks"]}
    profiles = load_json(PROFILES_FILE)["profiles"]
    profile = profiles.get(args.profile)
    if not profile:
        raise ValueError(f"未知profile：{args.profile}")
    for item in items:
        task_id = f"{item}-{args.version}"
        if task_id.lower() in existing:
            raise ValueError(f"任务已存在：{task_id}；未新增本批次任何任务")
        if not re.fullmatch(profile["item_pattern"], item):
            raise ValueError(f"{item}不符合profile {args.profile} 的编号格式")
    if len({item.lower() for item in items}) != len(items):
        raise ValueError("本批次包含重复编号；未新增任何任务")
    for item in items:
        cmd_new(argparse.Namespace(profile=args.profile, item=item, version=args.version, title=""))
    print(f"已将{len(items)}项逐集登记为未授权intake；批次登记本身不会触发制作。")


def cmd_authorize(args):
    if not args.evidence.strip():
        raise ValueError("必须写明用户明确授权的证据")
    data = load_json(TASKS_FILE)
    task = get_task(data, args.task_id)
    if task["state"] in ("accepted", "synced", "published"):
        raise ValueError("已完成任务不能重复授权；如需返工请创建新版本")
    task["production_authorized"] = True
    task["authorization_evidence"] = args.evidence.strip()
    task["updated_on"] = today()
    data["updated_on"] = today()
    save_json(TASKS_FILE, data)
    print(f"已记录 {task['id']} 的制作授权证据。下一步仍需检查稿源、审核门与依赖。")


def cmd_authorize_publish(args):
    if not args.evidence.strip():
        raise ValueError("必须写明用户明确授权的平台发布证据")
    data = load_json(TASKS_FILE)
    task = get_task(data, args.task_id)
    task["publication_authorized"] = True
    task["publication_authorization_evidence"] = args.evidence.strip()
    task["updated_on"] = today()
    data["updated_on"] = today()
    save_json(TASKS_FILE, data)
    print(f"已单独记录 {task['id']} 的平台发布授权。实际发布后再记录published状态。")


def cmd_set_state(args):
    profiles = load_json(PROFILES_FILE)
    if args.state not in profiles["states"]:
        raise ValueError(f"未知状态：{args.state}")
    if not args.evidence.strip():
        raise ValueError("状态变更必须附带证据说明")
    data = load_json(TASKS_FILE)
    task = get_task(data, args.task_id)
    current_state = task["state"]
    if args.state not in ALLOWED_TRANSITIONS[current_state]:
        allowed = ", ".join(sorted(ALLOWED_TRANSITIONS[current_state])) or "无（已是终态）"
        raise ValueError(f"不允许跳过阶段：{current_state} → {args.state}；当前可进入：{allowed}")
    if args.state in ("in_progress", "technical_review", "user_review", "accepted", "synced", "published"):
        if not task.get("production_authorized") or not task.get("authorization_evidence"):
            raise ValueError("制作授权缺失：先获得用户明确授权并运行authorize")
    if args.state == "published" and "发布" not in args.evidence:
        raise ValueError("发布状态证据必须说明平台发布事实")
    if args.state == "published" and not task.get("publication_authorized"):
        raise ValueError("平台发布授权缺失：先获得用户明确发布授权并运行authorize-publish")
    if task.get("reading_gate") and args.state in {"user_review", "accepted", "synced", "published"}:
        interpreter = ROOT / ".venv/bin/python"
        cmd = [str(interpreter) if interpreter.exists() else sys.executable,
               str(ROOT / "local/picturebook/gate.py"), str(ROOT / task["episode_dir"])]
        if args.state != "user_review":
            cmd.append("--release")
        if subprocess.run(cmd, cwd=ROOT).returncode:
            raise ValueError("读音或字幕检查未通过，请核对该版本。")
    task["state"] = args.state
    task.setdefault("evidence", []).append(args.evidence.strip())
    task["updated_on"] = today()
    data["updated_on"] = today()
    save_json(TASKS_FILE, data)
    print(f"已更新 {task['id']} → {args.state}")


def parser():
    p = argparse.ArgumentParser(description="仓库内视频任务队列和状态门")
    sub = p.add_subparsers(dest="command", required=True)
    profile_choices = tuple(load_json(PROFILES_FILE)["profiles"])
    q = sub.add_parser("queue", help="显示任务队列")
    q.add_argument("--profile", choices=profile_choices)
    q.add_argument("--active", action="store_true", help="隐藏已验收/同步/发布任务")
    q.set_defaults(func=cmd_queue)
    s = sub.add_parser("show", help="显示任务详情")
    s.add_argument("task_id")
    s.add_argument("--stage", choices=("story", "editing"), help="只列出本阶段需要阅读的文档")
    s.set_defaults(func=cmd_show)
    c = sub.add_parser("check", help="检查任务ID、状态和授权门")
    c.set_defaults(func=cmd_check)
    n = sub.add_parser("new", help="登记一个待处理任务，不授予制作权限")
    n.add_argument("--profile", required=True, choices=profile_choices)
    n.add_argument("--item", required=True)
    n.add_argument("--version", default="v001")
    n.add_argument("--title", default="")
    n.set_defaults(func=cmd_new)
    b = sub.add_parser("batch", help="逐集登记一批未授权任务")
    b.add_argument("--profile", required=True, choices=profile_choices)
    b.add_argument("--items", required=True, help="逗号分隔编号，例如WMW006,WMW007")
    b.add_argument("--version", default="v001")
    b.set_defaults(func=cmd_batch)
    a = sub.add_parser("authorize", help="记录明确制作授权证据")
    a.add_argument("task_id")
    a.add_argument("--evidence", required=True)
    a.set_defaults(func=cmd_authorize)
    ap = sub.add_parser("authorize-publish", help="单独记录平台发布授权")
    ap.add_argument("task_id")
    ap.add_argument("--evidence", required=True)
    ap.set_defaults(func=cmd_authorize_publish)
    u = sub.add_parser("set-state", help="带证据更新任务状态")
    u.add_argument("task_id")
    u.add_argument("--state", required=True)
    u.add_argument("--evidence", required=True)
    u.set_defaults(func=cmd_set_state)
    return p


def main():
    args = parser().parse_args()
    try:
        result = args.func(args)
        return result if isinstance(result, int) else 0
    except (ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
