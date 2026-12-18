# agent-workflow — portable workflow skills (CAS pack)

This directory carries the portable workflow skills owned by
coding-agent-stacks (CAS): the coordination entry `agent-workflow/`
(this skill, with its `references/`), the worker slice
`implement-atomic-task/`, and this README. Installed through
the CAS installer together with the rest of the tree; there is no
separate bundle manifest.

## Provenance and ownership

Transferred from the aw-swe repository (`plugins/agent-workflow/`)
by PR `feat/agent-workflow-drawio`; the contracts originated in
aw-swe (entry decision record `docs/research/85-agent-workflow-decision.md`
lives in the aw-swe repository and is not copied here — see the
provenance note in [`SKILL.md`](./SKILL.md)). Ownership split:

- **CAS owns** these workflow skills and the drawio verifier plugin.
- **aw-swe owns** the `aw-swe` binary (receipt capture/verify, scope,
  skills, and plugin surfaces) and its connector skills. CAS text
  treats `aw-swe` as an external tool; nothing here vendors its code.

| Repository payload (CAS) | Installed path (`~/.agents/skills/…`) |
|---|---|
| `.agents/skills/agent-workflow/SKILL.md` | `agent-workflow/SKILL.md` |
| `.agents/skills/agent-workflow/references/roles.md` | `agent-workflow/references/roles.md` |
| `.agents/skills/agent-workflow/references/evidence-and-checkpoint.md` | `agent-workflow/references/evidence-and-checkpoint.md` |
| `.agents/skills/agent-workflow/references/omp.md` | `agent-workflow/references/omp.md` |
| `.agents/skills/agent-workflow/references/omp/` (OMP adapter procedures, incl. `reviewed-snapshot-manifest.md`) | `agent-workflow/references/omp/` |
| `.agents/skills/agent-workflow/README.md` | `agent-workflow/README.md` |
| `.agents/skills/implement-atomic-task/SKILL.md` | `implement-atomic-task/SKILL.md` |
| `.agents/skills/implement-atomic-task/references/omp.md` | `implement-atomic-task/references/omp.md` |
| `.agents/skills/implement-atomic-task/references/_ARTIFACT_SUMMARY_TEMPLATE.md` | `implement-atomic-task/references/_ARTIFACT_SUMMARY_TEMPLATE.md` |

No `bundle.json` is carried into CAS: the CAS installer
(`install.ps1`) distributes the whole `.agents/skills/` tree, so a
per-bundle inventory/marker would be a second convention. Edits are
made to the canonical files above and take effect on the next
install. Flow is one way only:

```
CAS checkout → .\install.ps1 → ~/.agents/skills/
```

Nothing installs back into the repository, and no installed copy is
ever synced back as a source of truth (use `sync-from-home.ps1`
deliberately, per the CAS README, only when an installed copy was
intentionally edited).

## Compatibility requirement

These skills name deterministic `aw-swe` surfaces at assigned
boundaries (see "Where deterministic checks plug in" in
[`SKILL.md`](./SKILL.md)). Running them as specified requires:

- an `aw-swe` binary with the **receipt capture/verify**, **scope**,
  and **skills** surfaces (the binary is external to CAS; build or
  obtain it from the aw-swe repository), and
- an OMP runtime in which the **caller** has configured the named
  roles it intends to use (CAS ships role definitions under
  `.omp/agent/agents/`, installed by `install.ps1`; role names are
  the caller's configuration — see
  [`references/omp.md`](./references/omp.md)).

Only surfaces that exist in the binary are listed as runnable in
`SKILL.md`; anything else is a planned interface and must not be
invoked as if it existed. Installation proves only that the
installed bytes match this repository; it does not transfer or
satisfy any receipt-verification gate, and it proves nothing about
role discovery. Receipt phases bind evidence to a frozen candidate
themselves, never by installing this pack.

## Install and status

From a checkout of this repository (CAS):

```powershell
.\install.ps1
```

Preview first with `.\install.ps1 -WhatIf`. Identical files are
skipped; differing destination files block the install unless
`-Force` is used, and forced replacements are backed up under
`~/.agents/.install-backups/<run-id>/`. To install into a trial
home instead of the real one:

```powershell
.\install.ps1 -HomePath <trial-home>
```

There is no `aw-swe skills` marker/status for the CAS tree: verify
an install by listing the installed files under
`<trial-home>/.agents/skills/agent-workflow/` and
`<trial-home>/.agents/skills/implement-atomic-task/` and, if
bytes matter, comparing SHA-256 digests against the repository
files. The deterministic scenario gates (`cargo xtask release-check
workflow` / `workflow-bundle`) live in the aw-swe repository and run
against the external `aw-swe` binary there; they are not shipped in
CAS.

