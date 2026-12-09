#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""runner.py — 两臂 wiki 对照实验的批量答题 runner（零第三方依赖）。

每次运行：
  - 一个独立的 `claude -p` 进程
  - cwd 锁死在该臂 wiki 目录
  - `--restricted` + `--permission-prompts none`：文件工具无法越出 cwd，
    读 raw / 另一臂会被直接拒绝
  - `--agents` 加载固定的 wiki-answerer 定义（固定 prompt 不靠手工输入）
  - 题目通过 stdin 传入

用法：
  python runner.py --tasks tasks/pilot.jsonl --repeats 2 --jobs 2
  python runner.py --tasks tasks/all.jsonl --model deepseek-flash --jobs 6
  python runner.py --tasks tasks/pilot.jsonl --dry-run

产物：
  out/<run_id>.jsonl   stream-json 原始 transcript
  out/<run_id>.json    结构化记录（含最终答案、引用、拒绝记录）
  arm-key.json         task_id -> {A: 真实臂, B: 真实臂}，评分结束后再解盲
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RUNS_DIR = Path(__file__).resolve().parent
DATA_DIR = RUNS_DIR / "data"
EXPERIMENT_DIR = RUNS_DIR.parent
MASTER = EXPERIMENT_DIR.parent.parent

AGENT_NAME = "wiki-answerer"
DEFAULT_AGENT_MD = RUNS_DIR / "agents" / f"{AGENT_NAME}.md"
ARMS = {
    "html": DATA_DIR / "arms" / "html",
    "md": DATA_DIR / "arms" / "md",
}
OUT_DIR = DATA_DIR / "out"
ARM_KEY = DATA_DIR / "arm-key.json"
CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def find_claude() -> str:
    exe = shutil.which("claude.exe")
    if exe:
        return exe
    cmd = shutil.which("claude.cmd")
    if cmd:
        p = Path(cmd).parent / "node_modules" / "@anthropic-ai" / "claude-code" / "bin" / "claude.exe"
        if p.exists():
            return str(p)
    shim = shutil.which("claude")
    if shim:
        return shim
    raise SystemExit("找不到 claude CLI；请把 claude 加入 PATH，或用 --claude 指定。")


