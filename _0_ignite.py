#!/usr/bin/env python3
# ─────────────────────────────────────────────────────────────
# _0_ignite.py — AGLOOP v4 — PROJECT IGNITE WIZARD
#
# Universal template — works for ANY project or topic.
# Each question is auto-copied to clipboard so you can paste it
# into Claude.ai / ChatGPT to get a great answer, then paste back.
#
# Usage:  python _0_ignite.py
# ─────────────────────────────────────────────────────────────
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import openpyxl
import yaml

ROOT    = Path(__file__).resolve().parent
WB_PATH = ROOT / "_data" / "workbook.xlsx"
YML_DIR = ROOT / "_data" / "_yml_starters"

# ── ANSI color helpers ────────────────────────────────────────
CY  = "\033[96m"   # cyan
YL  = "\033[93m"   # yellow
GR  = "\033[92m"   # green
MG  = "\033[95m"   # magenta
DM  = "\033[2m"    # dim
BD  = "\033[1m"    # bold
RS  = "\033[0m"    # reset

def cyan(t):   return f"{CY}{t}{RS}"
def yellow(t): return f"{YL}{t}{RS}"
def green(t):  return f"{GR}{t}{RS}"
def dim(t):    return f"{DM}{t}{RS}"
def bold(t):   return f"{BD}{t}{RS}"
def magenta(t):return f"{MG}{t}{RS}"


# ── Strip illegal XML/xlsx characters from any string ────────
def sanitize(value: str) -> str:
    """Remove control chars that openpyxl cannot write to Excel cells."""
    if not isinstance(value, str):
        return str(value) if value is not None else ""
    # Keep tab (\x09), newline (\x0a), carriage return (\x0d) — strip the rest
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", value).strip()


# ── Neutral fallback questions (used if Claude API unavailable) ─
FALLBACK_QUESTIONS = [
    {"key": "project_name",    "category": "PROJECT BASICS",
     "label": "What is the name of this project?",
     "hint":  "e.g. Product X launch, Research on Y, Strategy for Z"},

    {"key": "goal",            "category": "PROJECT BASICS",
     "label": "What is the main goal of this project in one sentence?",
     "hint":  "e.g. Build and launch an MVP, Close 10 clients, Publish research findings"},

    {"key": "problem",         "category": "PROJECT BASICS",
     "label": "What specific problem does this project solve?",
     "hint":  "Be concrete — who has this problem, how often, and what it costs them"},

    {"key": "target_audience", "category": "PROJECT BASICS",
     "label": "Who is this project for? Describe the ideal person or organization.",
     "hint":  "e.g. B2B SaaS founders, mid-market CFOs, solo creators with 10k+ followers"},

    {"key": "background",      "category": "YOUR CONTEXT",
     "label": "What is your background and relevant experience for this project?",
     "hint":  "e.g. 5 yrs in X, skills in Y and Z, previously built A"},

    {"key": "current_state",   "category": "YOUR CONTEXT",
     "label": "Where does this project stand right now?",
     "hint":  "What's already done vs. what's still open or unknown"},

    {"key": "resources",       "category": "YOUR CONTEXT",
     "label": "What resources do you have available? (time, budget, team, tools)",
     "hint":  "e.g. 20 hrs/week, $5k budget, team of 2, access to X platform"},

    {"key": "timeline",        "category": "YOUR CONTEXT",
     "label": "What is your target timeline or key deadline?",
     "hint":  "e.g. 3-month sprint, launch by August, no hard deadline"},

    {"key": "success_metric",  "category": "GOALS + OUTCOMES",
     "label": "What does success look like in 90 days? Give a specific measurable outcome.",
     "hint":  "e.g. 100 paying users, $50k ARR, paper submitted, 3 signed contracts"},

    {"key": "biggest_win",     "category": "GOALS + OUTCOMES",
     "label": "If you could only accomplish ONE thing, what would it be?",
     "hint":  "The single outcome that would make this project worthwhile"},

    {"key": "competitors",     "category": "LANDSCAPE",
     "label": "Who are the main competitors or alternatives in this space?",
     "hint":  "Name specific players — companies, people, tools, or approaches"},

    {"key": "unique_edge",     "category": "LANDSCAPE",
     "label": "What is your unique advantage or differentiator?",
     "hint":  "Why you vs. anyone else working on this problem"},

    {"key": "biggest_blocker", "category": "RISKS",
     "label": "What is the single biggest obstacle or risk right now?",
     "hint":  "The thing most likely to slow you down or kill the project"},

    {"key": "unknowns",        "category": "RISKS",
     "label": "What are the top 2-3 unknowns you need to resolve?",
     "hint":  "Things you don't know yet but that matter a lot"},

    {"key": "first_move",      "category": "EXECUTION",
     "label": "What is the first concrete action you would take this week?",
     "hint":  "Something specific and completable in under 5 days"},
]

