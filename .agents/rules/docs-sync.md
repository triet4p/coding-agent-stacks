# Documentation and completion

- Include affected README setup/usage and directly related summaries with the change. For user-visible changes update CHANGELOG.md under Unreleased, newest first, in user terms. Follow project formatting. Do not log internal work.
- The implementer checks docs before review or handoff. Missing required docs block PASS. Include approved docs in the same commit or checkpoint scope. Later content changes invalidate PASS; obtain current review when assigned and a separate authorized commit, never amend.
- Main owns plan status and outcome links. Mark complete only after verification, required docs, assigned gates and commits; close a sprint only when every task meets those conditions. Report failed assigned commits as commit_pending.