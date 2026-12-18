# Reviewed-snapshot manifest (OMP fallback carrier)

For new assignments, use this carrier only when receipt
capture/verification is incomplete or unproven and Main assigns the
fallback with a fresh snapshot and review; a brief does not make it a
coequal default. The manifest is the reviewer-owned fallback freeze
carrier for OMP Full work on that path. Select **one carrier per
candidate**: a receipt and a manifest are never run as parallel
hand-entered records for the same candidate, and a PASS made under
either carrier is never grandfathered onto changed bytes (see
[`../evidence-and-checkpoint.md`](../evidence-and-checkpoint.md)).

Apply these rules only when the assignment plans a full-route
checkpoint or explicitly requires a frozen-snapshot manifest. A
light-route evidence-only review without a checkpoint creates no
manifest; still perform the same independent review and save the
report under the assigned project's `artifacts/` directory (or the explicit non-project output root). Never claim a current snapshot or
PASS on evidence that was not inspected. Validate the assigned
trusted base, ref, scope and expected tip; do not derive a new
baseline from a moved ref.

- Resolve the evidence root, repository (`git_dir`, worktree, and
  `-C` root), target ref, and authorized source scope from the
  assigned task artifact and plan. Do not infer a repository from
  cwd/home/ancestor or depend on Main-only custom fields. Use
  read-only Git queries to resolve the base SHA from the assigned
  target ref; the ref and worktree `HEAD` MUST agree at review
  start. Request missing existing metadata through the bounded
  collaboration protocol; unresolved or inconsistent authorization
  at finalization is a material gap: FAIL, `advance: false`.
- Before reviewing and again before finalizing, capture the exact
  candidate source snapshot relative to the base, including staged,
  unstaged, untracked additions, and deletions; do not rely on a
  tracked-only diff. It MUST bind the explicit repository, worktree,
  `-C` root, target ref, base commit SHA, and a sorted list of every
  changed source path in scope. Each path entry MUST record
  Git-relative path, status (`added`, `modified`, or `deleted`;
  represent renames as delete plus add), base/worktree Git mode,
  base blob object ID when present, and SHA-256 of the current raw,
  unfiltered file bytes when present. Deletions have no worktree
  hash/mode; additions have no base mode/blob. The changed path set
  MUST be within the assigned authorized scope and unchanged between
  the two captures.
- Write a deterministic UTF-8 JSON manifest directly from the
  captured values at the assigned review path under the repository's
  `artifacts/` directory:
  `artifacts/sprint-<N>/reviews/<task-id>-<attempt-id>.manifest.json`
  for sprint work or
  `artifacts/<task-id>/reviews/<task-id>-<attempt-id>.manifest.json`
  for standalone work. Explicit non-project work uses its assigned
  output root. Its `snapshot` object MUST contain exact keys
  `repository` (Git-directory path), `worktree`, `git_c_root`,
  `target_ref`, `base_commit_sha`, and `scope`. Each `scope` entry
  MUST use `path`, `status`, `base_mode`, `worktree_mode`,
  `base_blob_oid`, and `worktree_raw_sha256`; use null for
  inapplicable base/worktree values and sort paths by ascending
  UTF-8 byte order. Set `snapshot_sha256` to SHA-256 of the RFC 8785
  JSON Canonicalization Scheme serialization of the `snapshot`
  object (UTF-8 without BOM). The manifest envelope MUST contain
  `schema: "omp-reviewed-snapshot/v2"`, exact `work_id`, reviewer
  portable `attempt_id`, `worker_attempt_id`, `assessment_id`,
  `worker_artifact_path`, `report_path`, `manifest_path`,
  `snapshot`, and `snapshot_sha256`. (Records written under v1 keep
  their historical meaning and are never reinterpreted as v2.) Do not hand-reconstruct
  inventories from partial/truncated output or retype unprinted
  hashes.
- Save the report as the sibling `<task-id>-<attempt-id>.md` at that
  assigned review path. The returned `reviewed_snapshot` MUST
  reference the manifest path and its `snapshot_sha256`. A missing,
  unreadable, stale, malformed, scope-mismatched, or internally
  inconsistent carrier — or any source/ref/base drift between
  capture and report — MUST NOT receive PASS or `advance: true`;
  report the gap and leave all checkpoint authorization to Main. The
reviewer report binds the criterion/evidence set and approved
scope; Main authenticates the sender through its binding, never a
self-reported runtime ID.
