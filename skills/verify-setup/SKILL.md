---
name: "verify-setup"
description: "Use to create or repair a project's own verify skill (.claude/skills/verify/SKILL.md) that checks a change by really running the app from a fresh clone, headless, with test data only."
---

# Verify setup

Creates a `verify` skill inside a repo: how to check a change by really running the app, the way a person would use it.

`verify` runs before every PR, from a clean clone with test data. `app-qa` runs after release, on the live app. `tests-first` writes tests before the build. They don't overlap.

## 1. Learn the project

- Read README, CLAUDE.md, package.json / pyproject / Makefile, `.env.example`, existing tests and CI.
- If `.claude/skills/verify/SKILL.md` exists, improve it instead of rewriting it.
- Ask the user only what the repo doesn't show, such as which environment is the test one.

## 2. Write the project's `.claude/skills/verify/SKILL.md`

Every section has **exact commands**, not general advice:

1. **Prerequisites**: runtime versions, tools.
2. **Install from a clean clone**: clone, install, env from `.env.example` with test values only.
3. **Start**: command, port, and how you know it is up (health check or URL).
4. **Test data**: seed script or fixtures, and how to reset.
5. **Headless**: how to check the UI (desktop and mobile viewport), the API and the CLI without a screen.
6. **For every change**: (a) exercise the part that changed, (b) try something that **must fail** and see it fail properly, (c) show output or screenshots as evidence.
7. **Known slow or flaky spots**, and how to handle them.

## 3. Rules that don't bend

- **Test data and test accounts only.** Never production, never real customers.
- No dependence on one person's computer: it must work in a cloud session.
- Never put keys or secrets in SKILL.md, only variable names.

## 4. Follow it yourself, then fix it

- Clone into a clean temporary folder and run every step **exactly as written**.
- Fix any step that doesn't work and start again from a clean clone until all of it passes. Three rounds at most, then stop and report.
- If the project's code needs a change (a missing seed script, for example), propose it. Don't do it on your own.

## 5. Report

- What passed from a clean clone, with evidence.
- What you fixed in the steps.
- Slow or flaky spots, with times and how often a step failed.
- The new file goes in through a branch and a PR, with the user's approval.
