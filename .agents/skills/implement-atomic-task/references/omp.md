# OMP adapter — worker runtime envelope

This file is the OMP-specific slice for CAS workers and for an
`operator` in procedure mode. It adds only the runtime envelope
around the portable worker contract in [`../SKILL.md`](../SKILL.md):
identity binding, progress replies, evidence records under the
project `artifacts/` root, the qualified advisor-request path, and
the bounded procedure-mode slice. It never changes the portable
bounds (scope, criteria, route, gates, authority); where the two
disagree, the brief and the portable slice govern and the
disagreement is reported to Main.

> The applicable portable contract and the caller's explicit assignment within it govern; OMP only maps them onto its runtime, may supply an explicitly labeled OMP default where the contract leaves a choice open, and must reject and report any conflicting translation without inferring authority or changing assigned criteria or gates.

## Identity binding under OMP

Main binds the portable `work_id`/`attempt_id` (and `assessment_id`
where assigned) to the active task, the role-specific runtime
attempt, and the runtime agent/job identity. The worker echoes its
portable attempt in records and results, and includes the runtime
IDs Main supplied in progress replies (runtime channel only —
portable records never carry runtime selectors). Main pairs the
reviewer's distinct attempt with this candidate's worker attempt and
the current assessment; the reviewer attempt never substitutes for
the worker attempt, and the same live runtime handles may serve a
successor assessment under a new `assessment_id` without retiring
the job.

## Progress replies

Stay in progress while implementing and correcting; never mark your
own assignment done. On a matching `progress_request`, reply
compactly with the work/attempt identities plus the runtime IDs,
request/timer IDs, `state`, `evidence_digest` (or `none`), `stage`,
`completed_since_last_report`, `new_evidence`, `current_blocker`,
`attempts`, `results`, `next_action`, `tried_hypotheses`,
`help_needed`, and `advisor_needed: false|true`. Report new evidence
and the next safe action, not merely elapsed effort; list tried
hypotheses as ruled-in/ruled-out with the observation that decided
each. Follow the supervision procedure in
`skill://agent-workflow/references/omp/progress-supervision.md`;
Main owns the timer, you only answer while active.

## Verification discipline under OMP

The portable workflow, bounds, and states live in
[`../SKILL.md`](../SKILL.md) (## Workflow, ## Bounds you never cross,
## States you may return); this section keeps only the OMP
enforcement points, and they never widen the brief-named checks.

- Exercise the changed behavior with the most specific runnable
  command or scenario; record what ran and what was observed. Run
  affected existing tests when the changed contract requires it.
- Add or update a **permanent automated test only when it protects
  an observable behavior against a plausible regression**. Do not
  create a test just to satisfy a checklist, assert incidental
  wiring or source text, or substitute a test file for a runtime
  smoke check.
- When the change needs staged test coverage or CI wiring, follow
  `skill://tester` for stage selection and workflow; the test
  discipline itself is in `~/.agents/rules/testing.md`.
- For a documentation or workflow-only task, check the edited
  instructions and their cross-references instead of inventing an
  automated test. Report any verification limitation honestly.
- Read-only baseline inspection only (`git show <base>:<path>`);
  never stash (even path-limited), reset, checkout, or restore in a
  shared worktree. Batch independent reads and cache environment
  discovery once per attempt; wait on process completion instead of
  polling files.

## Records under OMP

- A task summary is optional for ordinary Light work. It is REQUIRED
  when an assigned review/checkpoint gate needs worker evidence,
  Main assigns a summary, or meaningful evidence must be preserved
  for an assigned review or handoff. Write it under the assigned
  project's `artifacts/` directory (or the explicit assigned output
  root for non-project work) using the
  [task-summary template](./_ARTIFACT_SUMMARY_TEMPLATE.md). Resolve
  the path from the assignment; never infer it from cwd, use
  `local://`, another project's artifacts, or a home log.
