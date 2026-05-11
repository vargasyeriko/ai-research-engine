#!/usr/bin/env python3
# ─────────────────────────────────────────────────────────────
# auto.py — TRILLION EXPORT STRATEGIST — FULL SINGLE CYCLE
#
# Flow: agloop_1 → agloop_2 → agloop_3 → agloop_4
#       → data_collector → data_archiver → data_PCA_summary
#
# Called by autorun.py. Can also be run directly.
# TRILLION EXPORT STRATEGIST INTELLIGENCE SYSTEM
# ─────────────────────────────────────────────────────────────
from __future__ import annotations

import importlib.util
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from tqdm import tqdm

_HERE    = Path(__file__).resolve().parent   # _agloops/
ROOT     = _HERE.parent                       # TES_v2/
BUILDERS = ROOT / "_builders"
DATA     = ROOT / "_data"
LOG      = DATA / "autorun_log.txt"


def _log(msg: str) -> None:
    ts   = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    line = f"[{ts}] {msg}"
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def _run_agloop(path: Path) -> int:
    result = subprocess.run(
        [sys.executable, str(path)],
        cwd=str(_HERE),
    )
    return result.returncode


def _run_builder(name: str, cycle_num: int) -> None:
    path = BUILDERS / name
    if not path.is_file():
        print(f"   ⚠ {name} not found — skipping")
        return
    try:
        spec = importlib.util.spec_from_file_location(name.replace(".py", ""), path)
        mod  = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if name == "data_collector.py":
            mod.run()
        else:
            mod.run(cycle_num=cycle_num)
    except Exception as e:
        print(f"   ⚠ {name} error: {e}")


def _cycle_num() -> int:
    archive = DATA / "_archive"
    archive.mkdir(parents=True, exist_ok=True)
    return len(list(archive.glob("cycle_*"))) + 1


def run(cycle_num: int | None = None) -> int:
    if cycle_num is None:
        cycle_num = _cycle_num()

    agloops  = [_HERE / f"agloop_{n}.py" for n in range(1, 5)
                if (_HERE / f"agloop_{n}.py").is_file()]
    n_steps  = len(agloops) + 3
    start_ts = datetime.utcnow()

    _log(f"═══ CYCLE {cycle_num:03d} START — {start_ts.strftime('%Y-%m-%d %H:%M:%S UTC')} ═══")
    print(f"\n{'═'*60}")
    print(f"  ★ AUTO CYCLE {cycle_num:03d} — {start_ts.strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print(f"  ↳ {len(agloops)} agloops + collector + archiver + PCA")
    print(f"{'═'*60}")

    with tqdm(
        total=n_steps,
        desc=f"  Cycle {cycle_num:03d}",
        bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}]",
        colour="green",
    ) as bar:

        for loop_path in agloops:
            bar.set_postfix_str(loop_path.name)
            rc = _run_agloop(loop_path)
            if rc != 0:
                _log(f"⚠ {loop_path.name} exited {rc} in cycle {cycle_num:03d}")
            bar.update(1)
            _log(f"cycle {cycle_num:03d} → {loop_path.name} ✅")

        bar.set_postfix_str("data_collector.py")
        _run_builder("data_collector.py", cycle_num)
        bar.update(1)
        _log(f"cycle {cycle_num:03d} → data_collector ✅")

        bar.set_postfix_str("data_archiver.py")
        _run_builder("data_archiver.py", cycle_num)
        bar.update(1)
        _log(f"cycle {cycle_num:03d} → data_archiver ✅")

        bar.set_postfix_str("data_PCA_summary.py")
        _run_builder("data_PCA_summary.py", cycle_num)
        bar.update(1)
        _log(f"cycle {cycle_num:03d} → data_PCA_summary ✅")

    duration = int((datetime.utcnow() - start_ts).total_seconds())
    _log(f"═══ CYCLE {cycle_num:03d} COMPLETE — {duration}s ═══")
    print(f"\n  ✅ Cycle {cycle_num:03d} complete in {duration//60}m {duration%60}s")
    print(f"  ↳ archive → _data/_archive/  |  YML outputs cleared  |  memory compressed\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
