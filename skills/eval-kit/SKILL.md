---
name: "eval-kit"
description: "Use once per app or website project to install the standard eval kit (REVIEW.md, CLAUDE.md rules, hooks, specs/) on the current main and open a PR, so feature-evals, review-loop and app-qa work there."
---

# Eval Kit — standard install for any project

One command per project: `/eval-kit`. Installs the same standard kit everywhere, adapted to the project's stack. After it is merged, the project uses: feature-evals → (user approves) → review-loop → app-qa.

Idempotent: if the kit is already there, check each piece, fix only what is missing or outdated, and say so.

## 1. Start from the real current code

- Must be inside a git repo. If not, ask whether to `git init` first.
- `git fetch` and work from the latest default branch (`origin/main` or whatever HEAD points to). Never install on a stale local copy.
- If the working tree has uncommitted changes, stop and tell the user; don't mix them into the kit.
- Create branch `chore/eval-kit`.

## 2. Read the project (don't guess)

Find and note, from files only:
- Stack and package manager (package.json + lockfile, pnpm-workspace, requirements.txt/pyproject, Expo app.json, Supabase folder, Streamlit, static site, Lovable export).
- Commands: dev server + URL, build, typecheck/lint, unit tests, e2e tests (Playwright/Cypress), backend tests.
- Test data: seed files, fixtures, demo mode, `.env.example`, Supabase branches/local stack.
- Existing docs: README, STATUS, SPEC, CLAUDE.md, AGENTS.md, DESIGN.md, design tokens.
- What is dangerous in THIS app: sends (email/SMS/WhatsApp/push), payments or amounts, auth/tokens/API keys, multi-user data (RLS), deletes, external writes (payment provider, booking system, email, tax or accounting API …).

## 3. Install the kit

Create or update exactly these. Never overwrite user content — merge.

### 3.1 `specs/.gitkeep`

### 3.2 `REVIEW.md` (repo root)
Use this structure. Fill every section with what you found in step 2 — concrete commands, concrete dangers, concrete test data. No placeholders left in.
```
# REVIEW.md — review rules for <project>

## What this app must never do
- <project-specific, e.g. send a real email/SMS from a test; charge or move money; show one user's data to another; leak tokens/keys; delete without undo>

## Severity
- blocker — customer loses money, access or privacy; data corrupted; irreversible action; secret exposed. Must fix.
- major — feature broken or wrong result; requirement not met. Must fix.
- minor — looks wrong vs mockup, rough edge, confusing copy. Fix if cheap.

## Always check
- Auth/permissions and row-level access on every new query, endpoint or function
- Secrets never in client code, logs, URLs or git
- Money: rounding, currency, idempotency, totals reconcile
- Error, empty and loading states exist
- Mobile layout at 390px
- Non-English text: accents, sorting, search
- No real sends and no production writes from dev or test
- <project-specific checks>

## Ignore
- Formatting and naming taste that doesn't affect behaviour or readability
- Refactors outside the change

## How to test
- Dev server: <command> → <URL>
- Build / typecheck: <commands>
- Unit tests: <command>
- e2e: <command or "none yet">
- Test data: <seed / demo mode / fixtures>
- Test database: <local stack / Supabase branch / sqlite copy>. Never the production project.

## Report format
| ID | Severity | Category | Where (file:line or screen) | Evidence | Suggested fix |
Category = the kind of problem, so it is fixed everywhere, not only in one spot.

## Learned rules
<!-- one line each, added only with user approval -->
<!-- - [YYYY-MM-DD] <rule> (from: <feature>, reason: missed-bug | false-alarm) -->
```

### 3.3 `CLAUDE.md` — add this block (create the file if missing; keep everything already there)
```
## Build & review workflow
@REVIEW.md
- Every new feature: run feature-evals first, wait for my approval, then review-loop. After medium/high risk features, app-qa (first-time user).
- Bugs: app-qa fix-a-bug (reproduce first, root cause, then fix).
- Git: one branch per feature (feat/<slug>) or bug (fix/<slug>). Never commit straight to main.
- Commit every working version (all evals green in a round) so any change can be rolled back.
- Tests run against test/seed data only. Never touch the production database and never send real emails/messages/payments while testing.
```

### 3.4 Hooks — `.claude/hooks/`

Copy the three files from this skill's `hooks/` folder unchanged, `chmod +x`:

- `feature_gate.py`: no app code before the user approves the evals.
- `evals_gate.py`: the agent can't stop and call it done while an eval is PENDING or FAIL.
- `fresh_user_guard.py`: during a first-time-user test, the code is off-limits.

### 3.5 `.claude/settings.json` — MERGE these hooks into what exists (keep permissions, env, other hooks)
```json
{
  "hooks": {
    "PreToolUse": [
      {"matcher": "Edit|Write|MultiEdit|NotebookEdit", "hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/feature_gate.py\""}]},
      {"matcher": "Read|Grep|Glob|Bash", "hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/fresh_user_guard.py\""}]}
    ],
    "Stop": [
      {"hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/evals_gate.py\""}]}
    ]
  }
}
```
Validate the result is valid JSON.

### 3.6 `.gitignore` — append if missing
```
# eval kit (local state)
.claude/active-feature
.claude/fresh-user.lock
.claude/fresh-user/
```

## 4. Self-test the hooks (in a temp dir, never in the repo)

With `CLAUDE_PROJECT_DIR` pointing at a throwaway folder containing a fake `specs/demo/` and `.claude/active-feature`, confirm:
1. feature_gate: blocks an app file while status is `in-review` (exit 2); allows `specs/demo/evals.md` (exit 0).
2. evals_gate: blocks Stop with status `building` and one `- Result: FAIL` (exit 2); allows when all PASS (exit 0).
3. fresh_user_guard: with the lock present, blocks Read of an app file and `cat` (exit 2); allows an allow-listed command (exit 0).
If `python3` is missing, tell the user and stop. Delete the temp folder afterwards.

## 5. Ship it

- Commit on `chore/eval-kit`: `chore: install eval kit (REVIEW.md, hooks, specs)`.
- Push and open a PR (gh) titled "Install eval kit". PR body: what was added, the "must never do" list, the test commands found, hook self-test results.
- If there is no remote, leave the commit on the branch and say so.
- Do not merge. The user reviews REVIEW.md first.

## 6. Report (short)

- PR link (or branch).
- The "What this app must never do" list — ask the user to correct or add to it before merging.
- Anything missing that the kit needs (no tests, no test database, no e2e) as one line each, with the suggestion to make it the first feature-evals item.
- Next step: `/feature-evals <feature>`.