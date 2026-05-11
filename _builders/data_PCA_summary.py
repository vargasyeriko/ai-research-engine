# ─────────────────────────────────────────────────────────────
# data_PCA_summary.py — PCA Memory Compression
# After each cycle, Claude Haiku reads all 4 loop memories,
# compresses to 7-10 high-signal themes, replaces memory files.
# TRILLION EXPORT STRATEGIST INTELLIGENCE SYSTEM
# ─────────────────────────────────────────────────────────────
from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_builders"))
import data_memory as mem

PCA_PROMPT = """You are a memory compression engine for a multi-loop AI research and strategy system.

Below are the cumulative memory notes from 4 research loops on a specific topic.
Your job: compress them into a clean, high-signal summary.

RULES:
- Keep 7-10 proven strategies total (the best ones across all loops)
- Keep 5-7 dead ends (confirmed dead-ends or blockers to avoid)
- Keep 5-7 open threads (active leads worth pursuing next cycle)
- Keep 1 current_best_angle per loop (the most promising direction right now)
- Drop duplicates and weak/vague items
- Be extremely specific and actionable — no generic advice

INPUT MEMORIES:
{memories}

Output ONLY valid YAML in this exact format:
```yaml
loop_compressed_memories:
  loop_1:
    proven_strategies: []
    dead_ends: []
    open_threads: []
    current_best_angle: ""
  loop_2:
    proven_strategies: []
    dead_ends: []
    open_threads: []
    current_best_angle: ""
  loop_3:
    proven_strategies: []
    dead_ends: []
    open_threads: []
    current_best_angle: ""
  loop_4:
    proven_strategies: []
    dead_ends: []
    open_threads: []
    current_best_angle: ""
```
"""


def _strip_fences(text: str) -> str:
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[-1]
    if t.endswith("```"):
        t = t.rsplit("```", 1)[0]
    return t.strip()


def run(cycle_num: int = 0) -> None:
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    except Exception as e:
        print(f"   ⚠ PCA skipped — anthropic client error: {e}")
        return

    all_memories = mem.read_all()
    memories_str = yaml.dump(all_memories, sort_keys=False, allow_unicode=True)

    print("   ▶ compressing memories with Haiku...")
    try:
        resp = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=2000,
            messages=[{"role": "user", "content": PCA_PROMPT.format(memories=memories_str)}]
        )
        raw      = resp.content[0].text
        cleaned  = _strip_fences(raw)
        parsed   = yaml.safe_load(cleaned)

        if not parsed or "loop_compressed_memories" not in parsed:
            print("   ⚠ PCA output malformed — skipping memory update")
            return

        compressed = parsed["loop_compressed_memories"]
        for loop_n in range(1, 5):
            key = f"loop_{loop_n}"
            if key not in compressed:
                continue
            existing = mem.read(loop_n)
            existing["cumulative_notes"] = compressed[key]
            existing["last_pca"]         = datetime.utcnow().isoformat()
            existing["pca_cycle"]        = cycle_num
            mem.write(loop_n, existing)

        print(f"   ✅ PCA compression complete — all 4 loop memories updated")

    except Exception as e:
        print(f"   ⚠ PCA error: {e}")


if __name__ == "__main__":
    run(cycle_num=0)
