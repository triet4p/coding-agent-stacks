# coding-agent-stacks

Rules, skills, and subagent definitions for the coding-agent workflow.

## Install

Clone the repository, then run the installer from PowerShell:

```powershell
git clone https://github.com/triet4p/coding-agent-stacks.git
cd coding-agent-stacks
.\install.ps1
```

Requires Windows PowerShell 5.1 or PowerShell 7+. The installer uses its own location to find the payload, so it can also be invoked from another working directory. It does not require Git after cloning or extracting the repository.

If Windows blocks local scripts, invoke this downloaded script with a process-only execution policy override after reviewing it:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install.ps1
```

This does not change the saved execution policy. On systems with PowerShell 7, use `pwsh -NoProfile -File ./install.ps1`.

### Installed paths

| Repository payload | Destination |
| --- | --- |
| `.agents/rules/` | `~/.agents/rules/` |
| `.agents/skills/` (including references, assets, templates, and scripts) | `~/.agents/skills/` |
| `.omp/agent/agents/` | `~/.omp/agent/agents/` |
| `.omp/agent/config.example.yml` (enabled by default) | `~/.omp/agent/config.yml` |

The default destination is PowerShell's `$HOME`. To install into a different home directory:

```powershell
.\install.ps1 -HomePath 'D:\AgentHome'
```

By default, the installer copies `.omp/agent/config.example.yml` from the repository byte-for-byte to `$HomePath/.omp/agent/config.yml` (normally `~/.omp/agent/config.yml`), preserving the relative directory and changing only the filename. This is a complete config-file replacement, not a merge. Identical files are skipped; a differing destination config blocks all installation writes unless `-Force` is used. A forced replacement backs up the old file under `~/.omp/.install-backups/<run-id>/agent/config.yml`.

To disable the preset entirely, including any check or change to an existing config, invoke the script directly from PowerShell:

```powershell
.\install.ps1 -UsePresetConfig:$false
```

Windows PowerShell 5.1's `-File` mode has limitations passing `$false` to switch parameters; use the direct invocation above (or call the script from `-Command`) to reliably opt out.

The sample contains config settings, including model/provider selections, but excludes local setup/onboarding metadata (`setupVersion`), `dev.autoqaConsent` consent, auth tokens/credentials, and private user paths or state. These selections do not authenticate providers; configure provider accounts and access separately. The installer does not install the OMP application or copy other settings, credentials, sessions, databases, private memory, benchmarks, or repository artifacts. Restart OMP after installation to reload the definitions.

### Preview and update

Preview a fresh installation:

```powershell
.\install.ps1 -WhatIf
```

Identical files are skipped. If any destination file has different contents, the installer stops before copying any files and lists the conflicts. To preview or apply replacement:

```powershell
.\install.ps1 -Force -WhatIf
.\install.ps1 -Force
```

Each replaced file is backed up first under the corresponding `~/.agents/.install-backups/<run-id>/` or `~/.omp/.install-backups/<run-id>/`, preserving its path relative to that root. The installer prints each backup path. Restore a backup by copying it back to its original path.

Upgrades retire only the listed superseded role, reference and rule paths in `install.ps1`. Preview with `-Force -WhatIf`; `-Force` moves those files to the backup tree, including local edits. Unrelated files are preserved. Upgrade before syncing back. When keeping local config, migrate any role overrides manually to `worker` and `operator`. Restart OMP after installing. Installation is a file copy, not a symlink. Repeat the installer after obtaining repository updates. Filesystem failures can leave a partially applied installation; resolve the error and rerun, using the printed backups if necessary.

### Sync back from home

If the installed payload under `$HOME` was edited directly, copy it back into this repository with:

```powershell
.\sync-from-home.ps1 -WhatIf
.\sync-from-home.ps1
```

The script reads the same three roots in the opposite direction (home to repository), copies new or changed files, and skips identical ones. The home directory is never written to. Run the installer upgrade first: a stale home can reintroduce retired skill entries (`omp-subagent-flows`, `aw-swe-implement-atomic-task`) when syncing back, or overwrite updated role cards. Repo-only files that no longer exist at home are reported and left alone unless `-Prune` is passed. The local config (`~/.omp/agent/config.yml`) is never synced back; update `.omp/agent/config.example.yml` by hand when the shareable preset itself changes. Review the result with `git status`/`git diff` before committing.

## Palantir AI FDE

The [Palantir pack](palantir/README.md) is opt-in and is not included in normal installation or home sync. It combines atomic FDE delegation and dependency-based planning with Foundry rules and on-demand skills for datasets, Ontology, Workshop, and releases.

## OMP workflow

Main coordinates one implementation at a time, with at most three active subagents including descendants. The [flow](.agents/skills/agent-workflow/SKILL.md) (OMP procedures under its `references/omp/`) defines delegation and gates; [agent cards](.omp/agent/agents/) define responsibilities. Historical workflow changes are archived in [docs/omp-workflow-history.md](docs/omp-workflow-history.md). All subagents read every direct rule file before work and apply only relevant rules.

- **Plan:** the planner owns scope and criteria. A plan-only request ends after document verification, not a build or trial implementation.
- **Worker:** one implementation role for logic, design, diagnosis and integration. **Operator:** one explicit mode per dispatch: read-only facts, a known procedure, authorized Git or a fresh Full checkpoint. Facts never grant write authority.
- **Advisor:** ask for a specific recommendation on direction, planning, tradeoffs or a live blocker. Each consultation needs explicit approval and evidence; decisions need no worker task. Advice is not a gate.
- **Routing:** choose per task or grant scoped auto-routing (e.g. “Main tự chọn agent cho task 3–8, không commit/push”). Main batches separate questions for unassigned tasks. Named roles honor configured overrides. Routing does not grant commit, push or advisory approval.
- **Light:** default for bounded low-risk work. Verify before completion; any assigned review binds. Commit only the verified, authorized scope. Five unsuccessful attempts require an owner decision before another dispatch.
- **Full:** use for material risk or changing contracts/interactions. Independent evidence review per task, then a separate operator checkpoint on the exact approved snapshot at the agreed task or batch boundary. Push always needs separate permission.
- **Reviews:** two assessments by default; Main can grant one more for measured progress and a bounded correction. Replacing an agent never resets counts. Deep review is only for assigned cross-task risk.
- **Records:** keep scope, criteria, status and outcome links in plans. Keep handoffs, evidence digests and supervision under the assigned project's `artifacts/`. A progress message or job ending does not prove acceptance.

These are workflow instructions, not runtime permission or budget settings.
