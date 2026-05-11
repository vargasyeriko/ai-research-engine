#!/usr/bin/env python3
# ─────────────────────────────────────────────────────────────
# run.py — TRILLION EXPORT STRATEGIST — SINGLE LOOP TESTER
#
# Usage:
#   python run.py        → interactive menu
#   python run.py 3      → run agloop_3 directly
# TRILLION EXPORT STRATEGIST INTELLIGENCE SYSTEM
# ─────────────────────────────────────────────────────────────
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent

ROOT    = _HERE.parent
WB_PATH = ROOT / "_data" / "workbook.xlsx"

# Default labels — overridden at runtime by LOOP_META sheet
_DEFAULT_LABELS = {
    1: "Loop 1 — Landscape Intel",
    2: "Loop 2 — Tactical Moves",
    3: "Loop 3 — Network + Outreach",
    4: "Loop 4 — Deep Research",
}


def _load_loop_labels() -> dict[int, str]:
    """Load loop labels from workbook LOOP_META sheet (set during ignite)."""
    labels = dict(_DEFAULT_LABELS)
    try:
        import openpyxl
        wb = openpyxl.load_workbook(WB_PATH, read_only=True)
        if "LOOP_META" in wb.sheetnames:
            ws = wb["LOOP_META"]
            for row in ws.iter_rows(min_row=2, values_only=True):
                if row and row[0] and int(row[0]) in labels:
                    labels[int(row[0])] = str(row[1] or labels[int(row[0])])
        wb.close()
    except Exception:
        pass
    return labels


def run_loop(n: int) -> int:
    path = _HERE / f"agloop_{n}.py"
    if not path.is_file():
        print(f"   ✗ agloop_{n}.py not found")
        return 1
    labels = _load_loop_labels()
    label  = labels.get(n, f"Loop {n}")
    print(f"\n{'─'*55}")
    print(f"  ▶ running Loop {n}: {label}")
    print(f"{'─'*55}\n")
    return subprocess.run([sys.executable, str(path)], cwd=str(_HERE)).returncode


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        return run_loop(int(sys.argv[1]))

    labels = _load_loop_labels()
    menu = f"""
╔══════════════════════════════════════════════════════╗
║   AGLOOP v4 — SINGLE LOOP TESTER                     ║
╠══════════════════════════════════════════════════════╣
║   1   {labels[1]:<46}║
║   2   {labels[2]:<46}║
║   3   {labels[3]:<46}║
║   4   {labels[4]:<46}║
║   q   quit                                           ║
╚══════════════════════════════════════════════════════╝
"""
    while True:
        print(menu)
        choice = input("  ▶ which loop? (1-4 or q): ").strip().lower()
        if choice in ("q", "quit", "exit"):
            print("  bye\n")
            return 0
        if choice.isdigit() and 1 <= int(choice) <= 4:
            run_loop(int(choice))
        else:
            print("  use 1-4 or q")


if __name__ == "__main__":
    raise SystemExit(main())