## Two-caller pilot recipe

The same scenario set runs through two callers: a plain non-OMP
consumer driving the built `aw-swe` binary with JSON files, and an
OMP caller using this pack installed in an isolated home. The
scenario ids, expectations, and verdicts are identical for both
callers; only the transport differs (files/CLI versus runtime
dispatch). The `workflow` gate in the aw-swe repository checks that
every id below is listed in its README, so the matrix cannot
silently drift apart there.

### Scenario matrix

| Id | Scenario | Expected outcome (both callers) |
|---|---|---|
| `WF-01` | Light completion recognised with no Git authority | Candidate-phase receipt verify passes on the uncommitted candidate; HEAD stays at the approved scope commit and the index is unchanged. No commit is made or needed. |
| `WF-02` | Full identity mismatch / stale attempt | A context naming another attempt, another reviewer, or another assessment is rejected (`context-mismatch` / review rejection, non-zero exit) — never silently re-bound. |
| `WF-03` | PASS reuse after candidate mutation | The bound evidence + reviewer PASS verifies once; the same records replayed against a mutated candidate fail at the review phase and at the candidate phase. |
| `WF-04` | No default Git rights | Capture and verify (candidate and review phases) leave HEAD, the symbolic ref, the index bytes, and `git status` unchanged: nothing is staged, committed, or moved by the verifier. |
| `WF-05` | Receipt-primary freeze; manifest agreement is rollback-path only | On a valid candidate the receipt is the canonical freeze: the receipt's scope-manifest digest equals the approved manifest bytes at the scope commit, and candidate-phase verify passes on the receipt alone. A context bound to a different scope commit is refused. Receipt inventory equals the frozen candidate-manifest record only as rollback-path coverage (see below), never as a parallel canonical output. |
| `WF-06` | Drift at staging | A correct stage passes the canonical pre-checkpoint receipt phase; restaging different bytes fails pre-checkpoint. As rollback-path coverage only, the manifest record from the index likewise disagrees after the restage. |
| `WF-07` | Drift after review | A post-PASS mutation fails the review replay, fails pre-checkpoint once staged (canonical receipt phases). As rollback-path coverage only, the manifest record likewise disagrees from both the index and the worktree. |
| `WF-08` | Isolated install, no role surface | Installing this pack into a trial home (CAS `install.ps1 -HomePath`) creates the payload files listed above under the trial home's `.agents/skills/`; neighbouring files (including any role-directory sentinel) are byte-identical. Installation proves nothing about role discovery. |

Cutover semantics: for new assignments from this entry point,
`aw-swe receipt` capture/verify is the canonical freeze and
verification carrier (candidate → evidence → review → checkpoint
phases). Reviewer and operator keep their own records and
dispositions; a receipt binds them by digest and manufactures none
of them. Two different manifests must not be conflated: the
**approved scope manifest** read at the scope commit is a canonical
input whose digest the receipt binds, while the **candidate
manifest record** (path → status + SHA-256) is a fallback/rollback
carrier only — invoked when receipt capture/verify is incomplete
or unproven, and then only with a fresh review and snapshot on the
current candidate, never a grandfathered PASS on changed bytes.
The retired term "receipt shadow" named the pre-cutover dual-write
pilot, in which receipt output was compared against a hand-frozen
candidate manifest; that comparison now survives only as explicit
rollback-path coverage in WF-05–WF-07. There is one canonical
output (the receipt) and no parallel hand-entered manifest beside
it. Injected drift is blocked by the canonical receipt phases — in
the non-OMP gate from the index/worktree surfaces, in the OMP
recipe from the same surfaces via the same CLI.

### Non-OMP caller (deterministic gate)

In an aw-swe checkout with the external `aw-swe` binary built:

```
cargo xtask release-check workflow
cargo xtask release-check workflow-bundle
```

The first command is the executable form of this matrix: each case
builds a throwaway repository (base commit + approved scope
commit), freezes a candidate (modify/add/delete inside the approved
scope) from a caller-supplied JSON context kept outside the
worktree, and asserts the outcomes above using only the built
`aw-swe` binary, Git, and JSON files. It uses no runtime roles,
spawns no agents, and needs no home skills beyond the `WF-08`
isolated-install case (which, in CAS, is the `install.ps1 -HomePath`
trial above).

### OMP caller recipe (isolated home)