FALLBACK_LOOP_LABELS = {
    "1": "LANDSCAPE INTEL",
    "2": "TACTICAL MOVES",
    "3": "NETWORK + OUTREACH",
    "4": "DEEP RESEARCH",
}

# 7-field PCA funnel: F1=ID(1-5w) | F2=TYPE(1-6w) | F3=METRIC | F4=FIT/SIGNAL | F5=INSIGHT | F6=ANGLE | F7=STRATEGY(≤200c)
FALLBACK_ANSWER_FORMATS = {
    "1": "ITEM | CATEGORY | KEY METRIC | SIGNAL STRENGTH | NON-OBVIOUS INSIGHT | ENTRY ANGLE | STRATEGY NOTE",
    "2": "OPPORTUNITY | TYPE | ROI ESTIMATE | EFFORT L/M/H | HIDDEN ADVANTAGE | EXECUTION HOOK | STRATEGY NOTE",
    "3": "TARGET | PLATFORM/TYPE | REACH SCORE | RELEVANCE | ANGLE TO STAND OUT | OUTREACH HOOK | STRATEGY NOTE",
    "4": "TARGET | SUB-TYPE | CONFIDENCE % | URGENCY | ASYMMETRIC EDGE | ENTRY STRATEGY | STRATEGY NOTE",
}

FALLBACK_LOOP_QUESTIONS = {
    "1": [
        "What are the top trends, players, and signals in this space right now?",
        "Who are the key decision-makers, influencers, or gatekeepers we must know?",
        "What does the competitive landscape look like — strengths, weaknesses, open gaps?",
        "What are the fastest-growing segments or use cases in this domain?",
        "What market data or signals should we track weekly to stay ahead?",
    ],
    "2": [
        "What are the highest-leverage tactical moves available given our resources and timeline?",
        "Which specific opportunities have the best ROI to pursue right now?",
        "What has worked for similar projects — proven playbooks we can adapt or steal from?",
        "What should we build, buy, or partner on to move the fastest?",
        "What is the most underexplored angle or approach in this space?",
    ],
    "3": [
        "Which communities, forums, and platforms have the highest density of our target audience?",
        "Who are the top 10 people or organizations we should reach out to — and why?",
        "What is the best outreach message or hook for this project right now?",
        "Which events, conferences, or channels should we be present in?",
        "What content or contribution would give us the most credibility in this space?",
    ],
    "4": [
        "Deep-dive the top 3 opportunities — specific details, risks, and entry strategy.",
        "Which single opportunity is the highest confidence, highest reward path forward?",
        "What asymmetric bets exist — low effort, high upside — that we're probably missing?",
        "Build a detailed 30-day action plan for the top opportunity.",
        "What would need to be true for this project to 10x its current trajectory?",
    ],
}

FALLBACK_MANDATE = (
    "Execute a focused research and strategy intelligence loop for this project. "
    "Surface the highest-value insights, opportunities, and action items each cycle. "
    "Be extremely specific and actionable. Build on memory from previous iterations — never repeat."
)

FALLBACK_LOOP_FIELD_MAP = {
    "1": ["project_name", "goal", "problem", "target_audience", "unique_edge", "biggest_win"],
    "2": ["project_name", "goal", "resources", "timeline", "biggest_blocker", "first_move"],
    "3": ["project_name", "goal", "target_audience", "background", "unique_edge", "unknowns"],
    "4": ["project_name", "goal", "problem", "competitors", "unique_edge", "biggest_blocker", "unknowns", "first_move"],
}


# ── Clipboard helper ──────────────────────────────────────────
def clip(text: str) -> bool:
    try:
        import pyperclip
        pyperclip.copy(text)
        return True
    except Exception:
        pass
    try:
        subprocess.run("pbcopy", input=text.encode(), check=True, capture_output=True)
        return True
    except Exception:
        pass
    return False


