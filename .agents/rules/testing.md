# Testing Discipline

Applies to every test author and maintainer. The testing workflow and language-specific CI scaffolding are in [the tester skill](../skills/tester/SKILL.md).

- A meaningful test proves an observable behavior or contract and would fail for a plausible regression. Ban tests that only assert wiring, implementation/source text, incidental defaults, a function's existence, a non-throw, or that output merely grew; do not add tests to satisfy a checklist.
- Treat existing regression tests as sealed contracts: a failure signals a behavior change and requires a decision with its reason recorded. Never silently edit, weaken, or delete a failing regression test to make a change pass.
- Retire or replace stale tests in the same scope as the behavior change that made them stale; do not leave obsolete tests behind or defer their cleanup.
- Organize tests in stages and mirror the production directory structure under the test directory. Keep fast, isolated tests separate from broader integration and end-to-end coverage.
