# ─────────────────────────────────────────────────────────────
# config_man_agl.py — Loop config manager
# Reads LOOP_CONFIG sheet, detects repetition, patches config.
# TRILLION EXPORT STRATEGIST INTELLIGENCE SYSTEM
# ─────────────────────────────────────────────────────────────
from __future__ import annotations

import hashlib
from pathlib import Path

import openpyxl
import yaml

ROOT    = Path(__file__).resolve().parents[1]
WB_PATH = ROOT / "_data" / "workbook.xlsx"
WREF    = ROOT / "_configs_agl" / "workflow_ref.md"

_hash_cache: dict[int, str] = {}


def _load_loop_configs() -> dict[int, dict]:
    configs = {}
    try:
        wb = openpyxl.load_workbook(WB_PATH, read_only=True)
        ws = wb["LOOP_CONFIG"]
        headers = [str(c.value).strip().lower() if c.value else "" for c in next(ws.iter_rows())]
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not row[0]:
                continue
            cfg = dict(zip(headers, row))
            loop_n = int(cfg.get("loop", 0))
            if loop_n:
                configs[loop_n] = cfg
        wb.close()
    except Exception as e:
        print(f"   ⚠ config_man: could not load LOOP_CONFIG: {e}")
    return configs


def pre_loop(loop_n: int) -> str:
    """Returns 'run', 'skip', or 'break_all'."""
    configs = _load_loop_configs()
    cfg = configs.get(loop_n, {})
    active = str(cfg.get("active", "true")).lower()
    if active in ("false", "0", "no"):
        return "skip"
    return "run"


def post_loop(loop_n: int, answers: list[str], tokens_used: int) -> str:
    """Returns 'ok', 'flag_repetition', or 'reduce_tokens'."""
    configs = _load_loop_configs()
    cfg = configs.get(loop_n, {})

    # Check repetition
    combined = "|".join(answers)
    h = hashlib.md5(combined.encode()).hexdigest()
    if _hash_cache.get(loop_n) == h:
        _hash_cache[loop_n] = h
        return "flag_repetition"
    _hash_cache[loop_n] = h

    # Check token budget
    budget = int(cfg.get("token_budget", 999999) or 999999)
    if tokens_used > budget:
        return "reduce_tokens"

    return "ok"


def patch_loop_config(loop_n: int, field: str, value) -> None:
    """Write a value to LOOP_CONFIG sheet for a given loop."""
    try:
        wb = openpyxl.load_workbook(WB_PATH)
        ws = wb["LOOP_CONFIG"]
        headers = [str(c.value).strip().lower() if c.value else "" for c in ws[1]]
        col_idx = headers.index(field.lower()) + 1
        for row in ws.iter_rows(min_row=2):
            if row[0].value == loop_n:
                row[col_idx - 1].value = value
                break
        wb.save(WB_PATH)
        print(f"   ✅ patched LOOP_CONFIG loop {loop_n} {field}={value}")
    except Exception as e:
        print(f"   ⚠ patch_loop_config error: {e}")


def fire_workflow(name: str) -> dict:
    """Parse a named YAML workflow block from workflow_ref.md."""
    if not WREF.is_file():
        return {}
    content = WREF.read_text()
    marker  = f"```yaml\n# {name}"
    if marker not in content:
        return {}
    block = content.split(marker)[1].split("```")[0]
    try:
        return yaml.safe_load(block) or {}
    except Exception:
        return {}