# ── Format question as a ready-to-paste AI prompt ────────────
def format_question_for_ai(topic: str, q: dict) -> str:
    lines = [
        f"PROJECT: {topic}",
        "",
        f"QUESTION: {q['label']}",
    ]
    if q.get("hint"):
        lines.append(f"CONTEXT: {q['hint']}")
    lines += [
        "",
        "Give me a specific, direct answer I can use immediately. Keep it concise.",
    ]
    return "\n".join(lines)


# ── Try Claude API to generate topic-specific wizard ──────────
def try_generate_config(topic: str, background: str) -> dict:
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()

    if not api_key:
        print(dim("  ℹ  No API key found — using built-in template questions\n"))
        return _build_fallback_config()

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)

        print(dim(f"  ⚙  Generating custom questions for: {topic}...\n"))

        prompt = f"""You are the smartest research pipeline architect alive. Configure a 4-loop AI intelligence engine.

TOPIC: {topic}
BACKGROUND: {background}

LOOPS:
  1 — Discovery / Landscape  (broad scan, signals, players)
  2 — Tactical / Execution   (concrete moves, ROI, opportunities)
  3 — Network / Outreach     (people, communities, channels)
  4 — Deep Targeted Research (specific high-value targets, entry strategies)

═══════════════════════════════════════════════════════
ANSWER FORMAT RULES — THIS IS THE MOST CRITICAL PART
═══════════════════════════════════════════════════════
Every loop MUST have EXACTLY 7 pipe-separated field names.
Follow this PCA funnel structure — fields go from SHORT → DENSE → STRATEGIC:

  F1: PRIMARY ID     — 1-5 words max. Name, address, company, tool, asset. Pure identifier.
  F2: SUB-TYPE       — 1-6 words max. Category, location, sub-class, version.
  F3: CORE METRIC    — The key number, %, score, or signal that qualifies this entry.
  F4: FIT / SIGNAL   — How relevant, urgent, or aligned this is to the project goal.
  F5: NON-OBV INSIGHT— The angle or pattern a smart analyst would catch that others miss.
  F6: ENGAGEMENT HOOK— How to approach, the entry point, or outreach hook for this entry.
  F7: STRATEGY NOTE  — Max 200 chars. Specific, decisive recommendation for THIS entry only.

Topic-specific field name examples:
  Real estate:  PROPERTY | NEIGHBORHOOD | PRICE | ARV RATIO | MARKET SIGNAL | ENTRY ANGLE | STRATEGY NOTE
  Client hunt:  CLIENT | INDUSTRY/LOC | BUDGET EST | FIT SCORE | HIDDEN NEED | OUTREACH HOOK | STRATEGY NOTE
  Tool research:TOOL NAME | TYPE/STACK | KEY METRIC | USE CASE FIT | ADVANTAGE EDGE | INTEGRATION ANGLE | STRATEGY NOTE
  Job search:   ROLE TITLE | COMPANY TYPE | SALARY RANGE | MATCH % | HIDDEN ANGLE | FIRST MOVE | STRATEGY NOTE

CRITICAL: All 4 loops use EXACTLY 7 fields. Vary the NAMES per loop focus, never the count.
CRITICAL: Field names must be specific to: {topic} — NOT generic placeholders.
═══════════════════════════════════════════════════════

Return ONLY valid JSON (no markdown fences, no explanation):
{{
  "mandate": "2-3 sentence aggressive mission statement for: {topic}",
  "loop_labels": {{"1":"LABEL","2":"LABEL","3":"LABEL","4":"LABEL"}},
  "answer_formats": {{
    "1":"F1_NAME | F2_NAME | F3_NAME | F4_NAME | F5_NAME | F6_NAME | STRATEGY NOTE",
    "2":"F1_NAME | F2_NAME | F3_NAME | F4_NAME | F5_NAME | F6_NAME | STRATEGY NOTE",
    "3":"F1_NAME | F2_NAME | F3_NAME | F4_NAME | F5_NAME | F6_NAME | STRATEGY NOTE",
    "4":"F1_NAME | F2_NAME | F3_NAME | F4_NAME | F5_NAME | F6_NAME | STRATEGY NOTE"
  }},
  "profile_questions": [
    {{"key":"snake_key","category":"CATEGORY","label":"Question text","hint":"concrete example"}}
  ],
  "loop_questions": {{
    "1":["q1","q2","q3","q4","q5"],
    "2":["q1","q2","q3","q4","q5"],
    "3":["q1","q2","q3","q4","q5"],
    "4":["q1","q2","q3","q4","q5"]
  }},
  "loop_field_map": {{
    "1":["key1","key2","key3","key4","key5"],
    "2":["key1","key2","key3","key4","key5"],
    "3":["key1","key2","key3","key4","key5"],
    "4":["key1","key2","key3","key4","key5"]
  }}
}}

- profile_questions: exactly 15 questions — identity, background, goals, resources, constraints, targets, edge
- loop_questions: 5 deep, specific questions per loop for: {topic}. Each question must map to the 7-field format output.
- Return ONLY the raw JSON object"""

        resp = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = resp.content[0].text.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[-1]
            if "```" in raw:
                raw = raw.rsplit("```", 1)[0]
        config = json.loads(raw.strip())
        print(green("  ✅ Custom wizard ready\n"))
        return config

    except Exception as e:
        print(dim(f"  ℹ  Claude unavailable — using built-in template ({e})\n"))
        return _build_fallback_config()


