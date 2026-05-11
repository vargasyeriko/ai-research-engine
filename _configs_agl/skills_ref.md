# skills_ref.md — Named Skill Configs

## deep_research_mode
```yaml
# deep_research_mode
skill: deep_research_mode
description: Maximize depth on Loop 4, reduce token burn on 1-3
patches:
  - loop: 1
    max_tokens: 2000
  - loop: 2
    max_tokens: 2500
  - loop: 3
    max_tokens: 2500
  - loop: 4
    max_tokens: 6000
```

## reduce_burn_mode
```yaml
# reduce_burn_mode
skill: reduce_burn_mode
description: Cut token usage across all loops to conserve API budget
patches:
  - loop: 1
    max_tokens: 1500
  - loop: 2
    max_tokens: 2000
  - loop: 3
    max_tokens: 2000
  - loop: 4
    max_tokens: 3000
```

## outreach_sprint_mode
```yaml
# outreach_sprint_mode
skill: outreach_sprint_mode
description: Focus fire on Loop 3 outreach, skip Loop 1
patches:
  - loop: 1
    active: false
  - loop: 3
    max_tokens: 5000
```
