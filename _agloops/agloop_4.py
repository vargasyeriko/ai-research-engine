#!/usr/bin/env python3
# ─────────────────────────────────────────────────────────────
# agloop_4.py — LOOP 4: TARGETED DEEP RESEARCH
# Model: sonnet  |  Tokens: 5000  |  Colour: magenta
# Only includes results with SKILL MATCH >= 70% OR salary >= $250k
# TRILLION EXPORT STRATEGIST INTELLIGENCE SYSTEM
# ─────────────────────────────────────────────────────────────
from __future__ import annotations
import os, sys
from datetime import datetime
from pathlib import Path

import anthropic
import openpyxl
import yaml
from tqdm import tqdm

_HERE = Path(__file__).resolve().parent
ROOT  = _HERE.parent
sys.path.insert(0, str(ROOT / "_builders"))
import data_memory as mem
import wb_utils

WB_PATH  = ROOT / "_data" / "workbook.xlsx"
YML_DIR  = ROOT / "_data" / "_yml"
YML_DIR.mkdir(parents=True, exist_ok=True)

LOOP_N   = 4
MODEL    = "claude-sonnet-4-6"
MAX_TOK  = 5000

# Default fallback — overridden at runtime by LOOP_META sheet (set during ignite)
ANSWER_FORMAT = "TARGET | WHY FITS | VALUE | TYPE | MATCH % | DIFFICULTY L/M/H | ENTRY ANGLE | FIRST MOVE"


def load_loop_meta() -> tuple[str, str]:
    """Returns (loop_label, answer_format) from workbook LOOP_META sheet."""
    try:
        wb = openpyxl.load_workbook(WB_PATH, read_only=True)
        if "LOOP_META" in wb.sheetnames:
            ws = wb["LOOP_META"]
            for row in ws.iter_rows(min_row=2, values_only=True):
                if row and int(row[0] or 0) == LOOP_N:
                    wb.close()
                    return str(row[1] or ""), str(row[2] or ANSWER_FORMAT)
        wb.close()
    except Exception:
        pass
    return "DEEP RESEARCH", ANSWER_FORMAT


def strip_fences(text: str) -> str:
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[-1]
    if t.endswith("```"):
        t = t.rsplit("```", 1)[0]
    return t.strip()


def load_mandate() -> str:
    wb = openpyxl.load_workbook(WB_PATH, read_only=True)
    ws = wb["MANDATE"]
    lines = [str(row[0].value or "") for row in ws.iter_rows() if row[0].value]
    wb.close()
    return "\n".join(lines)


def load_profile() -> str:
    path = ROOT / "_data" / "_yml_starters" / f"loop{LOOP_N}_starter.yml"
    if path.is_file():
        return path.read_text()
    return "No profile loaded. Run _0_ignite.py first."


def load_questions() -> list[str]:
    wb = openpyxl.load_workbook(WB_PATH, read_only=True)
    ws = wb[f"Q_LOOP_{LOOP_N}"]
    qs = [str(row[0].value).strip() for row in ws.iter_rows(min_row=2) if row[0].value]
    wb.close()
    return qs


def save_answers(answers: list[tuple], iter_id: int) -> None:
    # answers = list of (q_n, q_text, answer_block)
    field_names = wb_utils.load_field_names(WB_PATH, LOOP_N)
    n_fields    = len(field_names)
    headers     = ["ITER", "TIMESTAMP", "Q_N", "QUESTION"] + field_names
    sheet       = f"A_LOOP_{LOOP_N}"

    wb = openpyxl.load_workbook(WB_PATH)
    if sheet not in wb.sheetnames:
        ws = wb.create_sheet(sheet)
        ws.append(headers)
    else:
        ws = wb[sheet]
        current = [ws.cell(1, c + 1).value for c in range(len(headers))]
        if current != headers:
            ws.delete_rows(1)
            ws.insert_rows(1)
            for c, h in enumerate(headers, 1):
                ws.cell(1, c, h)

    ts         = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    total_rows = 0
    for q_n, q_text, answer_block in answers:
        for entry in wb_utils.parse_entries(answer_block, n_fields):
            ws.append([iter_id, ts, q_n, q_text] + entry)
            total_rows += 1

    wb.save(WB_PATH)
    print(f"   ✅ {total_rows} rows saved → {sheet}  [{' | '.join(field_names)}]")


