# _configs_agl/ — Configuration Reference Folder

This folder contains human-readable configuration files used by `config_man_agl.py`.

## Files
- `loop_config_ref.md` — LOOP_CONFIG sheet column reference + model options
- `skills_ref.md` — Named skill YAML blocks (load into config_man)
- `workflow_ref.md` — Named workflow YAML blocks (repetition_break, quality_audit, etc.)

## Rules
- All config files are Markdown
- YAML blocks must be fenced with triple backticks
- Named blocks must start with: `# block_name` on the first line inside the fence
- config_man_agl.py parses these files by searching for those markers
