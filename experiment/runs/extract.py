#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""extract.py — 从 out/*.json 抽取答案结构，并生成盲评包。

产物：
  answers/<run_id>.json    trace / final_answer / citations / uncertainty / tool_calls
  packets/<anon_id>.json   盲评包（去掉 arm_label 和 run_id）
  packets/anon-map.json    anon_id -> run_id（评分结束后解盲用）
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RUNS_DIR = Path(__file__).resolve().parent
DATA_DIR = RUNS_DIR / "data"
OUT_DIR = DATA_DIR / "out"
ANSWERS_DIR = DATA_DIR / "answers"
PACKETS_DIR = DATA_DIR / "packets"

HEAD_RE = re.compile(r"^##\s*(Trace|最终答案|引用|不确定)\s*$", re.M)
KEY_MAP = {"Trace": "trace", "最终答案": "final_answer", "引用": "citations", "不确定": "uncertainty"}


def split_sections(text: str) -> dict[str, str]:
    ms = list(HEAD_RE.finditer(text or ""))
    if not ms:
        return {"final_answer": (text or "").strip()}
    out = {}
    for i, m in enumerate(ms):
        name = KEY_MAP[m.group(1)]
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        out[name] = text[m.end():end].strip()
    return out


def parse_citations(block: str) -> list[str]:
    found = []
    for line in (block or "").splitlines():
        line = line.strip().lstrip("-*• ").strip()
        if not line:
            continue
        hits = re.findall(r"\[\[([^\]]+)\]\]", line)
        if hits:
            found += hits
        else:
            cand = line.strip("` ").strip()
            if "/" in cand or cand.endswith((".md", ".htm", ".html")):
                found.append(cand)
    seen, out = set(), []
    for c in found:
        c = c.strip().strip("`").replace("\\", "/")
        if c and c not in seen:
            seen.add(c)
            out.append(c)
    return out


def tool_result_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    return ""


def parse_transcript(transcript: Path) -> tuple[list[dict], list[str], int]:
    calls, thoughts, result_chars = [], [], 0
    pending: dict[str, dict] = {}
    if not transcript.exists():
        return calls, thoughts, result_chars
    for line in transcript.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("type") == "user":
            content = (d.get("message") or {}).get("content")
            if isinstance(content, list):
                for b in content:
                    if not isinstance(b, dict) or b.get("type") != "tool_result":
                        continue
                    result_chars += len(tool_result_text(b.get("content")))
                    call = pending.get(b.get("tool_use_id"))
                    if call is not None:
                        call["is_error"] = bool(b.get("is_error"))
            continue
        if d.get("type") != "assistant":
            continue
        content = (d.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for b in content:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "thinking" and b.get("thinking"):
                thoughts.append(b["thinking"])
            elif b.get("type") == "tool_use":
                call = {
                    "tool": b.get("name", ""),
                    "input": b.get("input", {}),
                    "is_error": None,
                }
                calls.append(call)
                if b.get("id"):
                    pending[b["id"]] = call
    return calls, thoughts, result_chars


def load_questions(tasks_dir: Path) -> dict[str, str]:
    q = {}
    for p in sorted(tasks_dir.glob("*.jsonl")):
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if d.get("task_id") and d.get("question"):
                q[d["task_id"]] = d["question"]
    return q


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    ANSWERS_DIR.mkdir(parents=True, exist_ok=True)
    PACKETS_DIR.mkdir(parents=True, exist_ok=True)
    questions = load_questions(RUNS_DIR / "tasks")

    records = []
    for p in sorted(OUT_DIR.rglob("*.json")):
        if p.name in ("agents.json", "grader-agents.json"):
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if d.get("status") != "ok" or not d.get("answer"):
            continue
        records.append(d)

    by_task: dict[str, list[dict]] = {}
    for d in records:
        sec = split_sections(d["answer"])
        transcript = RUNS_DIR / d.get("transcript", "")
        tool_calls, thinking, result_chars = parse_transcript(transcript)
        ans = {
            "run_id": d["run_id"],
            "task_id": d["task_id"],
            "trace": sec.get("trace", ""),
            "final_answer": sec.get("final_answer", ""),
            "citations": parse_citations(sec.get("citations", "")),
            "uncertainty": sec.get("uncertainty", ""),
            "tool_calls": tool_calls,
            "thinking": thinking,
            "tool_result_chars": result_chars,
        }
        (ANSWERS_DIR / d["task_id"]).mkdir(parents=True, exist_ok=True)
        (ANSWERS_DIR / d["task_id"] / f"{d['run_id']}.json").write_text(
            json.dumps(ans, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        by_task.setdefault(d["task_id"], []).append({"record": d, "answer": ans})

    map_path = PACKETS_DIR / "anon-map.json"
    existing = json.loads(map_path.read_text(encoding="utf-8")) if map_path.exists() else {}
    run_to_anon = {rid: aid for aid, rid in existing.items()}
    used_ids = set(existing.values())
    anon_map = dict(existing)

    rng = random.Random(args.seed)
    n_packets = 0
    for task_id, items in sorted(by_task.items()):
        rng.shuffle(items)
        next_i = 1
        for item in items:
            run_id = item["answer"]["run_id"]
            anon_id = run_to_anon.get(run_id)
            if not anon_id:
                while f"{task_id}__anon{next_i:02d}" in used_ids:
                    next_i += 1
                anon_id = f"{task_id}__anon{next_i:02d}"
                used_ids.add(anon_id)
                run_to_anon[run_id] = anon_id
                anon_map[anon_id] = run_id
                next_i += 1
            ans = item["answer"]
            packet = {
                "anon_id": anon_id,
                "task_id": task_id,
                "question": item["record"].get("question") or questions.get(task_id, ""),
                "trace": ans["trace"],
                "final_answer": ans["final_answer"],
                "citations": ans["citations"],
                "uncertainty": ans["uncertainty"],
            }
            (PACKETS_DIR / task_id).mkdir(parents=True, exist_ok=True)
            (PACKETS_DIR / task_id / f"{anon_id}.json").write_text(
                json.dumps(packet, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            n_packets += 1

    map_path.write_text(
        json.dumps(anon_map, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"answers: {len(records)}；packets: {n_packets}；任务数: {len(by_task)}")


if __name__ == "__main__":
    main()