# ── acheck — PCA-compress a raw answer before saving ─────────
def run_acheck(raw: str, question_label: str, hint: str, topic: str) -> str:
    """Call Claude Haiku to PCA-compress and clean up a pasted answer."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key or not raw:
        return raw
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        resp = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=600,
            messages=[{"role": "user", "content": f"""PROJECT: {topic}
QUESTION: {question_label}
HINT: {hint}

RAW ANSWER:
{raw}

Apply PCA compression:
- Keep 70-90% of information value, cut to 30-40% length
- Remove: padding, hedging, transitions, repetition, filler
- Keep: hard facts, numbers, specific names, non-obvious insights, action items
- Format: key: value pairs or tight bullets where possible
- Return ONLY the compressed answer — no explanation, no preamble"""}],
        )
        return resp.content[0].text.strip()
    except Exception as e:
        print(dim(f"  ⚠ acheck failed ({e}) — keeping original"))
        return raw


# ── gg agent — generates answer from context, auto-acheck, auto-submit ──
def run_gg(q: dict, topic: str, background: str, answers_so_far: dict) -> str:
    """
    Claude Haiku generates the perfect answer for this question using:
      - Topic + background
      - All answers collected so far (growing profile context)
      - Question label + hint
    Then auto-runs through acheck (PCA-compress) and returns final answer.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        print(dim("  ⚠ No API key — gg unavailable"))
        return ""

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)

        # Build context block from collected answers so far
        context_lines = []
        for k, v in answers_so_far.items():
            if v:
                context_lines.append(f"  {k}: {v}")
        context_block = "\n".join(context_lines) if context_lines else "  (no prior answers yet)"

        prompt = f"""You are filling out a project profile for the AGLOOP AI research engine.

PROJECT: {topic}
BACKGROUND: {background}

PROFILE CONTEXT (answers collected so far):
{context_block}

CURRENT QUESTION:
  Label: {q.get('label', '')}
  Hint:  {q.get('hint', '')}

Generate a sharp, specific, high-signal answer for this question.
Rules:
- Use all profile context to make the answer coherent with what was already said
- Be concrete: use numbers, names, timelines, percentages where appropriate
- No hedging, no padding, no "it depends" — make a decisive, useful answer
- Keep it dense: 3-7 sentences or bullet points max
- Think like a senior strategist who deeply knows this project

Return ONLY the answer — no preamble, no explanation, no label prefix."""

        print(dim(f"  ⚙  gg generating answer..."))
        resp = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}],
        )
        generated = resp.content[0].text.strip()

        # Auto-run through acheck for PCA compression
        print(dim(f"  ⚙  gg → acheck compressing..."))
        compressed = run_acheck(generated, q.get("label", ""), q.get("hint", ""), topic)
        return compressed

    except Exception as e:
        print(dim(f"  ⚠ gg failed ({e}) — skipping"))
        return ""


