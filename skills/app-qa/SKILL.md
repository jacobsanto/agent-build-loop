---
name: "app-qa"
description: "Use to catch what passed the evals: a first-time-user test on the live app by an agent blocked from the code, and a fix-a-bug flow that reproduces, finds the root cause and rolls back via git."
---

# App QA

Step 3 of the pipeline: feature-evals → review-loop → **app-qa**.
Even with all evals green, some mistakes get through. Two tools: find them (first-time user) and undo/fix them fast (fix-a-bug). Pick the mode from the user's request; if unclear, ask which.

Requires the kit from eval-kit (hooks, REVIEW.md, git rules). If missing, run eval-kit first.

---

## Mode A — First-time user

The builder and the user both know how the feature works, so they miss things. Send an agent that never saw the code.

1. **Test environment.** Start the app against a throwaway/test database (seed copy, local DB, Supabase branch, sandbox keys). Never production, never real sends. Confirm the URL loads. Create test login(s) from seed data if the app needs them.
2. **Lock the code.** Create `.claude/fresh-user/` and write `.claude/fresh-user.lock`. One allowed Bash prefix per line (only what the test needs, e.g. `npx playwright`, `curl -s http://localhost`). While the lock exists the hook blocks reading/grepping the repo and any other shell command, including for you, so start servers before locking.
3. **Spawn the fresh agent** (Agent tool, new context). Give it ONLY: the app URL, test login, and the feature name in plain words ("try sending a newsletter"). No code, no specs, no explanation of how it works.
   > You are a first-time customer of this app. You have never seen it before. Use only the browser. Try to accomplish: <goal>. Then explore around it as a curious new user would, on desktop and on a 390px mobile viewport. Log every place you hesitated, got confused, hit a dead end, saw an error, waited too long, or couldn't tell if something worked. Try natural mistakes: wrong input, back button, refresh, double click, leaving fields empty. For each issue: what you tried, what you expected, what happened, screenshot. Write your report to .claude/fresh-user/report.md.
4. **Unlock**: `rm -f .claude/fresh-user.lock` as soon as the agent finishes (also if it fails).
5. **Report** to the user: issues grouped by severity (REVIEW.md scale), each with a suggested fix. Offer to turn blockers/majors into fix-a-bug runs or new feature-evals items. Delete the test database/branch if it was created only for this.

---

## Mode B — Fix a bug

Input from the user: what's wrong, what they expected, how to trigger it (any detail they have).

1. **Branch**: `fix/<slug>` from main.
2. **Reproduce first, touch nothing.** Turn the steps into a repeatable check: a failing test, or scripted browser steps against test data. Run it and confirm it fails the way the user described. If you can't reproduce, stop and ask for more detail — don't fix by guessing.
3. **Find the root cause, with evidence.**
   - Form a hypothesis; confirm it with logs, a targeted assertion, or a query — not by reading code alone.
   - If it used to work: walk back through the saved working commits (`git log`, `git bisect run <repro>`) to find the exact change that broke it.
4. **Choose the fix.** If one commit caused it and nothing later depends on it, offer revert vs forward-fix. For high-risk areas (money, auth, data, sends) ask the user before applying either.
5. **Fix** the cause, not the symptom. Check for the same kind of bug elsewhere in the code and fix those too.
6. **Prove it.** Repro now passes. Re-run the evals of any feature in `specs/` that this code touches; all must still pass. Commit: `fix(<slug>): <root cause in a few words>`.
7. **Report** in a few lines: root cause, the commit that introduced it (if found), the fix, evidence.
8. **Learned rule.** If the review loop should have caught this, propose a one-line rule for the "Learned rules" section of REVIEW.md; add it only with the user's approval.
9. Ask before merging to main or deploying.