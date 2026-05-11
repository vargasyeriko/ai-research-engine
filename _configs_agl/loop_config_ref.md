# loop_config_ref.md — LOOP_CONFIG Sheet Reference

## Column Reference
| Column | Type | Description |
|---|---|---|
| loop | int | Loop number (1-4) |
| model | str | Claude model string |
| max_tokens | int | Max tokens per API call |
| memory_cap | int | Max items per memory category |
| token_budget | int | Total token budget per cycle |
| active | bool | true/false — skip loop if false |

## Model Options
| Short name | Full model string |
|---|---|
| haiku | claude-haiku-4-5-20251001 |
| sonnet | claude-sonnet-4-6 |
| opus | claude-opus-4-6 |

## Default Values
- Loop 1: haiku / 3000 tokens
- Loop 2: sonnet / 4000 tokens
- Loop 3: sonnet / 4000 tokens
- Loop 4: sonnet / 5000 tokens

## How to patch via code
```python
from _builders.config_man_agl import patch_loop_config
patch_loop_config(loop_n=2, field="max_tokens", value=3000)
```