Prerequisites: a checkout of this CAS repository, the external
built `aw-swe` binary, and an OMP runtime in which the **caller**
has configured the named roles it intends to use. Role names are
the caller's configuration (see
[`references/omp.md`](./references/omp.md)); CAS ships role
definitions under `.omp/agent/agents/`, installed by `install.ps1`.

1. **Isolated install.** Install into a pinned trial home from
   this CAS checkout, and launch the runtime session against that
   same trial home so the runtime process — not only the install
   commands — sees only the trial home:

   ```
   .\install.ps1 -HomePath <trial-home>
   ```

   Then list `<trial-home>/.agents/skills/agent-workflow/` and
   `<trial-home>/.agents/skills/implement-atomic-task/` and
   compare digests against the repository files where bytes matter.
   Presence of the installed files proves the copy, not role
   loading (see step 5). Never run any pilot command against the
   live home during the pilot.

2. **Confirm role discovery from the runtime itself.** Before any
   dispatch, enumerate roles through the runtime's own discovery
   surface and record its verbatim output. In this runtime family
   that surface is the session's agent roster (the `agent://peers`
   listing) together with the role list offered at dispatch time;
   in another runtime use the equivalent dispatch-time enumeration
   and record it verbatim. Confirm each configured role needed
   below (worker, evidence reviewer, operator, by the caller's
   configured names) appears in that output. Expected shape of the
   enumeration output: one entry per configured role carrying its
   role kind/name and spawn state. Never infer discovery from the
   presence of installed skill files. If a needed role is missing,
   stop and report the gap (capability, configured role name, no
   spawn occurred). Do not fall back to another role, and do not
   copy role files from elsewhere: role configuration is the
   caller's, and copying roles without rights is out of scope for
   this pack.

3. **Light brief (WF-01, WF-04).** Hand the worker a Light brief
   with the portable identity (`work_id`, `attempt_id`), scope,
   criteria, and authority explicitly **none** for Git. The Light
   recipe contains no reviewer dispatch and no operator dispatch —
   completion without review or checkpoint is by construction, not
   by omission at runtime. Recognise completion only from a
   `completed` result whose echoed identity matches the brief in
   force. For a new assignment, freeze and verify the candidate
   canonically with `receipt capture` / `receipt verify --phase
   candidate` under the caller-supplied approved context (never
   invented by the worker); HEAD and index must be unchanged
   afterwards (WF-04). The context file is caller-supplied JSON;
   the Light/candidate shape is:

   ```json
   {"version": "aw-swe-receipt-context-v1", "work_id": "work-1",
    "attempt_id": "attempt-1", "repo_id": "repo-test",
    "base_oid": "<base>", "target_ref": "refs/heads/main",
    "expected_head_oid": "<scope-commit>",
    "scope": {"task": "<task>", "oid": "<scope-commit>"},
    "foreign_paths": []}
   ```