def _build_fallback_config() -> dict:
    return {
        "mandate"         : FALLBACK_MANDATE,
        "loop_labels"     : FALLBACK_LOOP_LABELS,
        "answer_formats"  : FALLBACK_ANSWER_FORMATS,
        "profile_questions": FALLBACK_QUESTIONS,
        "loop_questions"  : FALLBACK_LOOP_QUESTIONS,
        "loop_field_map"  : FALLBACK_LOOP_FIELD_MAP,
    }


# ── Walk user through questions (copies each Q to clipboard) ──
def collect_answers(questions: list[dict], topic: str, background: str = "") -> dict:
    answers: dict[str, str] = {}
    current_cat = None
    total = len(questions)

    for i, q in enumerate(questions, 1):
        cat = q.get("category", "GENERAL")

        # Print category header when it changes
        if cat != current_cat:
            current_cat = cat
            print(f"\n{DM}{'─' * 60}{RS}")
            print(f"  {CY}{BD}{cat}{RS}")
            print(f"{DM}{'─' * 60}{RS}")

        # Copy question (formatted as AI prompt) to clipboard
        ai_prompt = format_question_for_ai(topic, q)
        copied    = clip(ai_prompt)

        # Show question
        print(f"\n  {DM}[{i} / {total}]{RS}  {YL}{BD}{q['label']}{RS}")
        if q.get("hint"):
            print(f"  {DM}→ e.g. {q['hint']}{RS}")
        if copied:
            print(f"  {GR}{DM}📋 Copied to clipboard — paste into Claude.ai or ChatGPT{RS}")

        # Get answer — kk | acheck | gg
        print(f"\n  {DM}▶ Your answer:{RS}")
        print(f"  {DM}  · type {RS}{BD}kk{RS}{DM}     + Enter → submit as-is{RS}")
        print(f"  {DM}  · type {RS}{BD}acheck{RS}{DM}  + Enter → PCA-compress with Claude then save{RS}")
        print(f"  {DM}  · type {RS}{MG}{BD}gg{RS}{DM}     + Enter → Claude auto-generates + compresses + saves{RS}")
        lines: list[str] = []
        while True:
            line = input("    ")
            cmd = line.strip().lower()
            if cmd == "kk":
                answer = "\n".join(lines).strip()
                break
            elif cmd == "acheck":
                raw = "\n".join(lines).strip()
                if raw:
                    print(f"\n  {DM}⚙  Running acheck...{RS}")
                    answer = run_acheck(raw, q.get("label", ""), q.get("hint", ""), topic)
                    print(f"\n  {CY}acheck result:{RS}")
                    for ln in answer.split("\n"):
                        print(f"  {DM}  {ln}{RS}")
                    print()
                else:
                    answer = raw
                break
            elif cmd == "gg":
                print(f"\n  {MG}{BD}★ gg agent firing...{RS}")
                answer = run_gg(q, topic, background, answers)
                if answer:
                    print(f"\n  {MG}gg result:{RS}")
                    for ln in answer.split("\n"):
                        print(f"  {MG}  {ln}{RS}")
                    print()
                else:
                    print(f"  {DM}(gg returned empty — skipping){RS}")
                break
            else:
                lines.append(line)

        answers[q["key"]] = answer

        if answer:
            print(f"  {GR}✓ saved{RS}")
        else:
            print(f"  {DM}(skipped){RS}")

    return answers


