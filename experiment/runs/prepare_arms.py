#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prepare_arms.py — 生成两臂的隔离工作区（wiki + 受控 raw 指针）。

对每个臂：
  1. 把该臂的 wiki 复制到 runs/arms/<arm>/；
  2. 扫描 wiki 页面里所有 `raw/<文件名>` 指针；
  3. 只把这些被明确引用的 raw 文件复制到 runs/arms/<arm>/tdc-html/raw/；
  4. 未被 wiki 引用的 raw 文件一律不进工作区。

这样 `--restricted` 下 agent 只能读到：
  - 本臂 wiki；
  - 页面明确指到的 raw 小节（文件级白名单）。

用法：
  python prepare_arms.py
  python prepare_arms.py --clean   # 覆盖重建
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RUNS_DIR = Path(__file__).resolve().parent
DATA_DIR = RUNS_DIR / "data"
EXPERIMENT_DIR = RUNS_DIR.parent
MASTER = EXPERIMENT_DIR.parent.parent

WIKIS = {
    "html": MASTER / "html-wiki" / "wiki",
    "md": MASTER / "understand-anything-wiki" / "wiki",
}
RAW_ROOT = MASTER / "dorm-wsl-sytest" / "tdc-html" / "raw"
ARMS_DIR = DATA_DIR / "arms"

REF_RE = re.compile(r"raw/([A-Za-z0-9_.\-]+)")


def collect_refs(wiki_dir: Path) -> set[str]:
    refs: set[str] = set()
    for p in wiki_dir.rglob("*.md"):
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in REF_RE.finditer(text):
            name = m.group(1)
            if name and not name.endswith("."):
                refs.add(name)
    return refs


def prepare_arm(name: str, src: Path, clean: bool) -> None:
    if not (src / "index.md").exists():
        raise SystemExit(f"臂 {name} 的 wiki 不完整（缺 index.md）：{src}")
    dest = ARMS_DIR / name
    if dest.exists():
        if not clean:
            raise SystemExit(f"{dest} 已存在；加 --clean 覆盖重建")
        shutil.rmtree(dest)
    shutil.copytree(src, dest)

    refs = collect_refs(dest)
    raw_out = dest / "tdc-html" / "raw"
    copied = missing = 0
    missing_names = []
    for r in sorted(refs):
        srcf = RAW_ROOT / r
        if srcf.is_file():
            raw_out.mkdir(parents=True, exist_ok=True)
            shutil.copy2(srcf, raw_out / r)
            copied += 1
        else:
            missing += 1
            if len(missing_names) < 10:
                missing_names.append(r)

    print(
        f"[{name}] wiki -> {dest}；指针 {len(refs)} 个，"
        f"复制 raw {copied} 个，缺失 {missing} 个"
    )
    if missing_names:
        print(f"[{name}] 缺失示例：{', '.join(missing_names)}")


def main() -> None:
    ap = argparse.ArgumentParser(description="生成两臂隔离工作区")
    ap.add_argument("--clean", action="store_true", help="若已存在则删除重建")
    args = ap.parse_args()

    if not RAW_ROOT.exists():
        raise SystemExit(f"找不到 raw 目录：{RAW_ROOT}")
    ARMS_DIR.mkdir(parents=True, exist_ok=True)
    for name, src in WIKIS.items():
        prepare_arm(name, src, args.clean)


if __name__ == "__main__":
    main()
