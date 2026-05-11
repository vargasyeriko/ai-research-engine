# AGLOOP v4 — Universal AI Research Engine

A 4-loop self-improving intelligence engine powered by Claude.
Works with **any topic** — job hunting, product launches, research, investing, content strategy, and more.

---

## Quick Start (3 steps)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set your Anthropic API key
export ANTHROPIC_API_KEY='sk-ant-...'
# Get your key at: https://console.anthropic.com/

# 3. Run the ignite wizard (do this FIRST — sets up your topic)
python _0_ignite.py

# 4. Launch the engine
python autorun.py
```

---

## How It Works

`_0_ignite.py` asks Claude to generate a custom wizard for **your topic**.
It creates your profile, loop questions, and answer formats — all tailored to what you're working on.

Then the 4 loops run in sequence, each cycle building on memory from the last:

| Loop | Focus | Model |
|------|-------|-------|
| **Loop 1** | Discovery / Landscape | Haiku (fast) |
| **Loop 2** | Tactical / Execution | Sonnet |
| **Loop 3** | Network / Outreach | Sonnet |
| **Loop 4** | Deep Targeted Research | Sonnet |

Each loop:
- Reads your profile + mandate
- Pulls memory from past cycles
- Asks Claude 5 questions and saves answers to `workbook.xlsx`
- Updates its memory for the next run

---

## Folder Structure

```
a1_AGLOOP_v4/
├── _0_ignite.py          ← START HERE — topic wizard, run once
├── autorun.py            ← Root orchestrator — runs N cycles
├── requirements.txt
├── .env.example          ← Copy → set ANTHROPIC_API_KEY
│
├── _agloops/
│   ├── agloop_1.py       ← Loop 1 (Haiku)
│   ├── agloop_2.py       ← Loop 2 (Sonnet)
│   ├── agloop_3.py       ← Loop 3 (Sonnet)
│   ├── agloop_4.py       ← Loop 4 (Sonnet)
│   ├── auto.py           ← Single full cycle runner
│   └── run.py            ← Test one loop interactively
│
├── _builders/
│   ├── data_memory.py    ← Memory read/write/update
│   ├── data_collector.py ← YML → xlsx collector
│   ├── data_archiver.py  ← Archive YML after each cycle
│   ├── data_PCA_summary.py ← Haiku memory compression
│   └── config_man_agl.py ← Config + repetition detection
│
├── _configs_agl/         ← Loop config references
│
└── _data/
    ├── workbook.xlsx     ← All data — do NOT move this
    ├── _memory/          ← loop1-4_memory.yml (auto-updated)
    ├── _yml/             ← Live iteration outputs
    ├── _yml_starters/    ← Your profile per loop (from ignite)
    ├── _archive/         ← Completed cycles
    └── _summaries/       ← Summary YMLs
```

---

## Common Issues

**API key not set**
```bash
export ANTHROPIC_API_KEY='sk-ant-...'
```

**Run only one loop for testing**
```bash
cd _agloops
python run.py        # interactive menu
python run.py 2      # run loop 2 directly
```

**Run one full cycle manually**
```bash
cd _agloops
python auto.py
```

**Reset memory and start fresh**
Delete files in `_data/_memory/` — they'll regenerate on the next run.

**Re-ignite with a new topic**
Just run `python _0_ignite.py` again — it overwrites the previous topic setup.

---

## Requirements

- Python 3.10+
- `anthropic>=0.39.0`
- `openpyxl>=3.1.0`
- `pyyaml>=6.0`
- `tqdm>=4.66.0`
- `pyperclip>=1.9.0`