def parse_agent_md(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        raise SystemExit(f"agent 定义格式不认识：{path}")
    front, body = m.group(1), m.group(2).strip()
    meta = {}
    for line in front.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    tools = [x.strip() for x in meta.get("tools", "").split(",") if x.strip()]
    return {
        "description": meta.get("description", ""),
        "prompt": body,
        "tools": tools,
    }


def load_tasks(path: Path) -> list[dict]:
    tasks = []
    if path.suffix.lower() == ".jsonl":
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            tasks.append(d)
    else:
        data = json.loads(path.read_text(encoding="utf-8"))
        tasks = data if isinstance(data, list) else data.get("tasks", [])
    for i, t in enumerate(tasks, 1):
        if not t.get("task_id") or not t.get("question"):
            raise SystemExit(f"tasks[{i}] 缺 task_id 或 question")
    return tasks


def labels_for(task_id: str) -> dict[str, str]:
    """按 task_id 确定性决定 A/B 对应哪一臂，保证断点续跑时映射不变。"""
    h = int(hashlib.sha256(task_id.encode("utf-8")).hexdigest(), 16)
    order = ["html", "md"]
    if h % 2:
        order.reverse()
    return {"A": order[0], "B": order[1]}


def compact_stream(text: str) -> str:
    """去掉 CLI 的 thinking_tokens 进度点，只留 init/assistant/user/result。"""
    lines = []
    for line in text.splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            lines.append(line)
            continue
        if d.get("type") == "system" and d.get("subtype") == "thinking_tokens":
            continue
        lines.append(line)
    return "\n".join(lines) + "\n"


def parse_stream(text: str) -> tuple[str, list[dict]]:
    result, events = "", []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        events.append(d)
        if d.get("type") == "result" and isinstance(d.get("result"), str):
            result = d["result"]
    return result, events


def run_one(
    *,
    claude: str,
    agent_json: Path,
    task: dict,
    arm_name: str,
    arm_label: str,
    repeat: int,
    model: str | None,
    timeout: int,
    dry_run: bool,
    keep_raw: bool,
) -> dict:
    task_id = task["task_id"]
    run_id = f"{task_id}__{arm_label}__r{repeat}"
    task_out = OUT_DIR / task_id
    task_out.mkdir(parents=True, exist_ok=True)
    transcript = task_out / f"{run_id}.jsonl"
    record_path = task_out / f"{run_id}.json"
    stderr_path = task_out / f"{run_id}.stderr.txt"

    if record_path.exists():
        try:
            old = json.loads(record_path.read_text(encoding="utf-8"))
            if old.get("status") == "ok":
                return {"run_id": run_id, "skipped": True}
        except Exception:
            pass

    cmd = [
        claude,
        "-p",
        "--agents",
        str(agent_json),
        "--agent",
        AGENT_NAME,
        "--restricted",
        "--permission-prompts",
        "none",
        "--output-format",
        "stream-json",
        "--verbose",
    ]
    if model:
        cmd += ["--model", model]

    if dry_run:
        print(f"[dry-run] cwd={ARMS[arm_name]} run_id={run_id}")
        return {"run_id": run_id, "dry_run": True}

    started = now()
    t0 = time.time()
    timed_out = False
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(ARMS[arm_name]),
            input=task["question"].encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            creationflags=CREATE_NO_WINDOW,
        )
        stdout = proc.stdout.decode("utf-8", errors="replace")
        stderr = proc.stderr.decode("utf-8", errors="replace")
        exit_code = proc.returncode
    except subprocess.TimeoutExpired as e:
        stdout = (e.stdout or b"").decode("utf-8", errors="replace")
        stderr = (e.stderr or b"").decode("utf-8", errors="replace")
        exit_code = -1
        timed_out = True

    ended = now()
    transcript.write_text(stdout if keep_raw else compact_stream(stdout), encoding="utf-8")
    stderr_path.write_text(stderr, encoding="utf-8")
    result, events = parse_stream(stdout)

    denials = []
    usage: dict = {}
    cost = None
    num_turns = None
    for d in reversed(events):
        if d.get("type") == "result":
            denials = d.get("permission_denials") or []
            usage = d.get("usage") or {}
            cost = d.get("total_cost_usd")
            num_turns = d.get("num_turns")
            break

    record = {
        "run_id": run_id,
        "task_id": task_id,
        "question": task.get("question", ""),
        "arm_label": arm_label,
        "repeat": repeat,
        "model": model,
        "agent_sha256": hashlib.sha256(agent_json.read_bytes()).hexdigest(),
        "started_at": started,
        "ended_at": ended,
        "duration_s": round(time.time() - t0, 1),
        "exit_code": exit_code,
        "timed_out": timed_out,
        "transcript": str(transcript.relative_to(RUNS_DIR)).replace("\\", "/"),
        "stderr": str(stderr_path.relative_to(RUNS_DIR)).replace("\\", "/"),
        "answer": result,
        "permission_denials": denials,
        "usage": {
            "input_tokens": usage.get("input_tokens"),
            "output_tokens": usage.get("output_tokens"),
            "cache_read_input_tokens": usage.get("cache_read_input_tokens"),
            "cache_creation_input_tokens": usage.get("cache_creation_input_tokens"),
            "thinking_tokens": (usage.get("output_tokens_details") or {}).get("thinking_tokens"),
            "cost_usd": cost,
            "num_turns": num_turns,
        },
        "status": "ok" if exit_code == 0 and result else "error",
    }
    record_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"run_id": run_id, "status": record["status"], "denials": len(denials)}


