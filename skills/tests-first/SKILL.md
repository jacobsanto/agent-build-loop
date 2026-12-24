---
name: "tests-first"
description: "Use before changing code in any project (feature, fix, refactor): write a small set of outside-in tests and snapshot today's behavior first, then stop for review."
---

# Tests first

Write the tests that say when the change is done **before** any code changes. Then stop and let the user review them.

This does not replace the risk rating or the mockup in feature-evals. The tests written here become the finish line for the steps that follow.

## 1. Short interview

Collect what the conversation doesn't already say:
- **The change and why**, in one sentence.
- **What worries the user**: what could look right and be wrong (the right total with the wrong tax, a page that works on desktop and breaks on a phone, right for one customer and not for another).
- **What must stay the same** after the change.

## 2. Learn the project

- Read the structure, README, CLAUDE.md and the existing test setup.
- Use the test runner that is already there. Add a new tool only if there is none, and say so.

## 3. Test from the outside, on real flows

- Check behavior from the side of the user or caller: UI flow (desktop and mobile), HTTP endpoint, CLI or public function.
- Don't mock internal parts and don't check *how* it is built. Every correct solution must pass.
- Start with what worries the user: "looks right but is wrong".

## 4. Snapshot today's behavior where it must not change

- Generate inputs with a fixed seed, so they repeat.
- Run them on **today's** code and save the results as golden files next to the tests.
- Later results are compared with those files.

## 5. Keep the set small

- About 10 tests at most. The user will read every one.
- One comment line per test: what it protects.
- One test per risk, no duplicates.

## 6. Run and report

| Test | What it protects | Today | Why |
|---|---|---|---|

Expected: tests for the new behavior fail, snapshots pass. Point out anything that doesn't fit.

## 7. Stop

- **Stop here.** No app code changes before the user approves.
- After approval, tests don't change to make them pass. Changing a test needs a new approval.