# ── Save to workbook.xlsx ─────────────────────────────────────
def save_to_workbook(answers: dict, config: dict, topic: str) -> None:
    if not WB_PATH.is_file():
        print(f"  ⚠  workbook.xlsx not found at {WB_PATH} — skipping xlsx")
        return

    wb = openpyxl.load_workbook(WB_PATH)

    def reset_sheet(name: str):
        if name not in wb.sheetnames:
            return wb.create_sheet(name)
        ws = wb[name]
        ws.delete_rows(1, ws.max_row)
        return ws

    # MANDATE
    ws = reset_sheet("MANDATE")
    ws.append([sanitize(f"TOPIC: {topic}")])
    for line in config.get("mandate", FALLBACK_MANDATE).split(". "):
        if line.strip():
            ws.append([sanitize(line.strip().rstrip(".") + ".")])

    # CANDIDATE_PROFILE
    ws = reset_sheet("CANDIDATE_PROFILE")
    ws.append(["FIELD", "VALUE"])
    ws.append(["topic", sanitize(topic)])
    for k, v in answers.items():
        ws.append([sanitize(k), sanitize(v)])

    # Q_LOOP_1 to Q_LOOP_4
    for n_str, qs in config.get("loop_questions", FALLBACK_LOOP_QUESTIONS).items():
        ws = reset_sheet(f"Q_LOOP_{n_str}")
        ws.append(["QUESTION"])
        for q_text in qs:
            ws.append([sanitize(q_text)])

    # LOOP_META (labels + answer formats)
    ws = reset_sheet("LOOP_META")
    ws.append(["LOOP", "LABEL", "ANSWER_FORMAT"])
    labels  = config.get("loop_labels",    FALLBACK_LOOP_LABELS)
    formats = config.get("answer_formats", FALLBACK_ANSWER_FORMATS)
    for n_str in ["1", "2", "3", "4"]:
        ws.append([
            int(n_str),
            labels.get(n_str,  f"LOOP {n_str}"),
            formats.get(n_str, "COL1 | COL2 | COL3 | COL4 | COL5"),
        ])

    wb.save(WB_PATH)
    print(green("  ✅ workbook.xlsx saved"))


# ── Wipe all loop memory files (fresh topic = fresh memory) ──
def clear_loop_memories() -> None:
    mem_dir = ROOT / "_data" / "_memory"
    mem_dir.mkdir(parents=True, exist_ok=True)
    wiped = 0
    for n in range(1, 5):
        path = mem_dir / f"loop{n}_memory.yml"
        if path.is_file():
            path.unlink()
            wiped += 1
    # Also clear any stale YML iteration outputs
    yml_dir = ROOT / "_data" / "_yml"
    if yml_dir.is_dir():
        for f in yml_dir.glob("loop*_iter_*.yml"):
            f.unlink()
    print(green(f"  ✅ loop memories wiped ({wiped} files) — starting fresh"))


# ── Save YML starters ─────────────────────────────────────────
def save_yml_starters(answers: dict, config: dict, topic: str) -> None:
    YML_DIR.mkdir(parents=True, exist_ok=True)
    labels    = config.get("loop_labels",   FALLBACK_LOOP_LABELS)
    field_map = config.get("loop_field_map", FALLBACK_LOOP_FIELD_MAP)

    for loop_n in range(1, 5):
        ns     = str(loop_n)
        fields = field_map.get(ns, list(answers.keys())[:8])
        data   = {
            "loop"   : loop_n,
            "topic"  : topic,
            "label"  : labels.get(ns, f"LOOP {loop_n}"),
            "profile": {k: answers.get(k, "") for k in fields if k in answers},
        }
        path = YML_DIR / f"loop{loop_n}_starter.yml"
        path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
        print(green(f"  ✅ loop{loop_n}_starter.yml  →  {path.relative_to(ROOT)}"))


