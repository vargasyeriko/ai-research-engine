# ─────────────────────────────────────────────────────────────
# data_collector.py — Collects YML outputs → workbook A sheets
# Each pipe-separated entry becomes individual Excel columns.
# Called by auto.py after each cycle.
# ─────────────────────────────────────────────────────────────
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

import openpyxl
import yaml

ROOT    = Path(__file__).resolve().parents[1]
DATA    = ROOT / "_data"
YML_DIR = DATA / "_yml"
WB_PATH = DATA / "workbook.xlsx"
SUM_DIR = DATA / "_summaries"
SUM_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(ROOT / "_builders"))
import wb_utils


def _get_loop_label(wb_path: Path, loop_n: int) -> str:
    try:
        wb = openpyxl.load_workbook(wb_path, read_only=True)
        if "LOOP_META" in wb.sheetnames:
            ws = wb["LOOP_META"]
            for row in ws.iter_rows(min_row=2, values_only=True):
                if row and row[0] is not None and int(row[0]) == loop_n:
                    wb.close()
                    return str(row[1] or f"LOOP {loop_n}")
        wb.close()
    except Exception:
        pass
    return f"LOOP {loop_n}"


def run() -> None:
    if not WB_PATH.is_file():
        print("   ⚠ workbook.xlsx not found — skipping collector")
        return

    wb      = openpyxl.load_workbook(WB_PATH)
    summary = {}

    for loop_n in range(1, 5):
        field_names = wb_utils.load_field_names(WB_PATH, loop_n)
        n_fields    = len(field_names)
        headers     = ["ITER", "TIMESTAMP", "Q_N", "QUESTION"] + field_names
        sheet_name  = f"A_LOOP_{loop_n}"
        ymls        = sorted(YML_DIR.glob(f"loop{loop_n}_iter_*.yml"))

        if not ymls:
            continue

        # Ensure sheet exists with correct headers
        if sheet_name not in wb.sheetnames:
            ws = wb.create_sheet(sheet_name)
            ws.append(headers)
        else:
            ws = wb[sheet_name]
            current = [ws.cell(1, c + 1).value for c in range(len(headers))]
            if current != headers:
                ws.delete_rows(1)
                ws.insert_rows(1)
                for c, h in enumerate(headers, 1):
                    ws.cell(1, c, h)

        count = 0
        for yml_path in ymls:
            try:
                data      = yaml.safe_load(yml_path.read_text()) or {}
                iter_id   = data.get("iter", "?")
                ts        = data.get("timestamp", datetime.utcnow().isoformat())[:19]
                answers   = data.get("answers", [])
                questions = data.get("questions", [])  # paired by index with answers
                for q_n, answer_block in enumerate(answers, 1):
                    q_text = questions[q_n - 1][:120] if q_n - 1 < len(questions) else ""
                    for entry in wb_utils.parse_entries(str(answer_block), n_fields):
                        ws.append([iter_id, ts, q_n, q_text] + entry)
                        count += 1
            except Exception as e:
                print(f"   ⚠ could not parse {yml_path.name}: {e}")

        label = _get_loop_label(WB_PATH, loop_n)
        summary[loop_n] = {"label": label, "rows": count, "fields": n_fields}
        print(f"   ✅ Loop {loop_n} ({label}): {count} rows → {sheet_name}  [{n_fields} cols]")

    wb.save(WB_PATH)
    print("   ✅ workbook saved → workbook.xlsx")

    sum_path = SUM_DIR / f"summary_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.yml"
    sum_path.write_text(yaml.safe_dump(
        {"collected_at": datetime.utcnow().isoformat(), "loops": summary},
        sort_keys=False, allow_unicode=True,
    ))
    print(f"   ✅ summary → _summaries/{sum_path.name}")


if __name__ == "__main__":
    run()
