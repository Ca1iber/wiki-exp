#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""aggregate.py — 解盲并汇总两臂得分。

按 stages 的统一约定，每道题一个子目录：
  data/aggregate/<task_id>/summary.json
  data/aggregate/<task_id>/summary.md
另有一份全局汇总：
  data/aggregate/all/summary.json
  data/aggregate/all/summary.md
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RUNS_DIR = Path(__file__).resolve().parent
DATA_DIR = RUNS_DIR / "data"
PACKETS_DIR = DATA_DIR / "packets"
SCORES_DIR = DATA_DIR / "scores"
OUT_DIR = DATA_DIR / "out"
ANSWERS_DIR = DATA_DIR / "answers"
ARM_KEY = DATA_DIR / "arm-key.json"
AGG_DIR = DATA_DIR / "aggregate"


def parse_run_id(run_id: str) -> tuple[str, str]:
    parts = run_id.rsplit("__", 2)
    if len(parts) == 3:
        return parts[0], parts[1]
    return run_id, ""


def mean(xs):
    return round(statistics.mean(xs), 3) if xs else None


def sd(xs):
    return round(statistics.stdev(xs), 3) if len(xs) > 1 else None


def load_usage() -> dict[str, dict]:
    usage = {}
    for p in OUT_DIR.glob("*/*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if d.get("run_id") and d.get("usage"):
            usage[d["run_id"]] = d["usage"]
    return usage


def load_denials() -> dict[str, int]:
    m = {}
    for p in OUT_DIR.glob("*/*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if d.get("run_id"):
            m[d["run_id"]] = len(d.get("permission_denials") or [])
    return m


def _rel(path: str) -> str:
    s = str(path).replace("\\", "/")
    m = re.search(r"/arms/[^/]+/(.+)", s)
    return m.group(1) if m else s


def _category(path: str) -> str:
    rel = _rel(path)
    if re.match(r"^[A-Za-z]:", rel):
        return "(external)"
    parts = [x for x in rel.split("/") if x]
    if len(parts) <= 1:
        return "(root)"
    return parts[0]


def load_tools() -> dict[str, dict]:
    stats = {}
    for p in ANSWERS_DIR.glob("*/*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        calls = [c for c in (d.get("tool_calls") or []) if isinstance(c, dict)]
        names = [c.get("tool") for c in calls]
        failed_calls = sum(1 for c in calls if c.get("is_error") is True)
        failed_reads = sum(
            1 for c in calls if c.get("tool") == "Read" and c.get("is_error") is True
        )
        read_paths, grep_paths = [], []
        for c in calls:
            tool, inp = c.get("tool"), (c.get("input") or {})
            if c.get("is_error") is True:
                continue
            if tool == "Read" and inp.get("file_path"):
                read_paths.append(_rel(inp["file_path"]))
            elif tool == "Grep" and inp.get("path"):
                grep_paths.append(str(inp["path"]).replace("\\", "/"))

        def is_raw(x: str) -> bool:
            return "/raw/" in x or x.startswith("raw/")

        unique = set(read_paths)
        raw_unique = {x for x in unique if is_raw(x)}
        wiki_unique = unique - raw_unique
        read_dirs = Counter(_category(x) for x in wiki_unique)
        grep_raw = sum(1 for x in grep_paths if is_raw(x))
        modes = Counter(
            (c.get("input") or {}).get("output_mode") or "default"
            for c in calls if c.get("tool") == "Grep"
        )
        stats[d["run_id"]] = {
            "tool_calls": len(calls),
            "reads": names.count("Read"),
            "greps": names.count("Grep"),
            "globs": names.count("Glob"),
            "failed_calls": failed_calls,
            "failed_reads": failed_reads,
            "unique_read_files": len(unique),
            "raw_ref_reads": sum(1 for x in read_paths if is_raw(x)),
            "repeated_reads": len(read_paths) - len(unique),
            "wiki_reads": len(read_paths) - sum(1 for x in read_paths if is_raw(x)),
            "raw_unique_reads": len(raw_unique),
            "wiki_unique_reads": len(wiki_unique),
            "read_dirs": dict(read_dirs),
            "grep_wiki": len(grep_paths) - grep_raw,
            "grep_raw": grep_raw,
            "grep_modes": dict(modes),
            "tool_result_chars": d.get("tool_result_chars") or 0,
        }
    return stats


def load_rows() -> list[dict]:
    anon_map = json.loads((PACKETS_DIR / "anon-map.json").read_text(encoding="utf-8"))
    arm_map = json.loads(ARM_KEY.read_text(encoding="utf-8")) if ARM_KEY.exists() else {}
    usage_map = load_usage()
    tools_map = load_tools()
    denials_map = load_denials()

    rows = []
    for p in sorted(SCORES_DIR.rglob("*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        if s.get("status") == "error":
            continue
        run_id = anon_map.get(s["anon_id"])
        if not run_id:
            continue
        task_id, label = parse_run_id(run_id)
        arm = (arm_map.get(task_id) or {}).get(label)
        if not arm:
            continue
        parts = run_id.rsplit("__", 2)
        repeat = parts[2] if len(parts) == 3 else ""
        crit = s.get("criteria", {})
        u = usage_map.get(run_id, {})
        t = tools_map.get(run_id, {})
        inp = u.get("input_tokens") or 0
        cache = u.get("cache_read_input_tokens") or 0
        out = u.get("output_tokens") or 0
        rows.append({
            "run_id": run_id,
            "task_id": task_id,
            "arm": arm,
            "repeat": repeat,
            "total": s.get("total", 0),
            "结论正确": crit.get("结论正确", {}).get("points", 0),
            "给出依据": crit.get("给出依据", {}).get("points", 0),
            "出处正确": crit.get("出处正确", {}).get("points", 0),
            "后果完整": crit.get("后果完整", {}).get("points", 0),
            "幻觉": crit.get("幻觉", {}).get("penalty", 0),
            "input_tokens": inp,
            "cache_read_tokens": cache,
            "output_tokens": out,
            "total_tokens": inp + cache + out,
            "thinking_tokens": u.get("thinking_tokens") or 0,
            "cost_usd": u.get("cost_usd") or 0.0,
            "num_turns": u.get("num_turns") or 0,
            "tool_calls": t.get("tool_calls", 0),
            "reads": t.get("reads", 0),
            "greps": t.get("greps", 0),
            "globs": t.get("globs", 0),
            "unique_read_files": t.get("unique_read_files", 0),
            "raw_ref_reads": t.get("raw_ref_reads", 0),
            "repeated_reads": t.get("repeated_reads", 0),
            "wiki_reads": t.get("wiki_reads", 0),
            "raw_unique_reads": t.get("raw_unique_reads", 0),
            "grep_wiki": t.get("grep_wiki", 0),
            "grep_raw": t.get("grep_raw", 0),
            "tool_result_chars": t.get("tool_result_chars", 0),
            "read_dirs": t.get("read_dirs", {}),
            "grep_modes": t.get("grep_modes", {}),
            "denied_calls": denials_map.get(run_id, 0),
            "failed_calls": t.get("failed_calls", 0),
            "failed_reads": t.get("failed_reads", 0),
        })
    return rows


def build_summary(rows: list[dict]) -> dict:
    by_arm = defaultdict(list)
    by_task_arm = defaultdict(list)
    for r in rows:
        by_arm[r["arm"]].append(r)
        by_task_arm[(r["task_id"], r["arm"])].append(r)

    arm_summary = {}
    for arm, rs in sorted(by_arm.items()):
        arm_summary[arm] = {
            "n": len(rs),
            "total_mean": mean([r["total"] for r in rs]),
            "total_sd": sd([r["total"] for r in rs]),
            "结论正确_mean": mean([r["结论正确"] for r in rs]),
            "给出依据_mean": mean([r["给出依据"] for r in rs]),
            "出处正确_mean": mean([r["出处正确"] for r in rs]),
            "后果完整_mean": mean([r["后果完整"] for r in rs]),
            "幻觉率": round(sum(1 for r in rs if r["幻觉"] < 0) / len(rs), 3) if rs else None,
            "input_tokens_mean": mean([r["input_tokens"] for r in rs]),
            "cache_read_tokens_mean": mean([r["cache_read_tokens"] for r in rs]),
            "output_tokens_mean": mean([r["output_tokens"] for r in rs]),
            "total_tokens_mean": mean([r["total_tokens"] for r in rs]),
            "thinking_tokens_mean": mean([r["thinking_tokens"] for r in rs]),
            "cost_usd_mean": round(statistics.mean([r["cost_usd"] for r in rs]), 6) if rs else None,
            "cost_usd_total": round(sum(r["cost_usd"] for r in rs), 6),
            "num_turns_mean": mean([r["num_turns"] for r in rs]),
            "tool_calls_mean": mean([r["tool_calls"] for r in rs]),
            "reads_mean": mean([r["reads"] for r in rs]),
            "greps_mean": mean([r["greps"] for r in rs]),
            "unique_read_files_mean": mean([r["unique_read_files"] for r in rs]),
            "raw_ref_reads_mean": mean([r["raw_ref_reads"] for r in rs]),
            "repeated_reads_mean": mean([r["repeated_reads"] for r in rs]),
            "wiki_reads_mean": mean([r["wiki_reads"] for r in rs]),
            "raw_unique_reads_mean": mean([r["raw_unique_reads"] for r in rs]),
            "grep_wiki_mean": mean([r["grep_wiki"] for r in rs]),
            "grep_raw_mean": mean([r["grep_raw"] for r in rs]),
            "tool_result_chars_mean": mean([r["tool_result_chars"] for r in rs]),
            "denied_calls_mean": mean([r["denied_calls"] for r in rs]),
            "failed_calls_mean": mean([r["failed_calls"] for r in rs]),
            "failed_reads_mean": mean([r["failed_reads"] for r in rs]),
            "read_dirs_mean": {
                k: round(sum(r["read_dirs"].get(k, 0) for r in rs) / len(rs), 2)
                for k in sorted({k for r in rs for k in r["read_dirs"]})
            } if rs else {},
            "grep_modes_mean": {
                k: round(sum(r["grep_modes"].get(k, 0) for r in rs) / len(rs), 2)
                for k in sorted({k for r in rs for k in r["grep_modes"]})
            } if rs else {},
        }

    tasks = sorted({r["task_id"] for r in rows})
    paired = []
    for t in tasks:
        a = by_task_arm.get((t, "html"), [])
        b = by_task_arm.get((t, "md"), [])
        if a and b:
            am, bm = mean([x["total"] for x in a]), mean([x["total"] for x in b])
            paired.append({"task_id": t, "html": am, "md": bm,
                           "diff_md_minus_html": round(bm - am, 3)})
    diffs = [p["diff_md_minus_html"] for p in paired]
    wins = {"md": sum(1 for d in diffs if d > 0),
            "html": sum(1 for d in diffs if d < 0),
            "tie": sum(1 for d in diffs if d == 0)}

    return {
        "runs_scored": len(rows),
        "tasks": len(tasks),
        "by_arm": arm_summary,
        "paired": paired,
        "pairwise": {"n_pairs": len(paired), "mean_diff_md_minus_html": mean(diffs), **wins},
    }


def render_md(summary: dict) -> str:
    lines = [
        "| 臂 | n | 总分均值 | sd | 结论 | 依据 | 出处 | 后果 | 幻觉率 |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for arm, s in summary["by_arm"].items():
        lines.append(
            f"| {arm} | {s['n']} | {s['total_mean']} | {s['total_sd']} | "
            f"{s['结论正确_mean']} | {s['给出依据_mean']} | {s['出处正确_mean']} | "
            f"{s['后果完整_mean']} | {s['幻觉率']} |"
        )
    pw = summary["pairwise"]
    lines += [
        "",
        "| 臂 | n | 输入 | 缓存读 | 输出 | 总 token |",
        "|---|---|---|---|---|---|",
    ]
    for arm, s in summary["by_arm"].items():
        lines.append(
            f"| {arm} | {s['n']} | {s['input_tokens_mean']} | {s['cache_read_tokens_mean']} | "
            f"{s['output_tokens_mean']} | {s['total_tokens_mean']} |"
        )
    lines += [
        "",
        "| 臂 | n | 工具调用 | Read | Grep | 去重读页 | raw 指针读 |",
        "|---|---|---|---|---|---|---|",
    ]
    for arm, s in summary["by_arm"].items():
        lines.append(
            f"| {arm} | {s['n']} | {s['tool_calls_mean']} | {s['reads_mean']} | "
            f"{s['greps_mean']} | {s['unique_read_files_mean']} | {s['raw_ref_reads_mean']} |"
        )
    lines += [
        "",
        "| 臂 | Read wiki / raw | 重复读 | 失败 Read | Grep wiki / raw | 工具结果字符 | 被拒调用 |",
        "|---|---|---|---|---|---|---|",
    ]
    for arm, s in summary["by_arm"].items():
        lines.append(
            f"| {arm} | {s['wiki_reads_mean']} / {s['raw_unique_reads_mean']} | "
            f"{s['repeated_reads_mean']} | {s['failed_reads_mean']} | "
            f"{s['grep_wiki_mean']} / {s['grep_raw_mean']} | "
            f"{s['tool_result_chars_mean']} | {s['denied_calls_mean']} |"
        )
    lines += ["", f"配对：{pw['n_pairs']} 题；md 胜 {pw['md']} / html 胜 {pw['html']} / 平 {pw['tie']}；"
                  f"平均差（md − html）= {pw['mean_diff_md_minus_html']}"]
    return "\n".join(lines) + "\n"


def write_summary(dest: Path, summary: dict) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (dest / "summary.md").write_text(render_md(summary), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks-file", default=None, help="只汇总该 JSONL 里的 task_id")
    args = ap.parse_args()

    rows = load_rows()
    if args.tasks_file:
        ids = {
            json.loads(line)["task_id"]
            for line in Path(args.tasks_file).read_text(encoding="utf-8").splitlines()
            if line.strip()
        }
        rows = [r for r in rows if r["task_id"] in ids]

    overall = build_summary(rows)
    write_summary(AGG_DIR / "all", overall)

    by_task = defaultdict(list)
    for r in rows:
        by_task[r["task_id"]].append(r)
    for task_id, task_rows in sorted(by_task.items()):
        write_summary(AGG_DIR / task_id, build_summary(task_rows))

    text = render_md(overall)
    print(text)
    print(f"逐题汇总：{AGG_DIR / '<task_id>' / 'summary.md'}")
    print(f"全局汇总：{AGG_DIR / 'all' / 'summary.md'}")


if __name__ == "__main__":
    main()