def run_loop() -> None:
    client    = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    mandate   = load_mandate()
    profile   = load_profile()
    questions = load_questions()
    memory    = mem.read(LOOP_N)
    iter_id   = mem.next_iter_id(LOOP_N)
    meta_label, answer_fmt = load_loop_meta()

    print(f"\n{'─'*55}")
    print(f"  ▶ LOOP {LOOP_N} — ★★ {meta_label} ★★  (iter {iter_id})")
    print(f"{'─'*55}")

    all_answers = []   # list of (q_n, q_text, answer_block)
    seen_entities: list[str] = []   # cross-question dupe guard
    new_notes   = {"proven_strategies": [], "dead_ends": [], "open_threads": [], "interesting_angles": []}
    current_date = datetime.utcnow().strftime("%B %Y")

    with tqdm(questions, desc="  Loop 4", colour="magenta",
              bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt}") as bar:
        for q_n, q in enumerate(bar, 1):
            bar.set_postfix_str(q[:40])
            n_fields   = len(answer_fmt.split("|"))
            seen_block = "\n".join(f"  - {e}" for e in seen_entities) if seen_entities else "  (none yet)"
            prompt = f"""
CURRENT DATE: {current_date} — all data, signals, and recommendations MUST reflect 2026 market reality.

MANDATE:
{mandate}

PROFILE:
{profile}

MEMORY (past iterations):
{yaml.dump(memory.get('cumulative_notes', {}), default_flow_style=False)}

ALREADY SURFACED THIS RUN (do NOT repeat these):
{seen_block}

QUESTION [{q_n}]:
{q}

OUTPUT FORMAT — STRICT RULES:
- Output EXACTLY 5 entries, one per line
- Each entry MUST have EXACTLY {n_fields} pipe-separated fields: {answer_fmt}
- PCA rules: F1-F2 are short identifiers (1-6 words), F3-F6 are dense/analytical, F7 is strategy note ≤200 chars
- FILTER: Only include high-confidence entries (strong fit, specific, actionable) — no maybes
- NO filler, NO padding — every field must be high-signal and name actual targets where possible
- NO entry may have more or fewer than {n_fields} fields — count the pipes before outputting
- Do NOT repeat entries from memory — this is a deep-research loop, go deeper each cycle

After your 5 entries, output a YAML block:
```yaml
claude_notes:
  proven_strategies: []
  dead_ends: []
  open_threads: []
  interesting_angles: []
```
"""
            resp = client.messages.create(
                model=MODEL, max_tokens=MAX_TOK,
                messages=[{"role": "user", "content": prompt}]
            )
            raw   = resp.content[0].text
            parts = raw.split("```yaml")
            answer_block = parts[0].strip()
            all_answers.append((q_n, q[:120], answer_block))

            # Track first field of each entry to prevent cross-question dupes
            for line in answer_block.splitlines():
                if "|" in line:
                    entity = line.split("|")[0].strip()
                    if entity:
                        seen_entities.append(entity)

            if len(parts) > 1:
                try:
                    notes = yaml.safe_load(strip_fences("```yaml" + parts[1]))
                    cn = notes.get("claude_notes", {}) if notes else {}
                    for k in new_notes:
                        new_notes[k] += cn.get(k, []) or []
                except Exception:
                    pass

    yml_path = YML_DIR / f"loop{LOOP_N}_iter_{iter_id:03d}.yml"
    yml_path.write_text(yaml.safe_dump({
        "loop": LOOP_N, "iter": iter_id,
        "timestamp": datetime.utcnow().isoformat(),
        "questions": questions,
        "answers": [a[2] for a in all_answers],
    }, sort_keys=False, allow_unicode=True))
    print(f"   ✅ YML saved → _yml/loop{LOOP_N}_iter_{iter_id:03d}.yml")

    save_answers(all_answers, iter_id)
    mem.update(LOOP_N, new_notes, iter_id)
    print(f"   ✅ memory updated → loop{LOOP_N}_memory.yml")


if __name__ == "__main__":
    run_loop()
