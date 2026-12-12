# Workspace boundary

- Main and all agents stay inside the current workspace and explicitly assigned repositories, worktrees or output roots. Never infer a Git target or artifact root from cwd, home or ancestors.
- Mandatory rules, harness role definitions and skill reads are allowed. Other outside access needs explicit user permission for the exact path and operation; read permission never grants writes. Report boundary conflicts before proceeding.
- Keep scratch files in ignored workspace .tmp/ only. Prefer native file tools, use commands supported by the actual shell and never assume escalation privileges.
