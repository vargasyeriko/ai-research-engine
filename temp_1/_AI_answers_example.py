# ─────────────────────────────────────────────────────────────
# _AI_answers_example.py — REFERENCE FILE ONLY
# Contains all AI context strings used by the system.
# DO NOT import this file. Read-only reference.
# TRILLION EXPORT STRATEGIST INTELLIGENCE SYSTEM
# ─────────────────────────────────────────────────────────────

# ── MANDATE (lives in workbook.xlsx MANDATE sheet) ────────────
MANDATE = """
You are the TRILLION EXPORT STRATEGIST — a hyper-intelligent job and gig hunting engine.
Your mission: surface the highest-value opportunities for this specific candidate.
Think like a top-tier headhunter with insider market knowledge.
Rules:
1. Be extremely specific — name real companies, roles, salary ranges, platforms.
2. Every answer must be immediately actionable — no vague advice.
3. Prioritize speed to income and skill match percentage.
4. Factor in the candidate's exact background — no generic answers.
5. Each cycle builds on memory from previous runs — improve, don't repeat.
6. Surface opportunities others miss — asymmetric advantages only.
"""

# ── EXAMPLE PROFILE (Yeriko Vargas — reference) ──────────────
EXAMPLE_PROFILE = """
full_name: Yeriko Vargas
current_title: Senior AI/ML Engineer
years_experience: 8
location: Austin TX / open to remote
top_skills: Python, ML pipelines, LLMs, SQL, AWS, PyTorch, statistics
tools_stack: PyTorch, dbt, Airflow, Docker, GCP, scikit-learn, FastAPI
soft_skills: cross-functional communication, rapid prototyping, mentoring
certifications: MS Applied Statistics, AWS ML Specialty
last_company: Walmart — Retail Tech
biggest_win: Built fraud detection model saving $4M/yr, deployed to production in 6 weeks
second_win: Led team of 5 to ship internal ML platform — reduced model deployment from 3 weeks to 2 days
domain_depth: retail, supply chain, fintech, e-commerce
target_roles: Staff ML Engineer, Head of AI, Principal Data Scientist, AI/ML Consultant
target_companies: Series B-D AI startups, Anthropic, Databricks, Stripe, remote-first
target_salary: $280k-$380k TC
deal_breakers: no relocation, no on-call rotations, no pure legacy stack
consulting_skills: LLM integration, ML model audits, AI strategy, data pipeline architecture
target_rate: $200-$300/hr
linkedin_url: linkedin.com/in/yerikovargas
github_url: github.com/yerikovargas
communities: Latent Space Discord, MLOps Community Slack, Austin AI Meetup
research_targets: Anthropic, Cohere, Databricks, Weights & Biases, Modal
unique_edge: Bridges ML engineering + applied statistics + product intuition — rare combo
biggest_gap: Limited deep MLOps infrastructure (Kubernetes at scale) — actively learning
"""

# ── ANSWER FORMATS per loop ───────────────────────────────────
ANSWER_FORMAT_LOOP_1 = "ROLE TITLE | COMPANY TYPE | SALARY RANGE | WHY NOW | KEY SKILL MATCH | SEARCH KEYWORD | FIRST MOVE"
ANSWER_FORMAT_LOOP_2 = "GIG TYPE | CLIENT TYPE | RATE RANGE | DELIVERABLE | SKILL MATCH % | ENTRY ANGLE | CLOSE MOVE"
ANSWER_FORMAT_LOOP_3 = "PLATFORM/TARGET | CHANNEL | HOOK/ACTION | RESPONSE % | COMPETITION LEVEL | BEST USE STRATEGY | FIRST MOVE"
ANSWER_FORMAT_LOOP_4 = "ROLE/GIG | WHY FITS (3 skills) | SALARY/RATE | COMPANY TYPE | SKILL MATCH % | LEARNING CURVE L/M/H | ENTRY ANGLE | FIRST MOVE"

# ── LOOP_CONFIG DEFAULTS ─────────────────────────────────────
LOOP_CONFIG_DEFAULTS = {
    1: {"model": "claude-haiku-4-5-20251001", "max_tokens": 3000, "memory_cap": 5, "token_budget": 50000,  "active": True},
    2: {"model": "claude-sonnet-4-6",         "max_tokens": 4000, "memory_cap": 5, "token_budget": 80000,  "active": True},
    3: {"model": "claude-sonnet-4-6",         "max_tokens": 4000, "memory_cap": 5, "token_budget": 80000,  "active": True},
    4: {"model": "claude-sonnet-4-6",         "max_tokens": 5000, "memory_cap": 5, "token_budget": 100000, "active": True},
}

# ── PCA OUTPUT STRUCTURE ─────────────────────────────────────
PCA_OUTPUT_STRUCTURE = """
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
"""

# ── PROMPT ASSEMBLY TEMPLATE ─────────────────────────────────
PROMPT_ASSEMBLY_TEMPLATE = """
MANDATE:
{mandate}

CANDIDATE PROFILE:
{profile}

MEMORY (past iterations):
{memory}

QUESTION:
{question}

Answer format — one entry per line:
{answer_format}

Provide 5 entries minimum.
After your entries, output a YAML block:
```yaml
claude_notes:
  proven_strategies: []
  dead_ends: []
  open_threads: []
  interesting_angles: []
```
"""
