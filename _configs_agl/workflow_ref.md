# workflow_ref.md — Named Workflow Configs

## repetition_break
```yaml
# repetition_break
workflow: repetition_break
description: When repetition detected — clear YML cache + rotate questions
steps:
  - action: clear_yml_dir
  - action: rotate_questions
    loops: [1, 2, 3, 4]
  - action: log
    message: repetition_break fired
```

## quality_audit
```yaml
# quality_audit
workflow: quality_audit
description: Run Loop 4 only with extra tokens for deeper results
steps:
  - action: skip_loops
    loops: [1, 2, 3]
  - action: patch_config
    loop: 4
    max_tokens: 7000
  - action: log
    message: quality_audit fired
```

## full_reset_memory
```yaml
# full_reset_memory
workflow: full_reset_memory
description: Wipe all loop memories and start fresh
steps:
  - action: delete_memory_files
    loops: [1, 2, 3, 4]
  - action: log
    message: full_reset_memory fired
```
