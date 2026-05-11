# ─────────────────────────────────────────────────────────────
# data_archiver.py — Archives YML outputs after each cycle
# Moves _yml/*.yml → _archive/cycle_NNN/
# Called by auto.py after data_collector.
# TRILLION EXPORT STRATEGIST INTELLIGENCE SYSTEM
# ─────────────────────────────────────────────────────────────
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

ROOT    = Path(__file__).resolve().parents[1]
DATA    = ROOT / "_data"
YML_DIR = DATA / "_yml"
ARCHIVE = DATA / "_archive"


def run(cycle_num: int = 0) -> None:
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    ymls = list(YML_DIR.glob("loop*_iter_*.yml"))

    if not ymls:
        print("   ⚠ no YML files to archive")
        return

    cycle_dir = ARCHIVE / f"cycle_{cycle_num:03d}"
    cycle_dir.mkdir(exist_ok=True)

    moved = 0
    for yml in ymls:
        shutil.move(str(yml), str(cycle_dir / yml.name))
        moved += 1

    # Write cycle manifest
    manifest = cycle_dir / "manifest.txt"
    manifest.write_text(
        f"cycle: {cycle_num}\n"
        f"archived_at: {datetime.utcnow().isoformat()}\n"
        f"files: {moved}\n"
    )

    print(f"   ✅ archived {moved} YML files → _archive/cycle_{cycle_num:03d}/")


if __name__ == "__main__":
    run(cycle_num=0)