4. **Full brief (WF-02, WF-03, WF-05, WF-06, WF-07).** Hand the
   worker a Full brief carrying the caller-trusted `repo_id`,
   `base_oid`, `target_ref`, the approved scope reference, and the
   expected tip. Dispatches, in order: the worker; then, only after
   the worker freezes its candidate and evidence, an
   **independent** evidence reviewer under a fresh assessment
   identity; then, only after a matching PASS, a **fresh** operator
   for the checkpoint. The evaluator of a candidate never executes
   its checkpoint. At each boundary apply the canonical receipt
   phases (`candidate`, `review`, `pre-checkpoint`,
   `post-checkpoint`) with fresh caller-supplied contexts (WF-05):
   on a valid candidate candidate-phase verify passes on the receipt
   alone, and the receipt scope digest equals the approved scope
   manifest bytes. Do not hand-enter a parallel candidate manifest.
   Exercise drift exactly as the matrix states: restage different
   bytes after a correct stage (WF-06) and mutate after the reviewer
   PASS (WF-07); the canonical receipt phases must block. Manifest
   recomputation (from the index surface for staging, from the
   worktree surface post-review) is exercised only as rollback-path
   coverage. Replay the PASS records against a mutated candidate to
   confirm WF-03, and confirm a stale-attempt or wrong-reviewer
   context is refused (WF-02). Example caller-supplied contexts for
   the later phases — the candidate shape above plus, for `review`:

   ```json
   {"version": "aw-swe-receipt-context-v1", "work_id": "work-1",
    "attempt_id": "attempt-1", "repo_id": "repo-test",
    "base_oid": "<base>", "target_ref": "refs/heads/main",
    "expected_head_oid": "<scope-commit>",
    "scope": {"task": "<task>", "oid": "<scope-commit>"},
    "foreign_paths": [],
    "criteria": ["crit-1"],
    "required_evidence": [{"criterion_id": "crit-1", "check": "fixture-check"}],
    "reviewer_id": "<reviewer>", "assessment_id": "<assessment>"}
   ```

   and for `pre-checkpoint` / `post-checkpoint` additionally
   `"operator_id": "<operator>"`,
   `"expected_review_digest": "<review-digest>"`, and
   `"checkpoint_partitions": []` (post-checkpoint also names
   `"expected_tip_oid": "<tip>"` once the tip exists). Evidence and
   review records are caller-assigned JSON files bound by digest
   (see the receipt commands' own usage text); report bytes live
   under the `--artifact-root` the caller names.

5. **Discovery confirmation and missing-role negative (WF-08
   companion).** Re-confirm at dispatch time — not from the step-1
   install — that the runtime discovers the configured reviewer and
   operator roles. Installed files present alongside undiscoverable
   roles is a reported stop, not a pass: installation and discovery
   are separate mechanisms, and only the runtime's own enumeration
   settles the second. Negative procedure, in the trial home only:
   (a) record the step-2 enumeration verbatim; (b) remove or rename
   one configured role in the caller's own trial configuration;
   (c) re-enumerate — the role must be absent; (d) attempt the
   dispatch — the caller must stop and report capability +
   configured role name + "no spawn occurred", with no fallback
   role spawned and no role file copied from anywhere; (e) restore
   the trial configuration and re-enumerate to confirm the role is
   back. Record (a)–(e) outputs as the WF-08 discovery evidence.

### Rollback to the manifest carrier

Use this recipe only when receipt capture/verify is incomplete or
unproven for a candidate (for example a view that cannot be
recaptured safely). It never runs beside the receipt as a parallel
canonical output:

1. **Stop new receipt-carrier assignments.** Do not dispatch,
   freeze, review, or checkpoint any new assignment on the receipt
   carrier until the receipt fault is understood; assignments not
   yet dispatched are held, in-flight ones keep the carrier they
   started under (no migration of an open review or a changed
   expected candidate).
2. **Preserve existing evidence.** Keep every receipt, evidence,
   review, and checkpoint record byte-identical under its artifact
   root; record the receipt failure (phase, exit, reason) as new
   evidence rather than overwriting the failed record.
3. **Return to the manifest carrier on the current bytes.** Freeze
   a fresh candidate manifest (path → status + SHA-256, computed
   from the worktree surface before staging and from the index
   surface at staging) for the candidate exactly as it now stands,
   and obtain a **fresh** independent review bound to that current
   candidate and evidence set. A PASS made under the receipt
   carrier — or under an older manifest — is never reused on
   changed bytes; if the bytes are unchanged, the fresh review
   still re-binds the current snapshot rather than inheriting the
   old PASS silently.
4. **Checkpoint only from that fresh PASS**, by a fresh operator,
   exactly as on the receipt path; a missing or mismatched
   checkpoint after PASS remains `commit_pending`, never a route
   downgrade.
5. **Roll the repo back as a new reviewed change** when the entry
   text itself must revert: edit the canonical tree in a new
   change, review it, and commit it as its own commit. Never rewrite
   history, amend a checkpoint, or reuse a PASS from the reverted
   candidate. Re-running earlier gates still applies, in the aw-swe
   checkout against the external binary: `cargo xtask release-check
   workflow` (receipt-primary cases plus the labelled rollback-path
   manifest coverage), `cargo xtask release-check workflow-bundle`,
   and `cargo xtask release-check protected-inputs`.
6. **Live-home boundary.** Rolling back a live installation is a
   separate owner-permissioned step afterward, outside this recipe:
   this repo cutover does not touch a live home. If an owner later
   authorizes a live rollback, restore only the files inside the
   backed-up inventory for that home (CAS installer backups live
   under `~/.agents/.install-backups/<run-id>/`), then re-verify
   the installed files and role discovery; never overwrite
   unrelated home changes, refs, or staging.

### Metrics recording (observational only)

Record, per pilot run: dispatch count (worker / reviewer / operator
spawns), meaningful supervision exchanges (transitions the caller
actually acted on: readiness accepted, PASS recorded, checkpoint
dispatched, timer invalidations), duplicate-record count
(re-assessments or replays of the same candidate/identity), and
errors caught vs. missed by each carrier (canonical receipt,
rollback manifest where invoked, reviewer). These numbers are
**observational only**: the pilot requires correct behaviour on
every matrix row and sets no savings, speed, or exchange-reduction
threshold. A run that records a missed error on any row has failed
the pilot regardless of counts.
