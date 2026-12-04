#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mech_check.py — 评分前的机械检查（不判语义）。

对每次运行检查：
  - 引用页面是否存在于该臂工作区；
  - final key 的逐字 quote 是否能在「被引用的页面」或「答案正文」里找到。

产物：mech/<run_id>.json
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RUNS_DIR = Path(__file__).resolve().parent
DATA_DIR = RUNS_DIR / "data"
EXPERIMENT_DIR = RUNS_DIR.parent
MASTER = EXPERIMENT_DIR.parent.parent
OUT_DIR = DATA_DIR / "out"
ANSWERS_DIR = DATA_DIR / "answers"
MECH_DIR = DATA_DIR / "mech"
ARMS_DIR = DATA_DIR / "arms"
KEYS_DIR = EXPERIMENT_DIR / "keys" / "final"
ARM_KEY = DATA_DIR / "arm-key.json"


def norm(s: str) -> str:
    s = html.unescape(s or "")
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    s = re.sub(r"[`*_>#\[\]]", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def resolve_citation(arm_root: Path, cit: str) -> Path | None:
    c = cit.replace("\\", "/").strip().lstrip("./")
    for suffix in ("", ".md", ".htm", ".html"):
        p = arm_root / (c + suffix)
        if p.is_file():
            return p
    name = Path(c).name
    p = arm_root / "tdc-html" / "raw" / name
    if p.is_file():
        return p
    return None


def parse_run_id(run_id: str) -> tuple[str, str]:
    parts = run_id.rsplit("__", 2)
    if len(parts) == 3:
        return parts[0], parts[1]
    return run_id, ""


def main() -> None:
    MECH_DIR.mkdir(parents=True, exist_ok=True)
    arm_map = json.loads(ARM_KEY.read_text(encoding="utf-8")) if ARM_KEY.exists() else {}

    n = 0
    for p in sorted(OUT_DIR.rglob("*.json")):
        if p.name in ("agents.json", "grader-agents.json"):
            continue
        try:
            rec = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if rec.get("status") != "ok":
            continue
        run_id = rec["run_id"]
        task_id, label = parse_run_id(run_id)
        arm = (arm_map.get(task_id) or {}).get(label)
        if not arm:
            continue
        arm_root = ARMS_DIR / arm
        ans_path = ANSWERS_DIR / task_id / f"{run_id}.json"
        if not ans_path.exists():
            continue
        ans = json.loads(ans_path.read_text(encoding="utf-8"))

        citations = ans.get("citations", [])
        missing = []
        cited_text = []
        for c in citations:
            fp = resolve_citation(arm_root, c)
            if fp is None:
                missing.append(c)
            else:
                cited_text.append(norm(fp.read_text(encoding="utf-8", errors="replace")))
        joined = "\n".join(cited_text)

        key_path = KEYS_DIR / f"{task_id}.json"
        quotes = []
        if key_path.exists():
            key = json.loads(key_path.read_text(encoding="utf-8"))
            quotes = [kp.get("quote", "") for kp in key.get("key_points", []) if kp.get("quote")]

        answer_norm = norm(ans.get("final_answer", ""))
        quote_checks = []
        for q in quotes:
            nq = norm(q)
            quote_checks.append({
                "quote": q,
                "in_cited_pages": bool(nq and nq in joined),
                "in_answer": bool(nq and nq in answer_norm),
            })

        out = {
            "run_id": run_id,
            "task_id": task_id,
            "arm": arm,
            "citations_total": len(citations),
            "citations_missing": missing,
            "quotes_total": len(quote_checks),
            "quotes_in_cited_pages": sum(1 for q in quote_checks if q["in_cited_pages"]),
            "quotes_in_answer": sum(1 for q in quote_checks if q["in_answer"]),
            "quote_checks": quote_checks,
        }
        (MECH_DIR / task_id).mkdir(parents=True, exist_ok=True)
        (MECH_DIR / task_id / f"{run_id}.json").write_text(
            json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        n += 1

    print(f"mech: {n} 条")


if __name__ == "__main__":
    main()
