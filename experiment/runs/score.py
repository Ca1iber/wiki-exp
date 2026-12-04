#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""score.py — 用 wiki-grader agent 对盲评包打五分制分数。

默认纯 LLM 评分；需要人工抽检时传 --audit-fraction 0.15 或 0.20，
会额外生成 audit/<anon_id>.json 空白评分表（不含 LLM 分数）。

用法：
  python score.py --dry-run
  python score.py --jobs 4
  python score.py --audit-fraction 0.15
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RUNS_DIR = Path(__file__).resolve().parent
DATA_DIR = RUNS_DIR / "data"
EXPERIMENT_DIR = RUNS_DIR.parent
KEYS_DIR = EXPERIMENT_DIR / "keys" / "final"
PACKETS_DIR = DATA_DIR / "packets"
SCORES_DIR = DATA_DIR / "scores"
AUDIT_DIR = DATA_DIR / "audit"
GRADER_SANDBOX = DATA_DIR / "grader-sandbox"
AGENT_MD = RUNS_DIR / "agents" / "wiki-grader.md"

sys.path.insert(0, str(RUNS_DIR))
from runner import CREATE_NO_WINDOW, find_claude, parse_agent_md  # noqa: E402

CRITERIA = {
    "结论正确": 2,
    "给出依据": 1,
    "出处正确": 1,
    "后果完整": 1,
}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def extract_json(text: str) -> dict:
    s = (text or "").strip()
    s = re.sub(r"^```(?:json)?\s*", "", s)
    s = re.sub(r"\s*```$", "", s)
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        i, j = s.find("{"), s.rfind("}")
        if i >= 0 and j > i:
            return json.loads(s[i:j + 1])
        raise


def validate_score(obj: dict) -> tuple[dict, list[str], int]:
    issues = []
    crit = {}
    total = 0
    for name, mx in CRITERIA.items():
        item = obj.get(name) or {}
        try:
            raw_pts = float(item.get("points", item.get("score", 0)))
        except (TypeError, ValueError):
            raw_pts = 0.0
        if abs(raw_pts - round(raw_pts)) > 1e-9:
            issues.append(f"{name}={raw_pts} 不是整数，已按四舍五入处理")
            pts = int(math.floor(raw_pts + 0.5))
        else:
            pts = int(round(raw_pts))
        if not (0 <= pts <= mx):
            issues.append(f"{name}={pts} 超出 0–{mx}")
            pts = max(0, min(mx, pts))
        crit[name] = {"points": pts, "evidence": str(item.get("evidence", ""))}
        total += pts
    hal = obj.get("幻觉") or {}
    try:
        raw_pen = float(hal.get("penalty", hal.get("points", 0)))
    except (TypeError, ValueError):
        raw_pen = 0.0
    if abs(raw_pen - round(raw_pen)) > 1e-9:
        issues.append(f"幻觉={raw_pen} 不是整数")
    pen = int(round(raw_pen))
    if pen not in (0, -1):
        issues.append(f"幻觉={pen} 应为 0 或 -1")
        pen = -1 if pen < 0 else 0
    crit["幻觉"] = {"penalty": pen, "evidence": str(hal.get("evidence", ""))}
    total = max(0, min(5, total + pen))
    return crit, issues, total


