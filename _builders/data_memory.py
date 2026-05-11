# ─────────────────────────────────────────────────────────────
# data_memory.py — Centralized memory read/write/update
# All agloops import from here.
# Memory files: _data/_memory/loopN_memory.yml
# TRILLION EXPORT STRATEGIST INTELLIGENCE SYSTEM
# ─────────────────────────────────────────────────────────────
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import yaml

ROOT     = Path(__file__).resolve().parents[1]
MEM_DIR  = ROOT / "_data" / "_memory"
YML_DIR  = ROOT / "_data" / "_yml"

MEMORY_CAP = 5


def read(loop_n: int) -> dict:
    MEM_DIR.mkdir(parents=True, exist_ok=True)
    path = MEM_DIR / f"loop{loop_n}_memory.yml"
    if not path.is_file():
        return {
            "loop"            : loop_n,
            "total_iterations": 0,
            "cumulative_notes": {
                "proven_strategies" : [],
                "dead_ends"         : [],
                "open_threads"      : [],
                "current_best_angle": "",
            },
        }
    return yaml.safe_load(path.read_text()) or {}


def write(loop_n: int, memory: dict) -> None:
    MEM_DIR.mkdir(parents=True, exist_ok=True)
    path = MEM_DIR / f"loop{loop_n}_memory.yml"
    path.write_text(yaml.safe_dump(memory, sort_keys=False, allow_unicode=True))


def update(loop_n: int, new_notes: dict, iter_id: int) -> dict:
    memory = read(loop_n)
    cum    = memory.setdefault("cumulative_notes", {
        "proven_strategies" : [],
        "dead_ends"         : [],
        "open_threads"      : [],
        "current_best_angle": "",
    })

    for key in ("proven_strategies", "dead_ends", "open_threads"):
        new_items = new_notes.get(key, []) or []
        existing  = cum.get(key, []) or []
        cum[key]  = (existing + new_items)[-(MEMORY_CAP * 3):]

    angles = new_notes.get("interesting_angles", []) or []
    if angles:
        cum["current_best_angle"] = angles[0]

    memory["total_iterations"] = memory.get("total_iterations", 0) + 1
    memory["last_updated"]     = datetime.utcnow().isoformat()

    write(loop_n, memory)
    return memory


def next_iter_id(loop_n: int) -> int:
    YML_DIR.mkdir(parents=True, exist_ok=True)
    existing = list(YML_DIR.glob(f"loop{loop_n}_iter_*.yml"))
    return len(existing) + 1


def read_all() -> dict[int, dict]:
    return {n: read(n) for n in range(1, 5)}
