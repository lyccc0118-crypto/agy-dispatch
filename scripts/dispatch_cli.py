#!/usr/bin/env python3
"""Pure-stdlib CLI for Cloud Kiro to create tasks, send follow-ups, and inspect PC1 Antigravity status."""
import argparse
from datetime import datetime, timezone, timedelta
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"
CST = timezone(timedelta(hours=8))


def ensure_dirs():
    for sub in ("inbox", "followup", "active", "done"):
        (TASKS / sub).mkdir(parents=True, exist_ok=True)
        gitkeep = TASKS / sub / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.write_text("", encoding="utf-8")


def slugify(s: str) -> str:
    ascii_part = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return (ascii_part[:24] or "task").strip("-")


def git_commit(paths, message: str):
    rels = [str(pathlib.Path(p).resolve().relative_to(ROOT)) for p in paths]
    subprocess.run(["git", "add", "--", *rels], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-m", message], cwd=ROOT, check=True)


def cmd_new(args):
    ensure_dirs()
    now = datetime.now(CST)
    ts = now.strftime("%Y%m%d-%H%M%S")
    task_id = f"TASK-{ts}-{slugify(args.slug or args.title)}"
    payload = {
        "task_id": task_id,
        "title": args.title.strip(),
        "workspace": (args.workspace or "").strip(),
        "branch": (args.branch or "").strip(),
        "model": (args.model or "pro").strip(),
        "created_at": now.isoformat(timespec="seconds"),
        "created_by": "jdcloud-kiro",
        "prompt": args.prompt.strip(),
    }
    out = TASKS / "inbox" / f"{task_id}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    if not args.no_commit:
        git_commit([out], f"dispatch(new): {task_id} - {payload['title']}")
    print(f"CREATED {task_id}")
    print(f"FILE {out.relative_to(ROOT)}")


def cmd_followup(args):
    ensure_dirs()
    task_id = args.task.strip()
    if not re.fullmatch(r"TASK-[A-Za-z0-9_-]{6,80}", task_id):
        sys.exit(f"ERROR: invalid task_id: {task_id}")
    now = datetime.now(CST)
    ts = now.strftime("%Y%m%d-%H%M%S")
    fid = f"FOLLOWUP-{ts}-{task_id}"
    payload = {
        "followup_id": fid,
        "task_id": task_id,
        "created_at": now.isoformat(timespec="seconds"),
        "created_by": "jdcloud-kiro",
        "message": args.message.strip(),
    }
    out = TASKS / "followup" / f"{fid}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    if not args.no_commit:
        git_commit([out], f"dispatch(followup): {task_id}")
    print(f"CREATED_FOLLOWUP {fid} -> {task_id}")


def cmd_status(_args):
    ensure_dirs()
    for section, folder in [("INBOX (待本机接单)", "inbox"), ("FOLLOWUP (待送达催办)", "followup"), ("ACTIVE (本机执行中)", "active"), ("DONE (最近完成)", "done")]:
        files = sorted((TASKS / folder).glob("*.json"), reverse=(folder == "done"))
        print(f"=== {section}: {len(files)} ===")
        for f in files[:15]:
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                print(f"  - {f.name} (unreadable)")
                continue
            tid = d.get("task_id", f.stem)
            title = d.get("title") or d.get("message", "")[:40]
            st = d.get("status", folder)
            extra = ""
            if d.get("run_state"):
                extra += f" [{d['run_state']}]"
            if d.get("updated_at") or d.get("created_at"):
                extra += f" ({d.get('updated_at') or d.get('created_at')})"
            print(f"  - {tid} | {st}{extra} | {title}")


def cmd_show(args):
    tid = args.task.strip()
    found = False
    for sub in ("inbox", "active", "done"):
        jf = TASKS / sub / f"{tid}.json"
        mf = TASKS / sub / f"{tid}.md"
        if jf.exists():
            found = True
            print(f"--- [{sub.upper()} JSON] {jf.relative_to(ROOT)} ---")
            print(jf.read_text(encoding="utf-8"))
        if mf.exists():
            found = True
            print(f"--- [{sub.upper()} REPORT] {mf.relative_to(ROOT)} ---")
            print(mf.read_text(encoding="utf-8"))
    if not found:
        sys.exit(f"NOT_FOUND: {tid}")


def main():
    ap = argparse.ArgumentParser(description="Kiro <-> PC1 Antigravity dispatch helper")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_new = sub.add_parser("new", help="Create a new task for PC1 Antigravity")
    p_new.add_argument("--title", required=True)
    p_new.add_argument("--prompt", required=True)
    p_new.add_argument("--workspace", default="")
    p_new.add_argument("--branch", default="")
    p_new.add_argument("--slug", default="")
    p_new.add_argument("--model", default="pro")
    p_new.add_argument("--no-commit", action="store_true")
    p_new.set_defaults(func=cmd_new)

    p_fu = sub.add_parser("followup", help="Send a follow-up / prod message to an active or paused task")
    p_fu.add_argument("--task", required=True)
    p_fu.add_argument("--message", required=True)
    p_fu.add_argument("--no-commit", action="store_true")
    p_fu.set_defaults(func=cmd_followup)

    p_st = sub.add_parser("status", help="List inbox, active, and done tasks")
    p_st.set_defaults(func=cmd_status)

    p_sh = sub.add_parser("show", help="Show full details and report of a task")
    p_sh.add_argument("--task", required=True)
    p_sh.set_defaults(func=cmd_show)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
