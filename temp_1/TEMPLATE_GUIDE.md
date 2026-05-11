# TRILLION EXPORT STRATEGIST — SETUP GUIDE

## Quick Start (3 steps)
```bash
cd TES_v2
pip install -r requirements.txt
export ANTHROPIC_API_KEY='sk-ant-...'
python _0_ignite.py     # Step 1: Fill your profile
python autorun.py       # Step 2: Run the engine
```

## Folder Structure
```
TES_v2/
├── autorun.py              ← ROOT orchestrator. Run this.
├── _0_ignite.py            ← Profile wizard. Run first.
├── requirements.txt
├── _agloops/
│   ├── agloop_1.py         ← Loop 1: Market Intel (haiku)
│   ├── agloop_2.py         ← Loop 2: Consulting + Gig (sonnet)
│   ├── agloop_3.py         ← Loop 3: Outreach (sonnet)
│   ├── agloop_4.py         ← Loop 4: Deep Research (sonnet)
│   ├── auto.py             ← Single full cycle runner
│   └── run.py              ← Test one loop manually
├── _builders/
│   ├── data_memory.py      ← Memory read/write/update
│   ├── data_collector.py   ← YML → xlsx collector
│   ├── data_archiver.py    ← Archive YML after each cycle
│   ├── data_PCA_summary.py ← Haiku memory compression
│   └── config_man_agl.py   ← Config + repetition detection
├── _configs_agl/
│   ├── loop_config_ref.md  ← LOOP_CONFIG column reference
│   ├── skills_ref.md       ← Named skill YAML blocks
│   ├── workflow_ref.md     ← Named workflow YAML blocks
│   └── ABOUT_THIS_FOLDER.md
├── _data/
│   ├── workbook.xlsx       ← 12 sheets — all data lives here
│   ├── _memory/            ← loop1-4_memory.yml
│   ├── _yml/               ← Live YML outputs per iteration
│   ├── _yml_starters/      ← loop1-4_starter.yml (from ignite)
│   ├── _archive/           ← cycle_NNN/ folders
│   └── _summaries/         ← summary YMLs
└── temp_1/
    ├── TEMPLATE_GUIDE.md   ← This file
    └── _AI_answers_example.py ← Reference: all AI context strings
```

## Common Issues

**API Key not set**
```bash
export ANTHROPIC_API_KEY='sk-ant-...'
# or add to ~/.zshrc / ~/.bashrc
```

**workbook.xlsx not found**
The file lives at `_data/workbook.xlsx`. Don't move it.

**Loop returning empty answers**
Run `_0_ignite.py` first — the `_yml_starters/` folder must exist.

**YAML parse errors**
Already handled — `strip_fences()` in each agloop strips markdown code fences.

**To test a single loop**
```bash
cd _agloops
python run.py        # interactive menu
python run.py 3      # run loop 3 directly
```

**To run one full cycle manually**
```bash
cd _agloops
python auto.py
```
