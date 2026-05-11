#!/usr/bin/env python3
# ─────────────────────────────────────────────────────────────
# autorun.py — TRILLION EXPORT STRATEGIST — ROOT ORCHESTRATOR
#
# ONLY .py file at root level. Asks you how many cycles,
# interval, and optional stop time. Then loops auto.run().
#
# Usage:  python autorun.py
# TRILLION EXPORT STRATEGIST INTELLIGENCE SYSTEM
# ─────────────────────────────────────────────────────────────
from __future__ import annotations

import importlib.util
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

from tqdm import tqdm

ROOT     = Path(__file__).resolve().parent
AUTO_PY  = ROOT / "_agloops" / "auto.py"


def _load_auto():
    spec = importlib.util.spec_from_file_location("auto", AUTO_PY)
    mod  = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


BANNER = """
╔══════════════════════════════════════════════════════════╗
║   TRILLION EXPORT STRATEGIST — AUTORUN                   ║
║   4-Loop Self-Improving Intelligence Engine              ║
╚══════════════════════════════════════════════════════════╝
"""


def _ask_int(prompt: str, default: int) -> int:
    val = input(prompt).strip()
    return int(val) if val.isdigit() else default


def main() -> int:
    print(BANNER)
    cycles   = _ask_int("  How many cycles? [default 3]: ", 3)
    interval = _ask_int("  Minutes between cycles? [default 30]: ", 30)
    stop_hr  = input("  Stop after time? e.g. 23:00  [blank = no limit]: ").strip()

    stop_dt: datetime | None = None
    if stop_hr:
        try:
            h, m   = map(int, stop_hr.split(":"))
            now    = datetime.now()
            stop_dt = now.replace(hour=h, minute=m, second=0, microsecond=0)
            if stop_dt < now:
                stop_dt += timedelta(days=1)
            print(f"  ↳ will stop at {stop_dt.strftime('%H:%M')}")
        except Exception:
            print("  ↳ could not parse stop time — ignoring")

    auto = _load_auto()

    for cycle in range(1, cycles + 1):
        if stop_dt and datetime.now() >= stop_dt:
            print(f"\n  ⏹  stop time reached — exiting after {cycle-1} cycles")
            break

        rc = auto.run(cycle_num=cycle)
        if rc != 0:
            print(f"  ⚠ cycle {cycle} returned error code {rc}")

        if cycle < cycles:
            secs = interval * 60
            print(f"\n  ⏱  next cycle in {interval}m — Ctrl+C to abort\n")
            with tqdm(
                total=secs,
                desc="  waiting",
                bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt}s",
                colour="blue",
            ) as bar:
                for _ in range(secs):
                    time.sleep(1)
                    bar.update(1)

    print("\n  ★ AUTORUN COMPLETE\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