- Before `ready_for_review` or the final handoff, scan doc impact
  per `~/.agents/rules/docs-sync.md`: update `README.md`, affected
  summaries, and the `CHANGELOG.md` entry inside the assigned scope
  as part of the candidate, and name the doc paths in the handoff.
  Never defer required docs to a follow-up.
- Keep the summary lightweight: observable result, changed files,
  assigned role, route and selection basis, relevant
  dispatch/history refs, scope, actual verification, commit status,
  concrete open findings, and the assigned carrier (receipt or
  manifest) when one was named. Never include model/provider names,
  selectors, or effort values. Omit unassigned review/checkpoint
  sections; add no telemetry or unperformed checks. A summary status
  such as `implementation_complete` is not a portable terminal
  result and never a PASS.
- The final handoff to Main is compact: work/attempt IDs, outcome,
  changed paths, exact verification result, artifact path, and
  unresolved findings or advisor reference. Do not send full
  histories, trajectories, or logs.
- Pause/replacement handoff is a separate attempt-scoped file under
  the same `artifacts/` root (or assigned output root), never a
  section in the task summary or sprint plan; acknowledge its exact
  saved path with matching IDs before ending. As a successor, read
  the supplied prior-attempt handoff and relevant histories directly
  before substantive work; a summary does not replace required
  history access.

## Advisor requests under OMP

If a bounded, evidence-backed unresolved technical question or
material uncertainty could benefit from diagnostic input — even
before repeated failures — send one qualified Main-brokered
`advisor_request`. Competing plausible hypotheses with no safe
discriminating next action are one example; repeated failures, no
new evidence across distinct attempts, and an unchanged blocker are
examples, not prerequisites. Elapsed time, a fixed attempt count
alone, a generic request, or open-ended task delegation does not
qualify. Include matching `work_id`/`attempt_id`, a unique
`consultation_id`, goal/criterion, blocker, bounded relevant
evidence (with `path:line` excerpts when the question is about
current code), tried hypotheses/results (or say none were safely
tested), constraints, and one exact actionable question. Never
spawn an advisor yourself. On every matching progress request,
return `advisor_needed: false|true`; `false` is a cheap decline,
while `true` without a complete request is pending interest only
and never launches help. Advice is not evidence: independently try
relevant advice and record its observed result. Follow
`skill://agent-workflow/references/omp/advisor.md`; Main obtains
approval and fills any evidence gap before dispatch.

## Review, gates, and commits under OMP

- Read `skill://agent-workflow/references/omp/evidence-review-cycle.md`
  only when an evidence gate is assigned or credible measurements
  suggest a quantitative gate needs owner reconsideration. That
  shared reference defines rounds, direct worker/reviewer messages,
  the conditional third round, and safe stop/handoff. For assigned
  review: save evidence, send `ready_for_review`, stay active, and
  freeze source during assessment; communicate directly with the
  assigned reviewer.
- Flag quantitative gate concerns early with target, observed
  result, conditions, evidence, and tradeoffs; do not wait for two
  rounds or claim impossibility without proof. Pause disputed
  gate-specific optimization pending the owner, while continuing
  only independent safe work within existing boundaries.
- For explicitly authorized Light commits, wait for assigned PASS,
  then follow `~/.agents/rules/git.md` and report the verified
  chain and final tip. Full-route workers do not commit; only a
  fresh explicit `operator` in checkpoint mode executes the
  checkpoint (see
  `skill://agent-workflow/references/omp/checkpoint-git-safety.md`).

## Operator procedure mode (bounded slice)

An `operator` in procedure mode executes a known template,
documentation update, or verification contract using only the
implement, run-check, record-evidence, and return steps of the
portable slice plus this adapter's record and progress rules — not
worker routing, route/gate choice, or brief confirmation judgement,
which stay with Main. Procedure mode does not make
the operator a worker for routing purposes, a diagnostician, or an
advisor dispatcher: no route or scope decisions, no diagnosis
beyond the named procedure, and advisor needs are reported to Main
as gaps, never dispatched. Facts, Git, and checkpoint modes do not
load this skill; they follow
`skill://agent-workflow/references/omp/operator.md`.
