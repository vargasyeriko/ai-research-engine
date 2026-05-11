# ─────────────────────────────────────────────────────────────
# wb_utils.py — Shared workbook utilities
# Used by all agloops + data_collector + ignite
# ─────────────────────────────────────────────────────────────
from __future__ import annotations

import re
from pathlib import Path

import openpyxl


def sanitize(value) -> str:
    """Strip illegal XML/xlsx control characters from any value."""
    s = str(value) if value is not None else ""
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", s).strip()


def load_field_names(wb_path: Path, loop_n: int) -> list[str]:
    """
    Return ordered list of field names for a loop from LOOP_META sheet.
    Falls back to ['F1'..'F7'] if sheet not found.
    """
    try:
        wb = openpyxl.load_workbook(wb_path, read_only=True)
        if "LOOP_META" in wb.sheetnames:
            ws = wb["LOOP_META"]
            for row in ws.iter_rows(min_row=2, values_only=True):
                if row and row[0] is not None and int(row[0]) == loop_n:
                    fmt = str(row[2] or "")
                    wb.close()
                    fields = [f.strip() for f in fmt.split("|") if f.strip()]
                    return fields if fields else [f"F{i}" for i in range(1, 8)]
        wb.close()
    except Exception:
        pass
    return [f"F{i}" for i in range(1, 8)]


def parse_entries(text: str, n_fields: int) -> list[list[str]]:
    """
    Parse a Claude answer block (multi-line pipe-separated text)
    into a list of rows, each row being exactly n_fields values.

    Rules:
    - Only lines with at least 2 pipe chars are treated as entries
    - Rows are padded with '' or trimmed to exactly n_fields
    - Blank lines and lines without pipes are skipped
    """
    entries = []
    for line in text.strip().split("\n"):
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("```"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 2:          # not a pipe-separated entry
            continue
        # Pad short / trim long to exact field count
        parts = (parts + [""] * n_fields)[:n_fields]
        entries.append([sanitize(p) for p in parts])
    return entries


def ensure_a_loop_headers(wb_path: Path, loop_n: int) -> None:
    """
    Open workbook and ensure A_LOOP_{loop_n} sheet has correct column headers
    matching the LOOP_META field names. Preserves existing data rows.
    """
    field_names = load_field_names(wb_path, loop_n)
    headers     = ["ITER", "TIMESTAMP"] + field_names
    sheet       = f"A_LOOP_{loop_n}"

    wb = openpyxl.load_workbook(wb_path)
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
    wb.save(wb_path)