# ── Final validation wizard ──────────────────────────────────
def validate_workbook(config: dict) -> None:
    """
    Post-ignite wizard: verify every sheet is correctly structured.
    Also resets A_LOOP column headers to match the 7-field LOOP_META formats.
    """
    print(f"\n  {CY}{BD}{'═' * 58}{RS}")
    print(f"  {BD}FINAL WIZARD — VALIDATING WORKBOOK STRUCTURE{RS}")
    print(f"  {CY}{BD}{'═' * 58}{RS}\n")

    if not WB_PATH.is_file():
        print(f"  ❌ workbook.xlsx not found")
        return

    wb      = openpyxl.load_workbook(WB_PATH)
    issues  = []
    formats = config.get("answer_formats", FALLBACK_ANSWER_FORMATS)

    # ── MANDATE ───────────────────────────────────────────────
    if "MANDATE" in wb.sheetnames:
        rows = [r for r in wb["MANDATE"].iter_rows(values_only=True) if r[0]]
        print(f"  {GR}✅ MANDATE{RS}            {DM}{len(rows)} lines{RS}")
    else:
        issues.append("MANDATE missing")
        print(f"  ❌ MANDATE missing")

    # ── CANDIDATE_PROFILE ─────────────────────────────────────
    if "CANDIDATE_PROFILE" in wb.sheetnames:
        filled = sum(1 for r in wb["CANDIDATE_PROFILE"].iter_rows(min_row=2, values_only=True) if r[1])
        print(f"  {GR}✅ CANDIDATE_PROFILE{RS}  {DM}{filled} answered fields{RS}")
    else:
        issues.append("CANDIDATE_PROFILE missing")
        print(f"  ❌ CANDIDATE_PROFILE missing")

    # ── LOOP_META — verify 7 fields per loop ──────────────────
    if "LOOP_META" in wb.sheetnames:
        for row in wb["LOOP_META"].iter_rows(min_row=2, values_only=True):
            if not row or row[0] is None:
                continue
            n        = int(row[0])
            fmt      = str(row[2] or "")
            n_fields = len([f for f in fmt.split("|") if f.strip()])
            status   = GR if n_fields == 7 else YL
            mark     = "✅" if n_fields == 7 else "⚠"
            print(f"  {status}{mark} LOOP_META loop {n}{RS}    {DM}{n_fields} fields  {fmt[:50]}...{RS}")
            if n_fields != 7:
                issues.append(f"Loop {n} has {n_fields} fields — expected 7")
    else:
        issues.append("LOOP_META missing")
        print(f"  ❌ LOOP_META missing")

    # ── Q_LOOP sheets ─────────────────────────────────────────
    for n in range(1, 5):
        sheet = f"Q_LOOP_{n}"
        if sheet in wb.sheetnames:
            qs = [r[0] for r in wb[sheet].iter_rows(min_row=2, values_only=True) if r[0]]
            print(f"  {GR}✅ {sheet}{RS}          {DM}{len(qs)} questions{RS}")
        else:
            issues.append(f"{sheet} missing")
            print(f"  ❌ {sheet} missing")

    wb.close()

    # ── A_LOOP sheets — reset headers to match LOOP_META ─────
    print(f"\n  {BD}Setting A_LOOP column headers from LOOP_META...{RS}")
    for n in range(1, 5):
        fmt_str     = formats.get(str(n), "")
        field_names = [f.strip() for f in fmt_str.split("|") if f.strip()]
        if not field_names:
            field_names = [f"F{i}" for i in range(1, 8)]
        headers = ["ITER", "TIMESTAMP", "Q_N", "QUESTION"] + field_names
        sheet   = f"A_LOOP_{n}"

        wb2 = openpyxl.load_workbook(WB_PATH)
        if sheet not in wb2.sheetnames:
            ws2 = wb2.create_sheet(sheet)
            ws2.append(headers)
            print(f"  {GR}✅ {sheet} created{RS}     {DM}{len(field_names)} field columns{RS}")
        else:
            ws2     = wb2[sheet]
            current = [ws2.cell(1, c + 1).value for c in range(len(headers))]
            if current != headers:
                ws2.delete_rows(1)
                ws2.insert_rows(1)
                for c, h in enumerate(headers, 1):
                    ws2.cell(1, c, h)
                print(f"  {GR}✅ {sheet} headers set{RS}  {DM}{' | '.join(field_names)}{RS}")
            else:
                print(f"  {GR}✅ {sheet} OK{RS}          {DM}{' | '.join(field_names)}{RS}")
        wb2.save(WB_PATH)

    # ── Summary ───────────────────────────────────────────────
    if issues:
        print(f"\n  {YL}⚠  {len(issues)} issue(s):{RS}")
        for iss in issues:
            print(f"  {YL}  · {iss}{RS}")
    else:
        print(f"\n  {GR}{BD}  ★ All sheets validated — workbook is clean and ready{RS}")


# ── Banner ────────────────────────────────────────────────────
def show_banner() -> None:
    print(f"""
{CY}{BD}╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   ▲  AGLOOP v4  —  PROJECT IGNITE WIZARD                     ║
║                                                              ║
║   Works for any project, topic, or goal.                     ║
║   Each question is copied to clipboard so you can paste      ║
║   it into Claude.ai / ChatGPT for a great answer.            ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝{RS}
""")


