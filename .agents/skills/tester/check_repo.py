#!/usr/bin/env python3
"""Read-only repo-code checks for the testing discipline and coding conventions.

Usage:
    python check_repo.py <command> [--root <repo>] [options]

Every finding prints one line:
    <file>:<line> -> <what failed>; fix: <what to do>
followed by `[<command>] PASS|FAIL <n> finding(s)`. Exit code is non-zero
when findings exist. Nothing is modified; findings marked heuristic need a
human confirm before acting.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

SOURCE_EXTS = {".py", ".js", ".jsx", ".ts", ".tsx", ".rs", ".go", ".ps1"}
TEST_PATTERNS = (
    re.compile(r"(?i)(^|[/_.])test_.*\.py$"),
    re.compile(r"(?i).*_test\.py$"),
    re.compile(r"(?i).*\.(test|spec)\.(js|jsx|ts|tsx)$"),
    re.compile(r"(?i).*_test\.go$"),
    re.compile(r"(?i).*\.(Tests?)\.ps1$"),
)
SKIP_DIRS = {".git", "node_modules", "target", ".venv", "venv", "__pycache__",
             "dist", "build", ".next", "fixtures", "testdata", ".tmp", "artifacts"}

# (label, applies-to-exts-or-None, regex, fix hint)
MEANINGFUL_RULES = (
    ("tautology assert",
     None,
     re.compile(r"assert\s+(True|False|1\s*==\s*1|1\s*!=\s*2)\b|expect\(\s*true\s*\)|assert!\(\s*true\s*\)"),
     "assert an observable behavior, not a literal; delete the test if it proves nothing"),
    ("empty test body",
     None,
     re.compile(r"^\s*(pass|\.\.\.)\s*(#.*)?$"),
     "fill in a real check or delete the test (flagged only inside test functions)"),
    ("source-text assertion",
     {".py"},
     re.compile(r"inspect\.(getsource|getfile|getsourcelines)|open\(__file__\)"),
     "assert runtime behavior, never the source text of the code under test"),
    ("existence-only assertion",
     {".py", ".js", ".jsx", ".ts", ".tsx"},
     re.compile(r"assert\s+hasattr\(|expect\(.*\)\.toBeDefined\(\)\s*;?\s*$"),
     "assert what the object does, not merely that it exists"),
    ("bare not-None assertion",
     {".py"},
     re.compile(r"assert\s+\S+\s+is\s+not\s+None\s*(#.*)?$"),
     "a bare not-None proves little; assert the value or contract the caller relies on"),
)

PORTABILITY_RES = (
    (re.compile(r"[A-Za-z]:[\\/][^\s\"']*|(?<!\$)/(Users|home)/[^\s\"']*"), "absolute machine path"),
    (re.compile(r"C:\\Users\\|/home/[a-z_][a-z0-9_-]*"), "hardcoded home directory"),
    (re.compile(r"/tmp/|%TEMP%|\$env:TEMP(?![A-Za-z])"), "hardcoded system temp path"),
)

PHASE_ID_RE = re.compile(r"\b(?:P\d{1,3}|S\d+[-_]T\d+|ASE[-_]S\d+|sprint[-_ ]\d+)\b")

BUDGET_SOFT = 800
BUDGET_HARD = 1500


@dataclass
class Finding:
    path: str
    line: int
    message: str
    fix: str

    def render(self) -> str:
        return f"{self.path}:{self.line} -> {self.message}; fix: {self.fix}"


def iter_files(root: Path, exts: set[str] | None = None):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            if exts is None or p.suffix in exts:
                yield p


def is_test(path: Path) -> bool:
    name = path.name
    if any(pat.match(name) for pat in TEST_PATTERNS):
        return True
    parts = set(path.parts)
    return "tests" in parts or "test" in parts or "__tests__" in parts


def rel(root: Path, path: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def in_test_function(lines: list[str], index: int) -> bool:
    """True when line index sits inside a Python `def test_...` block."""
    indent_here = len(lines[index]) - len(lines[index].lstrip())
    for i in range(index - 1, max(-1, index - 60), -1):
        stripped = lines[i].strip()
        if not stripped:
            continue
        indent = len(lines[i]) - len(lines[i].lstrip())
        if indent < indent_here and stripped.startswith("def test_"):
            return True
        if indent <= indent_here and (stripped.startswith("def ") or stripped.startswith("class ")):
            return False
    return False


def check_meaningful(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_files(root, SOURCE_EXTS):
        if not is_test(path):
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for i, line in enumerate(lines, 1):
            for label, exts, regex, fix in MEANINGFUL_RULES:
                if exts is not None and path.suffix not in exts:
                    continue
                if label == "empty test body" and path.suffix == ".py" and not in_test_function(lines, i - 1):
                    continue
                if regex.search(line):
                    findings.append(Finding(rel(root, path), i,
                                            f"heuristic: {label} — confirm manually",
                                            fix))
    return findings


def source_for_test(root: Path, test: Path) -> Path | None:
    name = test.name
    parent = test.parent
    if test.suffix == ".py":
        base = re.sub(r"^(test_|[_-])|(_test)?\.py$", "", name)
        for cand in (parent / f"{base}.py",):
            if cand != test and cand.exists():
                return cand
        # tests/ mirroring src/ or repo root
        stem = re.sub(r"^test_", "", name[:-3])
        for cand in (root / "src" / f"{stem}.py", root / f"{stem}.py"):
            if cand.exists():
                return cand
        return None
    m = re.match(r"(?i)^(.*)\.(test|spec)\.([^.]+)$", name)
    if m:
        cand = parent / f"{m.group(1)}.{m.group(3)}"
        return cand if cand.exists() else None
    if test.suffix == ".go" and name.endswith("_test.go"):
        cand = parent / name[:-len("_test.go")] + ".go"
        return cand if cand.exists() else None
    if test.suffix == ".ps1" and re.search(r"(?i)\.tests?\.ps1$", name):
        cand = parent / re.sub(r"(?i)\.tests?\.ps1$", ".ps1", name)
        return cand if cand.exists() else None
    return None  # same-file tests (Rust) or unknown layout: not an orphan


def check_mirror(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_files(root, SOURCE_EXTS):
        if not is_test(path):
            continue
        if path.suffix == ".rs":
            continue  # #[test] lives in the source file itself
        if source_for_test(root, path) is None:
            findings.append(Finding(rel(root, path), 1,
                                    "orphan test file: no mirrored source found",
                                    "point it at the contract it protects or delete it if stale"))
    return findings


COMMENT_PREFIX = {".py": "#", ".ps1": "#", ".js": "//", ".jsx": "//",
                  ".ts": "//", ".tsx": "//", ".go": "//", ".rs": "//"}
URL_RE = re.compile(r"https?://[^\s\"']*")


def check_portability(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_files(root, SOURCE_EXTS | {".yml", ".yaml", ".json", ".toml", ".ini", ".cfg"}):
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        prefix = COMMENT_PREFIX.get(path.suffix, "#")
        in_block = False  # <# ... #> help blocks (.ps1) are docs, not code paths
        for i, line in enumerate(lines, 1):
            stripped = line.lstrip()
            if path.suffix == ".ps1":
                if "<#" in stripped:
                    in_block = True
                if in_block:
                    if "#>" in stripped:
                        in_block = False
                    continue
            if stripped.startswith(prefix):
                continue  # docs and help examples are not code paths
            if "re.compile" in line:
                continue  # pattern definition, not a path in use
            text = URL_RE.sub("", line)  # web URLs are not machine paths
            for regex, label in PORTABILITY_RES:
                if regex.search(text):
                    findings.append(Finding(rel(root, path), i,
                                            f"machine-specific path ({label})",
                                            "use a repo-relative path, argument, or env/config value"))
                    break
    return findings


def check_phase_ids(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_files(root, SOURCE_EXTS):
        if "CHANGELOG" in path.parts:
            continue
        if PHASE_ID_RE.search(path.name):
            findings.append(Finding(rel(root, path), 1,
                                    f"phase ID in file name {path.name!r}",
                                    "rename to the domain name; phase IDs live in plans/artifacts/commits"))
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for i, line in enumerate(lines, 1):
            if i <= 3 and ("legacy" in line.lower() or "back-compat" in line.lower()):
                continue
            if PHASE_ID_RE.search(line):
                findings.append(Finding(rel(root, path), i,
                                        "phase/task ID in durable code",
                                        "remove it or isolate as a named legacy constant for back-compat only"))
                break
    return findings


def git_lines(root: Path, *args: str) -> str:
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def check_budget(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    if not (root / ".git").exists():
        return [Finding(str(root), 1, "not a Git checkout",
                        "run inside a Git repository so grandfathered files can be told apart")]
    tracked = {l.split("\t")[-1] for l in git_lines(root, "ls-files").splitlines() if l}
    tracked |= {l for l in git_lines(root, "ls-files", "--others", "--exclude-standard").splitlines() if l}
    over_at_head: set[str] = set()
    head = git_lines(root, "rev-parse", "HEAD").strip()
    if head:
        for line in git_lines(root, "ls-tree", "-r", "--name-only", "HEAD").splitlines():
            p = root / line
            if p.suffix in SOURCE_EXTS and p.is_file():
                try:
                    if sum(1 for _ in open(p, encoding="utf-8", errors="replace")) > BUDGET_SOFT:
                        over_at_head.add(line)
                except OSError:
                    pass
    for relpath in sorted(tracked):
        p = root / relpath
        if p.suffix not in SOURCE_EXTS or not p.is_file() or is_test(p):
            continue
        try:
            count = sum(1 for _ in open(p, encoding="utf-8", errors="replace"))
        except OSError:
            continue
        if count > BUDGET_HARD and relpath not in over_at_head:
            findings.append(Finding(relpath, count,
                                    f"{count} lines exceeds hard cap {BUDGET_HARD}",
                                    "split the new concern into new files; new files must land under the soft cap"))
        elif count > BUDGET_SOFT and relpath not in over_at_head:
            findings.append(Finding(relpath, count,
                                    f"{count} lines exceeds soft cap {BUDGET_SOFT}",
                                    "put new concerns in new files; shrink opportunistically while touching it"))
    # grandfathered files must not grow in uncommitted changes
    diff_stat = git_lines(root, "diff", "--numstat")
    for line in diff_stat.splitlines():
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        added, _, fname = parts
        if fname in over_at_head and added != "-" and int(added) > 0:
            findings.append(Finding(fname, 1,
                                    f"grandfathered over-cap file grew by {added} line(s)",
                                    "move the new concern to a new file; never append to a grandfathered file"))
    return findings


CI_FILES = ("Jenkinsfile", ".gitlab-ci.yml", "azure-pipelines.yml", ".travis.yml")
CI_DIRS = (".github/workflows", ".circleci", "bitbucket-pipelines.yml")
LINT_ONLY = ("clippy", "ruff", "eslint", "flake8", "pylint", "golangci",
             "shellcheck", "mypy", "pyright", "tsc", "cargo fmt", "gofmt",
             "prettier", "black")
TEST_RUNNERS = ("pytest", "cargo test", "go test", "npm test", "jest",
                "vitest", "pester")


def check_ci(root: Path) -> list[Finding]:
    workflows: list[Path] = []
    for name in CI_FILES:
        p = root / name
        if p.is_file():
            workflows.append(p)
    for entry in CI_DIRS:
        p = root / entry
        if p.is_dir():
            workflows.extend(sorted(p.glob("*.yml")) + sorted(p.glob("*.yaml")))
        elif p.is_file():
            workflows.append(p)
    if not workflows:
        return [Finding(str(root), 1, "no CI workflow found",
                        "add a change-validation workflow running tests plus language-native lint/format/typecheck")]
    findings: list[Finding] = []
    for wf in workflows:
        try:
            text = wf.read_text(encoding="utf-8", errors="replace").lower()
        except OSError:
            continue
        if not any(h in text for h in TEST_RUNNERS):
            findings.append(Finding(rel(root, wf), 1, "CI workflow runs no test step",
                                    "add the repo's unit stage as a required gate"))
        if not any(h in text for h in LINT_ONLY):
            findings.append(Finding(rel(root, wf), 1, "CI workflow has no lint/format/typecheck gate",
                                    "add the language-native quality check beside the test step"))
    return findings


COMMANDS = ("meaningful", "mirror", "portability", "phase-ids", "budget", "ci", "all")
CHECKS = {
    "meaningful": check_meaningful,
    "mirror": check_mirror,
    "portability": check_portability,
    "phase-ids": check_phase_ids,
    "budget": check_budget,
    "ci": check_ci,
}


def report(command: str, findings: list[Finding]) -> int:
    for f in findings:
        print(f.render())
    status = "FAIL" if findings else "PASS"
    print(f"[{command}] {status} {len(findings)} finding(s)")
    return 1 if findings else 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="check_repo.py", description=__doc__)
    parser.add_argument("command", choices=COMMANDS)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if not root.is_dir():
        print(f"{root}:1 -> root is not a directory; fix: pass --root <repo>")
        return 2
    if args.command == "all":
        code = 0
        for name, fn in CHECKS.items():
            if report(name, fn(root)):
                code = 1
        return code
    return report(args.command, CHECKS[args.command](root))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