def main() -> None:
    ap = argparse.ArgumentParser(description="两臂 wiki 批量答题 runner")
    ap.add_argument("--tasks", required=True, help="任务 JSONL：每行 {task_id, question}")
    ap.add_argument("--repeats", type=int, default=2, help="每臂重复次数（默认 2）")
    ap.add_argument("--jobs", type=int, default=2, help="总并发进程数（未指定 --jobs-per-arm 时生效）")
    ap.add_argument("--jobs-per-arm", type=int, default=None,
                    help="每臂独立并发数；设置后两臂各用一个线程池，总并发 = 2 × 该值")
    ap.add_argument("--model", default=None, help="固定模型；不传则用环境默认")
    ap.add_argument("--timeout", type=int, default=900, help="单次超时秒数（默认 900）")
    ap.add_argument("--limit", type=int, default=None, help="只跑前 N 道题")
    ap.add_argument("--seed", type=int, default=42, help="运行顺序随机种子")
    ap.add_argument("--agent-md", default=str(DEFAULT_AGENT_MD), help="agent 定义路径")
    ap.add_argument("--claude", default=None, help="claude 可执行文件路径")
    ap.add_argument("--dry-run", action="store_true", help="只打印计划，不调用模型")
    ap.add_argument("--keep-raw-progress", action="store_true",
                    help="保留 CLI 的 thinking_tokens 进度点（默认过滤，transcript 会小很多）")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    agent_md = Path(args.agent_md)
    if not agent_md.exists():
        raise SystemExit(f"找不到 agent 定义：{agent_md}")
    meta = parse_agent_md(agent_md)
    agent_payload = {AGENT_NAME: meta}
    agent_json = OUT_DIR / "agents.json"
    agent_json.write_text(json.dumps(agent_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    for name, p in ARMS.items():
        if not (p / "index.md").exists():
            raise SystemExit(
                f"臂 {name} 的工作区不存在或不完整：{p}\n"
                f"先运行：python {RUNS_DIR / 'prepare_arms.py'} --clean"
            )

    tasks = load_tasks(Path(args.tasks))
    if args.limit:
        tasks = tasks[: args.limit]

    mapping = {t["task_id"]: labels_for(t["task_id"]) for t in tasks}
    existing = {}
    if ARM_KEY.exists():
        try:
            existing = json.loads(ARM_KEY.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = {}
    existing.update(mapping)
    ARM_KEY.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")

    runs = []
    for t in tasks:
        for label, arm_name in mapping[t["task_id"]].items():
            for r in range(1, args.repeats + 1):
                runs.append((t, arm_name, label, r))
    random.Random(args.seed).shuffle(runs)

    print(f"任务 {len(tasks)} 道；运行 {len(runs)} 次")
    print(f"agent: {agent_md}")
    print(f"arm-key: {ARM_KEY}")

    claude = args.claude or find_claude()
    if not args.dry_run:
        print(f"claude: {claude}")

    ok = err = skipped = 0
    lock = threading.Lock()

    def make_future(pool, t, arm_name, label, r):
        return pool.submit(
            run_one,
            claude=claude,
            agent_json=agent_json,
            task=t,
            arm_name=arm_name,
            arm_label=label,
            repeat=r,
            model=args.model,
            timeout=args.timeout,
            dry_run=args.dry_run,
            keep_raw=args.keep_raw_progress,
        )

    def handle(res):
        nonlocal ok, err, skipped
        with lock:
            if res.get("skipped"):
                skipped += 1
                print(f"[skip] {res['run_id']}")
            elif res.get("dry_run"):
                return
            elif res.get("status") == "ok":
                ok += 1
                print(f"[ok]   {res['run_id']}")
            else:
                err += 1
                print(f"[err]  {res['run_id']} denials={res.get('denials', 0)}")

    if args.jobs_per_arm:
        per = max(1, args.jobs_per_arm)
        arm_names = list(ARMS)
        print(f"并发：每臂 {per}，共 {per * len(arm_names)}")
        with ThreadPoolExecutor(max_workers=per) as pool_a, ThreadPoolExecutor(max_workers=per) as pool_b:
            pools = {arm_names[0]: pool_a, arm_names[1]: pool_b}
            futures = [
                make_future(pools[arm_name], t, arm_name, label, r)
                for t, arm_name, label, r in runs
            ]
            for fut in as_completed(futures):
                handle(fut.result())
    else:
        print(f"并发：总 {args.jobs}")
        with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            futures = [
                make_future(pool, t, arm_name, label, r)
                for t, arm_name, label, r in runs
            ]
            for fut in as_completed(futures):
                handle(fut.result())

    print(f"完成：ok={ok} err={err} skipped={skipped}")
    if err:
        sys.exit(1)


if __name__ == "__main__":
    main()
