# OMP runtime adapter — mapping only

This file maps the portable contract in [`../SKILL.md`](../SKILL.md)
onto the mechanisms an OMP runtime session actually provides: named
roles, spawned agents, asynchronous messages and final results,
timers, and runtime references to transcripts and job output. It owns
no portable policy. Capability limits stay in
[`roles.md`](./roles.md), evidence binding and gate conditions stay
in [`evidence-and-checkpoint.md`](./evidence-and-checkpoint.md); where
a runtime translation below would contradict those files, the
translation is rejected and the mismatch is reported to the caller.

> The applicable portable contract and the caller's explicit assignment within it govern; OMP only maps them onto its runtime, may supply an explicitly labeled OMP default where the contract leaves a choice open, and must reject and report any conflicting translation without inferring authority or changing assigned criteria or gates.

Explicitly not here: portable review policy, the portable parts of
Git and checkpoint safety rules, receipt schema, and deterministic
check surfaces — those stay in the core references. Concurrency,
retry, timeout, and timer choices are OMP operating choices: this
adapter owns them, and each `omp/` procedure defines its own. This
adapter requires no particular role pack to be installed; whatever
roles the caller has configured in its runtime is the caller's
configuration (see Discovery and override, below).

## CAS OMP loading order — who reads what, and when

In CAS, this adapter is the OMP branch of the portable contract.
Load the slice for the action in hand, before that action:

| Reader | Read before | Slice |
|---|---|---|
| Main | First dispatch of any OMP work | [`omp/orchestration-and-roles.md`](./omp/orchestration-and-roles.md) — plan delegation, role-selection ask, concurrency cap, dispatch envelope, result acceptance |
| Main | Waiting on a progress-capable attempt | [`omp/progress-supervision.md`](./omp/progress-supervision.md) — arm the finite adaptive 10–45-minute timer per active attempt before waiting; rearm on each matching reply; cancel/invalidate at retirement |
| Main, worker, reviewer | An evidence gate is assigned | [`omp/evidence-review-cycle.md`](./omp/evidence-review-cycle.md) — candidate counting, the two-round default allowance, conditional third round, safe stop |
| Worker (OMP) | Starting an assignment | `skill://implement-atomic-task` plus its `references/omp.md` — runtime envelope only; never this coordinator entry |
| Operator (checkpoint) | Executing a Full checkpoint | [`omp/checkpoint-git-safety.md`](./omp/checkpoint-git-safety.md) plus the assigned carrier: the portable receipt path or [`omp/reviewed-snapshot-manifest.md`](./omp/reviewed-snapshot-manifest.md) |
| Operator (facts/procedure/git) | The assigned mode | [`omp/operator.md`](./omp/operator.md) — exactly one mode per assignment |
| Main and the named advisor | Any advisor consultation | [`omp/advisor.md`](./omp/advisor.md) — explicit approval per consultation; decision vs live-diagnostic briefs |
| Main, outgoing agent | Pause or replacement | [`omp/replacement-and-handoff.md`](./omp/replacement-and-handoff.md) — separate attempt-scoped handoff, successor briefing |

Allowance defaults are OMP operating policy, declared where they are
executed: the default assessment allowance and conditional third
round in [`omp/evidence-review-cycle.md`](./omp/evidence-review-cycle.md),
and the five-unsuccessful-Light-attempt stop in
[`omp/replacement-and-handoff.md`](./omp/replacement-and-handoff.md).
The portable core only requires that the caller assign an allowance
and that counts never reset.

## Role and capability mapping

The caller configures one named runtime role per capability. Example
labels seen in runtime role discovery are shown for orientation only;
the binding (Identity, below), not the label, decides what a result may be
translated as.

| Portable capability | OMP side |
|---|---|
| Caller / coordinator | The dispatching agent/session itself. It owns assignment, the binding table (§2), and acceptance; it is not spawned per assignment. |
| Planner | A caller-configured named planning role (example label: `plan`). |
| Worker | A caller-configured named worker role (example label: `worker`). |
| Evidence reviewer | A caller-configured named reviewer role (example label: `evidence-reviewer`). |
| Deep review (separate capability) | A caller-configured named differential-review role (example label: `deep-reviewer`), only when separately assigned for cross-task or systemic risk; never a substitute for the per-candidate evidence review. |
| Operator | A caller-configured named operator role (example label: `operator`), spawned fresh for each mode-bound assignment (see Operator modes at the boundary, below). |
| Advisor | A caller-configured named advisor role (example label: `advisor`), only inside the consent scope the assignment carries. |

Any other runtime role maps to a portable capability only when the
caller explicitly assigns that capability under it. Being routed to a
named role grants nothing by itself (see `roles.md`).

## Identity: dispatch, job/agent, work

1. Before spawning, the caller writes the portable record
   (`work_id`, `attempt_id`, plus `assessment_id` or
   `consultation_id` where assigned) into the brief handed to the
   agent. The agent echoes this identity in every result.
