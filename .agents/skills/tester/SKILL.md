---
name: tester
description: Plan test coverage by stage, run the appropriate checks, and wire language-native test and lint gates into CI.
---

# Tester

Use this skill when adding or changing behavior, diagnosing a test failure, selecting which checks to run, or setting up test CI. Follow the repository's conventions and [testing discipline](../../rules/testing.md); this skill covers workflow, not the discipline itself.

## Choose coverage by stage

Add coverage at the narrowest stage that exercises the behavior's real boundary; add broader stages only when they protect a distinct consumer-visible path.

| Stage | Write when | Run when |
|---|---|---|
| Unit | A function, module, or isolated domain rule has behavior that can be checked without external services. | On each local change and every CI change-validation run. Keep this stage fast and deterministic. |
| Integration | Correctness depends on interaction across modules, persistence, a protocol, or a service boundary. | Locally when touching that boundary; in CI for changes that can affect it. Use controlled dependencies or the repository's established test environment. |
| End-to-end | A critical user journey or deployed interface needs a check that narrower tests cannot establish. | Locally for the affected journey when practical; run in CI on relevant changes or a dedicated pre-release gate. Keep the set focused. |

Keep tests in the project's established test root.

## Run checks

1. Inspect the changed production paths and relevant tests; identify the narrowest affected stage.
2. Run the focused test or test module first, then the complete unit stage. Run affected integration or end-to-end checks when their boundary or journey is touched.

**Mechanical pre-check:** `check_repo.py` (Python standard library, read-only) mechanizes the checkable part of this skill and `testing.md`. It exits non-zero and prints one `file:line -> failure; fix:` line per finding. Run it from the repository being checked:

```bash
python <skill-dir>/check_repo.py <meaningful|mirror|portability|phase-ids|budget|ci|all> --root <repo>
```

Heuristic findings (test meaningfulness, possible staleness) need a human confirm; budget, portability, phase-ID, mirror-orphan, and CI-gate findings are deterministic. No hook or CI step runs it: invoke it explicitly and treat a pass as evidence from that run, never as enforcement.
3. Before proposing a change, run the repository's required test stages and language-native lint, format-check, and type-check commands. Do not replace a failing required check with a broader or unrelated check.
4. If a regression test fails, consult `testing.md` before changing the test.

## CI workflow scaffolding

Run change-validation workflows on pull requests and pushes to the protected branch. Make fast tests and language-native quality checks required gates; add integration and end-to-end jobs for the changes or release boundaries they cover. Pin the runtime/toolchain to the repository's supported version, install from its lockfile, and use the repository's actual commands. The examples below are job-step scaffolds, not assumed project commands; retain only the applicable language and replace placeholders with configured scripts.

### Python

```yaml
- uses: actions/setup-python@v5
  with:
    python-version: "<supported-version>"
- run: <locked dependency install command>
- run: <pytest unit command>
- run: <ruff check command>
- run: <ruff format --check command>
- run: <type checker command, when configured>
```

### JavaScript or TypeScript

```yaml
- uses: actions/setup-node@v4
  with:
    node-version: "<supported-version>"
    cache: npm
- run: npm ci
- run: npm test -- --run
- run: npm run lint --if-present
- run: npm run format:check --if-present
- run: npm run typecheck --if-present
```

### Rust

```yaml
- uses: dtolnay/rust-toolchain@stable
  with:
    components: clippy, rustfmt
- run: cargo test --workspace
- run: cargo clippy --workspace --all-targets --all-features -- -D warnings
- run: cargo fmt --all -- --check
```

### Go

```yaml
- uses: actions/setup-go@v5
  with:
    go-version: "<supported-version>"
- run: go test ./...
- run: go vet ./...
- run: <configured Go linter command>
```

Language-native linters and format checks belong as executable CI gates beside the test steps, not as prose-only reminders. Keep test-stage jobs independently selectable where practical, and make the checks appropriate to the change required for merge.
