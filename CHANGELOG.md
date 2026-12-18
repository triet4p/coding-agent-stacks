# Changelog

## [Unreleased]

### Added

- Added the `drawio` protocol-1 verifier plugin (`plugins/drawio/`, DRAWIO-001 duplicate-cell-id-per-page check), transferred from aw-swe; consumed via `aw-swe plugin test` or copied into a project's `.swe/plugins/drawio/`.
- Added the `agent-workflow` coordination skill and the `implement-atomic-task` worker slice (portable scope/criteria/route/authority contract, Light/Full gates, receipt-carrier evidence, pilot recipe and rollback), transferred from aw-swe; the deterministic `aw-swe` binary surfaces they name remain external.
- Added the `create-project-document` skill for Business / Use and Technical / Build onboarding, with outline and page templates, presentation guidance, and an editable docs shell wireframe.
- Added `install.ps1` to copy repository rules, skills, and subagent definitions into `~/.agents` and `~/.omp`, with preview mode, identical-file skipping, conflict detection, and backups before forced replacement.
- Added `.omp/agent/config.example.yml` as an optional, shareable OMP agent config preset.
- Added `designer` subagent definition (`google-antigravity/gemini-3.8-flash:high`) specialized for UI/UX construction, visual audit, image generation, diagrams, and vision inspection.
- Added `researcher` subagent definition (`google-antigravity/gemini-3.8-flash:high`) specialized for deep technical and web research, documentation verification, API updates, and paper discovery.
- Added `sync-from-home.ps1` to copy new or changed rules, skills, and subagent definitions from the home directory back into the repository, with preview mode and identical-file skipping; the home directory is never written to.
- Added `workspace.md` workspace-boundary rule: file operations stay in the current workspace, outside reads need user approval, outside writes are forbidden, scratch space lives in `<workspace>/.tmp/`.
- Added `docs-sync.md` rule: `README.md`, `CHANGELOG.md`, plan status, and affected summaries move with the change; reviewers reject doc-less candidates and sprints stay open while docs are stale.
- Added `databricks-slides` skill assets, references, and scripts (example gallery, topology catalog, localization, QA gates, deck check/render scripts).
- Added `coding-conventions.md` rule: file budgets with grandfathered god-files frozen, phase-agnostic code, portability, and a mandatory per-project conventions file checked by reviewers.
- Added `plan` subagent definition (`openai-codex/gpt-6.2-sol:medium`) that owns durable planning and writes plan files directly.
- Added an isolated `palantir/` AI FDE pack with atomic Worker handoffs, dependency-based planning, and scoped opt-in parallel execution. The OMP installer and home sync do not load it.
- Added Foundry dataset, metric, and release governance rules plus on-demand skills for dataset design, Ontology design, Workshop verification, and release review. FDE briefs carry the applicable guidance to subagents.
- Added the `codebase-learn-and-docs` skill for re-learning unfamiliar codebases, with staged study notes, interactive UML diagrams, and an optional publishable static docs site.
- Added `testing.md` discipline plus the `tester` skill with a read-only `check_repo.py` helper (meaningful-test heuristics, mirror, portability, phase-ID, file-budget, and CI-gate checks); `implement-atomic-task` points at it for staged coverage work.
- Added the `log-review` skill for recording flow and skill observations as one global `~/.agents/reviews/` file per issue (`<agent>-<project>-YY_MM_DD_HH_MM_SS.md`).

### Changed

- Consolidated the workflow skills: `agent-workflow` is now the sole coordination entry and `implement-atomic-task` the sole worker entry (portable cores transferred from aw-swe); the former `omp-subagent-flows` procedures now live under `agent-workflow/references/omp/` and the former worker's OMP envelope under `implement-atomic-task/references/omp.md`. Upgrading retires the old installed skill files (backup-first); run the installer before any sync-from-home.
- Consolidated OMP delivery into `worker`, `operator` and `advisor` responsibilities. Advice now covers planning and project decisions without a worker task.
- Simplified shared rules and made rule loading consistent across roles. Plan-only requests stop at document handoff.
- Bounded repeated Light attempts, preserved reusable verification evidence and required budget and commit-stack checks.
- Added backup-first retirement of obsolete workflow files during forced upgrades.

- Tightened the `create-project-document` visual baseline: neutral reading surfaces, compact article typography, distinct sidebar levels, and a rendered visual pilot before rollout.
- Added full-project coverage and depth requirements to `create-project-document`, including feature-change guides, reusable patterns and rendered long-article review.
- Clarified the Palantir FDE role contracts: scoped user choice of model slot, direct evidence access for Planner and Advisor, and a complete Worker handoff even on failure.
- The installer now copies the preset to `~/.omp/agent/config.yml` by default, replacing the full file with the existing conflict, backup, and preview protections; `-UsePresetConfig:$false` opts out.
- Preserved Light verification and authorized commits, independent Full reviews and separate operator checkpoints.
- Kept sprint/global plans limited to durable scope, current status, decisions, blockers, and outcome links; saved detailed handoffs and temporary state in separate files under the assigned repository's `artifacts/`.
- Clarified unattended auto-routing grants via user/steer messages or an "Auto cho dãy task này" ask choice with an explicit task range; Main handles in-scope selection/corrections/replacements without redundant asks, while respecting revocation, independent permission boundaries and genuine blockers.
- Added a shared role-only subagent reporting rule: omit model/provider names, selectors and effort values from new chat, routing asks, briefs, logs and durable records; prioritize applicable user routing overrides over agent defaults without masking them or silently falling back.
- Required one task-specific routing question per requested batch task in a single `ask`, with concrete work/outcome and task-bound answers; retained prior auto-routing authority.
- Enforced strict minimal context boundaries and pointer delegation for the Main session, eliminating preflight reads of subagent prompt bodies, worker execution skills, codebase files, and past sprint plans; handoffs between workers and reviewers transfer IDs, paths, and history URIs only.
- Removed cost/quota reporting from routing asks, worker briefs, task summaries, and orchestrator output; routing now decides on task fit alone.
- Reassigned worker/advisor model settings after the Antigravity provider outage.
- Made worker delegation mandatory for Main (it never implements sprint task content itself) and imposed quiet orchestration: no dispatch-status chat turns while agents run, one compact report per event that needs the user.
- Synced `.omp/agent/config.example.yml` with the live agent configuration (model roles, agent overrides, retry/tool/compaction defaults).
- Split over-budget commits into a stack of scoped commits (~800 lines / ~10 files soft cap, ~2000 hard): the same authorization covers the stack, one task may own many commits while acceptance stays per task.
- Hardened the advisor approval ask: Main presents its own hypothesis, tried evidence, and necessity level so refusal is informed, with a stated fallback on denial.
- Shortened the `omp-subagent-flows` entrypoint with mandatory read triggers, moving procedures to focused references.
- Allowed Main to apply owner-directed small plan edits directly (or edits fully predicted in an owner-approved option); the `plan` subagent is only spawned when the rest of the sprint needs real re-reasoning.
- Added an enforced stage-notes pattern to `codebase-learn-and-docs`: business scenario first, code references only as trailing lookup anchors; leading with identifiers is named as the anti-pattern.
- Relaxed `log-review` append-only rule: metadata fields may be corrected with user-supplied values, and existing issues must be checked before writing to avoid duplicates.
- Promoted the planner small-edit exception to a standalone entrypoint rule so Main sees it at the spawn decision instead of inside the planning reference.
- Made progress communication one-way schema yield: protocol signals (`ready_for_review`, advisor requests, state changes) and matching replies all use the reply schema; free-text chatter forbidden, workers never pull Main's state.