2. Spawning (a task/dispatch call) makes the runtime allocate its own
   job/agent identity for that instance. The adapter records a
   caller-side binding: runtime handle ↔ portable identity,
   capability, and, where relevant, operator mode or assessment
   identity. The binding lives only in the caller's runtime channel.
3. On return, a result carries both its runtime handle and the echoed
   portable identity. Translation proceeds only when the handle is
   bound, the two identities agree, and the attempt is the one in
   force. An unbound handle or a mismatch is flagged to the caller,
   never silently re-bound.
4. Replacement or cancellation invalidates the old binding; a new
   attempt is a new binding under a new portable `attempt_id`.
   Runtime handles never replace `work_id`/`attempt_id` in any
   portable record.

## Async events and de-duplication at the boundary

Runtime delivery is asynchronous and may repeat or arrive late. The
adapter is the single point that turns runtime messages into portable
events, and it advances the caller at most once per binding:

| Runtime signal | Portable translation |
|---|---|
| Intermediate progress, including a reply to a progress prompt | Progress only; no state transition. |
| `ready_for_review` message | The portable readiness event for that binding — not completion, not a PASS. |
| `blocked` message or result | The portable blocked event, carrying the blocker and next action from the record. |
| Final `completed` result | A candidate completion, translated only if the §2 checks pass. |
| Timer or liveness expiry | No transition (§7). |

De-duplication and staleness rules:

- The first accepted terminal translation for a binding wins. A
  repeated delivery of the same completed result under the same
  binding is acknowledged as a duplicate and dropped; it does not
  advance the caller a second time.
- A completed result whose `attempt_id` is no longer in force (the
  attempt was replaced, cancelled, or already completed), or whose
  assessment identity does not match the binding, is stale: flagged
  and ignored for the current assignment.
- Any signal arriving after a terminal translation for its binding
  (late progress, a second readiness, a replayed completion) is
  ignored for state purposes.
- A signal from an unbound runtime handle is not translated at all.

## Artifact and history references

- Portable references are repository-relative paths (with a digest
  where the bytes matter, per the entry skill). Runtime references —
  agent output handles, history/session transcript handles, job or
  spill output files — exist only on the runtime side.
- Translation means materializing the evidence at the path the
  assignment names in its `evidence_refs`, then pointing the portable
  reference there. The runtime handle may be kept in the caller's
  binding/trace for provenance, but no portable consumer ever needs
  it to resolve the evidence.
- A transcript or history handle is an investigation aid for the
  caller, not an evidence reference. A result whose evidence exists
  only behind a runtime handle has no resolving portable reference
  until it is materialized at the named path; the adapter flags that
  gap instead of translating the handle itself.

## Discovery and override (caller-configured)

- Which named role serves each capability, and any override of that
  choice for one dispatch, are caller configuration, recorded in the
  caller's binding. This file prescribes no configuration file.
- Discovery is the runtime's own role enumeration at dispatch time.
  Installed skill files, or a clean skills-status result, do not
  prove a role is discovered or loadable; role discovery is checked
  itself, separately from skills. (In isolated-home trials, role
  discovery held exactly the named role files while skills
  install/status ran as a separate mechanism, and no role was
  executed by that check.)
- If the configured role is not discoverable, the adapter stops at
  the caller and reports the gap explicitly: capability, configured
  role name, and that no spawn occurred. It never falls back to a
  different role — in particular never to a broader-privilege one.
  Reconfiguring the mapping is a new caller decision and a new
  binding, not an adapter substitution.

## Operator modes at the boundary

The mode is part of the assignment and of the binding. A result
translates only when its mode matches both the binding and the gate
the caller is satisfying; a mismatch is rejected at the boundary,
never reinterpreted under another mode.

| Mode | Result may be translated as |
|---|---|
| `facts` | A read-only collection result. A facts result claiming writes or other actions is rejected. |
| `procedure` | The outcome of the named procedure, inside its assigned bounds. |
| `git` | The outcome of the specific named Git action. Its safety conditions live in `roles.md` and `evidence-and-checkpoint.md`, not here. |
| `checkpoint` | A checkpoint outcome bound to its matching PASS and candidate. Its conditions likewise live in those references, not here. |

Each mode-bound assignment is a fresh operator spawn, so a result
from one mode's binding can never satisfy another mode's gate.

## Timer (OMP lifecycle requirement)

Before waiting on each active progress-capable attempt, Main arms
one finite adaptive 10–45-minute observation timer per
[`omp/progress-supervision.md`](./omp/progress-supervision.md);
one-shot facts and advice use completion events only. A timer never
establishes a workflow state, blocked, completion, or a PASS, and is
never a deadline. When a terminal translation is accepted, Main
cancels or invalidates any outstanding timer for that binding so a
late expiry cannot revive a finished attempt.
