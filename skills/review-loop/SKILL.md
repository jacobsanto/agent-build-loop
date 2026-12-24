---
name: "review-loop"
description: "Use after a feature's evals are approved (feature-evals): builds it with separate builder, verifier and reviewer subagents in capped rounds until all evals pass, then proposes learned rules."
---

# Review Loop

Step 2 of the pipeline: feature-evals → **review-loop** → app-qa.
You are the **orchestrator**. You do not write app code yourself. You run three subagents, each in its own fresh context (Agent tool), so nobody reviews their own decisions and nobody just agrees with the main thread.

## 0. Preconditions — check, don't assume

- `specs/<slug>/requirements.md` has `status: reviewed`. If it is draft/in-review, stop and send the user back to feature-evals.
- `REVIEW.md`, hooks and CLAUDE.md block exist. If not, run eval-kit first.
- Git: clean working tree; create/switch to `feat/<slug>` from the main branch.
- A dev environment with **test data only** (local DB, seed, Supabase branch, sandbox keys). If the only database reachable is production, stop and ask.
- Write `<slug>` to `.claude/active-feature`; set requirements `status: building`.

## 1. state.md

Create `specs/<slug>/state.md` and keep it current after every step:
```
---
status: running      # running | waiting-user | escalated | done
round: 1
max_rounds: 5
---
## Evals
| ID | Result | Since round |
## Open findings
| ID | Severity | Category | Where | First seen round | Fix attempts |
## Rounds
- R1: built … / verifier 7/10 pass / reviewer 3 new findings
## Approach changes
```

## 2. One round

**Builder** (subagent). Give it: requirements.md, evals.md, mockup path, REVIEW.md, and for rounds ≥2 the open findings and failing evals from state.md.
> Implement/fix the feature on branch feat/<slug>. Match the mockup. Fix each finding by its *category* everywhere it occurs in this change, not only at the reported spot. Do not edit evals.md or requirements.md. Run the project's build/lint/typecheck before finishing. Report: files changed, what you did per finding, anything you could not do and why.

From round 4 on (after 3 rounds without success) add:
> The current approach has failed 3 rounds. Before coding, write a short note in state.md under "Approach changes": why it keeps failing and the different approach you'll take. Then implement that approach.

**Verifier** (subagent). Give it: evals.md, mockup path, how to run the app/tests from REVIEW.md.
> Run every eval exactly as written. Browser evals: use the browser (Playwright or the available browser tool) against the running app; compare to the mockup at desktop and 390px; take screenshots. Update each `- Result:` to PASS or FAIL and fill `- Evidence:` (command output, screenshot path, exact observed value). You may not edit app code or change any eval's Steps/Expected. A FAIL needs the observed vs expected value.

**Reviewer** (subagent). Give it: REVIEW.md, requirements.md, the diff, and the list of findings already reported.
> Find what the evals missed, using REVIEW.md rules and severities. Round 1: review the full diff vs main. Later rounds: review ONLY the diff of the last round's fixes, and do not re-report anything already in the findings list. Every finding needs severity, category, location, evidence, suggested fix. Ignore what REVIEW.md says to ignore. You may not edit code.

After the round:
- Merge results into state.md; a finding matching an existing one (same category + location) increments its Fix attempts instead of creating a new one.
- If all evals PASS → commit: `feat(<slug>): working version, round N`.
- `round += 1`.

## 3. Stop rules — check after every round

- **Done**: all evals PASS and the reviewer reports no new blocker/major findings → go to 5.
- **Same problem twice**: any finding or failing eval still there after 2 fix attempts → escalate.
- **Round cap**: round 5 completed without Done → escalate.
- **Decision only the user can make** (product choice, conflicting requirements, eval looks wrong) → set `status: waiting-user`, send a short progress report and the question. Resume after the answer. Never edit an approved eval without the user's OK.

Escalate = set state `status: escalated`, send: what passes, what still fails, the recurring categories, what the builder tried, your recommendation. Leave the branch as is (last working commit is the rollback point).

For high-risk features, if the user's Claude Code has the built-in code review command, run it once at the end as an extra independent pass and treat its findings like reviewer findings.

## 4. Learned rules (end of every run, done or escalated)

Look for:
- the same category appearing in ≥2 rounds of this feature, or in other `specs/*/state.md` files;
- findings the user dismissed as not real problems (false alarms).

For each, propose a one-line rule, e.g. `- [2026-10-30] Every new Supabase query must go through a table with RLS enabled (from: invoices-export, reason: missed-bug)`. Add to the "Learned rules" section of REVIEW.md **only after the user approves**. Max 3 proposals per run; merge with existing rules rather than piling up.

## 5. Finish

- requirements `status: done`, state `status: done`, delete `.claude/active-feature`.
- Report in a few lines: evals passed, rounds used, findings fixed, learned rules proposed.
- For medium/high risk suggest running app-qa (first-time-user) on this feature.
- Ask before merging to main or deploying.