# ── Main ──────────────────────────────────────────────────────
def main() -> int:
    show_banner()

    # ── Step 1: Get topic ─────────────────────────────────────
    print(f"  {BD}What is this project about?{RS}")
    print(dim("  This will customize the questions for your exact topic.\n"))

    print(f"  {YL}▶  Project / Topic{RS}")
    print(dim("     e.g. 'Launch a SaaS for freelancers', 'ML research on NLP', 'Content strategy for YouTube'"))
    print(f"  {DM}  Paste or type — then type {RS}{BD}kk{RS}{DM} + Enter to submit{RS}")
    topic_lines: list[str] = []
    while True:
        line = input("     ")
        if line.strip().lower() == "kk":
            topic = " ".join(topic_lines).strip()
            break
        topic_lines.append(line)
    if not topic:
        print("\n  ❌  Topic is required. Exiting.")
        return 1
    print()

    print(f"  {YL}▶  Brief background  {DM}(paste as much as you want){RS}")
    print(dim("     e.g. 'Indie dev, 3 yrs Python, $5k budget, shipping in 90 days'"))
    print(f"  {DM}  Paste or type — then type {RS}{BD}kk{RS}{DM} + Enter to submit  ·  {RS}{MG}{BD}gg{RS}{DM} + Enter → Claude writes it from topic{RS}")
    bg_lines: list[str] = []
    while True:
        line = input("     ")
        cmd  = line.strip().lower()
        if cmd == "kk":
            background = "\n".join(bg_lines).strip()
            break
        elif cmd == "gg":
            print(f"\n  {MG}{BD}★ gg generating background from topic...{RS}")
            api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
            if api_key:
                try:
                    import anthropic as _ant
                    _c = _ant.Anthropic(api_key=api_key)
                    _r = _c.messages.create(
                        model="claude-haiku-4-5-20251001", max_tokens=300,
                        messages=[{"role": "user", "content":
                            f"Write a 3-5 sentence background profile for someone starting this project: {topic}\n"
                            "Be specific, practical, assume they have relevant experience. No filler."}]
                    )
                    background = _r.content[0].text.strip()
                    print(f"\n  {MG}gg background:{RS}")
                    for ln in background.split("\n"):
                        print(f"  {MG}  {ln}{RS}")
                    print()
                except Exception as e:
                    print(f"  {DM}gg failed ({e}) — using what you typed{RS}")
                    background = "\n".join(bg_lines).strip()
            else:
                print(dim("  No API key — using what you typed"))
                background = "\n".join(bg_lines).strip()
            break
        else:
            bg_lines.append(line)
    print()

    # ── Step 2: Generate wizard (Claude or fallback) ──────────
    config    = try_generate_config(topic, background)
    questions = config.get("profile_questions", FALLBACK_QUESTIONS)
    cats      = len(set(q.get("category", "") for q in questions))

    print(f"""  {CY}{BD}{'═' * 58}{RS}
  {BD}PROJECT :{RS} {topic}
  {BD}WIZARD  :{RS} {len(questions)} questions  ·  {cats} categories
  {BD}TIP     :{RS} {DM}Each question auto-copies to clipboard for you to paste
            into Claude.ai or ChatGPT — then paste the answer back.{RS}
  {CY}{BD}{'═' * 58}{RS}
""")
    input(f"  {DM}Press ENTER to start...{RS}  ")
    print()

    # ── Step 3: Collect answers ───────────────────────────────
    answers = collect_answers(questions, topic, background)

    # ── Step 4: Save ──────────────────────────────────────────
    print(f"\n\n  {CY}{BD}{'═' * 58}{RS}")
    print(f"  {BD}SAVING YOUR PROJECT PROFILE...{RS}")
    print(f"  {CY}{BD}{'═' * 58}{RS}\n")

    clear_loop_memories()
    save_to_workbook(answers, config, topic)
    save_yml_starters(answers, config, topic)

    # ── Step 5: Final validation wizard ──────────────────────
    validate_workbook(config)

    # ── Step 6: Done ──────────────────────────────────────────
    q_answered = sum(1 for v in answers.values() if v)
    print(f"""
  {GR}{BD}╔══════════════════════════════════════════════════════════════╗
  ║   ★  IGNITE COMPLETE                                         ║
  ╚══════════════════════════════════════════════════════════════╝{RS}

  {BD}PROJECT  :{RS} {topic}
  {BD}ANSWERED :{RS} {q_answered} / {len(questions)} questions
  {BD}SAVED TO :{RS} workbook.xlsx  ·  _data/_yml_starters/

  {BD}NEXT STEP:{RS}  {YL}python autorun.py{RS}
""")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