def run_one(claude: str, grader_json: Path, packet_path: Path, anon_map: dict,
            model: str | None, timeout: int, dry_run: bool) -> dict:
    packet = json.loads(packet_path.read_text(encoding="utf-8"))
    anon_id = packet["anon_id"]
    task_id = packet["task_id"]
    out_path = SCORES_DIR / task_id / f"{anon_id}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        return {"anon_id": anon_id, "skipped": True}

    key_path = KEYS_DIR / f"{task_id}.json"
    if not key_path.exists():
        return {"anon_id": anon_id, "skipped": True, "reason": "no key"}
    key = json.loads(key_path.read_text(encoding="utf-8"))

    run_id = anon_map.get(anon_id, "")
    mech_summary = None
    mech_path = DATA_DIR / "mech" / task_id / f"{run_id}.json"
    if run_id and mech_path.exists():
        m = json.loads(mech_path.read_text(encoding="utf-8"))
        mech_summary = {
            "citations_total": m.get("citations_total"),
            "citations_missing": m.get("citations_missing", []),
            "quotes_total": m.get("quotes_total"),
            "quotes_in_cited_pages": m.get("quotes_in_cited_pages"),
        }

    user_msg = (
        "## 题目\n" + packet.get("question", "") + "\n\n"
        "## 答案键\n```json\n" + json.dumps(key, ensure_ascii=False, indent=2) + "\n```\n\n"
        "## 待评答案\n```json\n" + json.dumps(packet, ensure_ascii=False, indent=2) + "\n```\n\n"
        "## 机械检查\n```json\n" + json.dumps(mech_summary, ensure_ascii=False, indent=2) + "\n```\n"
    )

    if dry_run:
        print(f"[dry-run] {anon_id}")
        return {"anon_id": anon_id, "dry_run": True}

    cmd = [
        claude, "-p",
        "--agents", str(grader_json), "--agent", "wiki-grader",
        "--restricted", "--permission-prompts", "none",
        "--output-format", "json",
    ]
    if model:
        cmd += ["--model", model]

    t0 = time.time()
    try:
        proc = subprocess.run(
            cmd, cwd=str(GRADER_SANDBOX), input=user_msg.encode("utf-8"),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=timeout, creationflags=CREATE_NO_WINDOW,
        )
        raw = proc.stdout.decode("utf-8", errors="replace")
        err = proc.stderr.decode("utf-8", errors="replace")
        code = proc.returncode
    except subprocess.TimeoutExpired:
        raw, err, code = "", "timeout", -1

    result_text = ""
    model_used = model
    try:
        outer = json.loads(raw)
        result_text = outer.get("result", "")
        names = list((outer.get("modelUsage") or {}).keys())
        if names:
            model_used = ",".join(names)
    except json.JSONDecodeError:
        result_text = raw

    try:
        obj = extract_json(result_text)
        crit, issues, total = validate_score(obj)
        reported = obj.get("total")
        if reported is not None:
            try:
                if abs(float(reported) - total) > 1e-9:
                    issues.append(f"total_reported={reported} 与重算 {total} 不一致")
            except (TypeError, ValueError):
                issues.append(f"total_reported={reported!r} 不是数字")
        status = "ok" if not issues else "ok_with_issues"
    except Exception as e:  # noqa: BLE001
        crit, issues, total, reported = {}, [f"parse error: {e}"], None, None
        status = "error"

    record = {
        "anon_id": anon_id,
        "task_id": task_id,
        "rater": "llm",
        "model": model_used,
        "rubric_version": "5-point-v1",
        "criteria": crit,
        "total_reported": reported,
        "total": total,
        "issues": issues,
        "status": status,
        "duration_s": round(time.time() - t0, 1),
        "finished_at": now(),
        "raw_result": result_text,
        "stderr": err[-2000:],
    }
    out_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"anon_id": anon_id, "status": status, "total": total}


def write_audit(frac: float, seed: int) -> None:
    packets = sorted(PACKETS_DIR.glob("*/*.json"))
    scored = {p.stem for p in SCORES_DIR.rglob("*.json")}
    packets = [p for p in packets if p.stem in scored]
    n = max(1, round(len(packets) * frac))
    rng = random.Random(seed)
    picked = rng.sample(packets, min(n, len(packets)))
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    for p in picked:
        packet = json.loads(p.read_text(encoding="utf-8"))
        dst = AUDIT_DIR / packet["task_id"] / p.name
        if dst.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        sheet = {
            "anon_id": packet["anon_id"],
            "task_id": packet["task_id"],
            "question": packet.get("question", ""),
            "final_answer": packet.get("final_answer", ""),
            "citations": packet.get("citations", []),
            "trace": packet.get("trace", ""),
            "scores": {k: {"points": None, "evidence": ""} for k in CRITERIA},
            "幻觉": {"penalty": None, "evidence": ""},
            "total": None,
            "rater": "human",
        }
        dst.write_text(json.dumps(sheet, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"audit: {len(picked)} 份（{frac:.0%}）")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--model", default=None)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--audit-fraction", type=float, default=0.0,
                    help="人工抽检比例，如 0.15 / 0.20；默认 0（纯 LLM）")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    SCORES_DIR.mkdir(parents=True, exist_ok=True)
    GRADER_SANDBOX.mkdir(parents=True, exist_ok=True)
    meta = parse_agent_md(AGENT_MD)
    grader_json = DATA_DIR / "out" / "grader-agents.json"
    grader_json.write_text(
        json.dumps({"wiki-grader": meta}, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    packets = sorted(PACKETS_DIR.glob("*/*.json"))
    if args.limit:
        packets = packets[: args.limit]
    print(f"待评 {len(packets)} 份；并发 {args.jobs}")

    claude = find_claude()
    anon_map_path = PACKETS_DIR / "anon-map.json"
    anon_map = json.loads(anon_map_path.read_text(encoding="utf-8")) if anon_map_path.exists() else {}
    ok = err = skipped = 0
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = [
            pool.submit(run_one, claude, grader_json, p, anon_map, args.model, args.timeout, args.dry_run)
            for p in packets
        ]
        for fut in as_completed(futures):
            r = fut.result()
            if r.get("skipped"):
                skipped += 1
            elif r.get("dry_run"):
                continue
            elif r.get("status", "").startswith("ok"):
                ok += 1
                print(f"[ok] {r['anon_id']} total={r.get('total')}")
            else:
                err += 1
                print(f"[err] {r['anon_id']}")

    print(f"完成：ok={ok} err={err} skipped={skipped}")
    if args.audit_fraction > 0:
        write_audit(args.audit_fraction, args.seed)


if __name__ == "__main__":
    main()
