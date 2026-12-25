---
name: "feature-audit"
description: "Use on an existing app or website to inventory every feature built so far, write retro evals for each, run them with separate verifier and reviewer agents, and report bugs ranked by severity."
---

# Feature Audit — debug what already exists

For projects built before the eval kit, or any time the user wants a full health check. Order in the standard flow: eval-kit → **feature-audit** → then feature-evals / review-loop for new work, app-qa fix-a-bug for what the audit finds.

The audit **finds and reports**. It does not fix anything unless the user says so afterwards.

## 0. Preconditions

- The eval kit is installed (REVIEW.md, hooks, specs/). If not, run eval-kit first.
- Work from the latest default branch (`git fetch`, check out `origin/main`). Create branch `chore/feature-audit-<YYYY-MM-DD>`.
- A test environment: dev server + test/seed/demo data, never production, never real sends. If none exists, say so and audit only what can run safely (static review + unit tests), marking the rest "not runnable".

## 1. Inventory — what features exist

Build the list from evidence, not memory. Sources, in order:
- Existing `specs/*/requirements.md` (already covered features).
- README, STATUS, SPEC, CHANGELOG, DESIGN docs.
- Code: routes/pages/screens, navigation menus, command registries/shortcuts, API endpoints, Edge Functions, cron/jobs, settings screens.
- Git history: merged PRs and commit subjects (`git log --merges`, `gh api .../pulls?state=closed`).
- Existing tests (what they cover is a feature; what nothing covers is a gap).

Group into user-facing features (a feature = something a user can do or rely on, e.g. "send later", "VIP split", "CSV export"), not files. Give each a kebab-case slug.

Write `specs/AUDIT.md`:
```
# Feature audit — <project> — <date>
| # | Feature | Slug | Where (main files/screens) | Risk | Existing tests | Status |
```
Risk with the one question — "what happens to a customer if this breaks?": low (looks wrong) / medium (stops working, nobody loses anything) / high (money, access, someone else's data, irreversible: sends, deletes, external writes).

Show the user the inventory and the risk ratings. Ask once: anything missing, wrong, or to skip? If the user is not around, continue with all features, high risk first.

## 2. Retro specs — one folder per feature

For each feature without a spec, create `specs/<slug>/requirements.md` (status: `audit`) describing what it does **today** according to code, docs and UI — plus where the docs and the code disagree (those are findings too).

Then `specs/<slug>/evals.md`, same format as feature-evals (keep the `- Result:` line exact):
```
## E01 — <short name>
- Covers: R1
- Type: unit | api | e2e-browser | sql | visual
- Steps: <exact>
- Expected: <exact observable result>
- Would fail if: <the bug this catches>
- Result: PENDING
- Evidence: —
```
Depth by risk: high ≥10 evals incl. adversarial (other user's data, double submit, rounding, real-send guard, permission edge); medium ≥6 incl. empty/error/loading, bad input, mobile; low ≥3 smoke + visual.

## 3. Run — separate agents, high risk first

Process features in order high → medium → low. At most 3 features in parallel. For each feature spawn, each in a fresh context (Agent tool):

**Verifier**
> Run every eval in specs/<slug>/evals.md exactly as written against the running test app (browser for e2e/visual, desktop and 390px). Set each Result to PASS / FAIL / BLOCKED (can't run, say why) with evidence (output, screenshot path, observed vs expected). Do not edit app code or change any eval's Steps/Expected.

**Reviewer**
> Review the code of this feature (files listed in AUDIT.md) against REVIEW.md. Report only real problems with severity, category, location, evidence, suggested fix. Ignore what REVIEW.md says to ignore. Do not edit code.

The orchestrator (you) never edits app code during the audit. Do not set any requirements status to `building` (keeps the Stop hook out of the way).

Also run the project's existing test/typecheck/lint commands once and record results.

## 4. Report

Update `specs/AUDIT.md`:
- Status per feature: OK / BUGS / NOT RUNNABLE.
- **Bug list**, ranked blocker → major → minor:
```
| ID | Severity | Feature | Category | What happens | Evidence | Suggested fix |
```
- Doc vs code mismatches.
- Coverage gaps (features with no automated test).
- Recurring categories across features → proposed one-line rules for REVIEW.md "Learned rules" (add only with user approval).

Commit specs + AUDIT.md on the audit branch, push, open a PR "Feature audit <date>". Do not merge.

Tell the user, short:
- features found, how many OK / with bugs / not runnable;
- the blockers and majors, one line each;
- next step per bug: `/app-qa fix-a-bug <ID>` (start with blockers). The retro specs and evals now protect these features for future review-loops.