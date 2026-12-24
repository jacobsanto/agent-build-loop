---
name: "feature-evals"
description: "Use before building any new feature in an app or website (any project): rates risk, writes requirements, strict evals and an HTML mockup, and gates building until the user approves."
---

# Feature Evals

Step 1 of the build pipeline: **feature-evals → (user approves) → review-loop → app-qa**.
The question is not "did someone read the code" but "what could go wrong with this change and how do we catch it". Nothing gets built until there is a strict, approved definition of done.

Works in any project (Next.js, Vite/React, Expo, Lovable exports, Streamlit, plain sites). Adapt commands to the stack you find; never assume one.

## 0. Project setup

If `REVIEW.md`, `specs/` or `.claude/hooks/` is missing, run **eval-kit** first. It installs them once per repo.

## 1. Name the feature

Short kebab-case slug. Create `specs/<slug>/`. Write the slug to `.claude/active-feature`. If the user gave requirements loosely, extract them; if something essential is ambiguous, ask once, briefly.

## 2. Rate the risk — one question

**"What happens to a customer if this feature breaks?"**
- **low** — something only looks wrong (layout, copy, colour).
- **medium** — something stops working, but nobody loses anything and it can be fixed later.
- **high** — someone can lose money, get locked out, see another person's data, or something irreversible happens (payment, deletion, an email/message/invoice sent to a real recipient, data written to an external system).

Automatically **high** if the feature touches: payments, amounts, invoices, reconciliation; auth, roles, permissions, RLS; personal or multi-tenant data; bulk send (email, SMS, WhatsApp, push); deletes or migrations; external APIs that write.
Record `risk:` and a one-line `risk_reason:` in requirements.md. The user can override.

## 3. requirements.md

```
---
feature: <slug>
status: draft            # draft → in-review → reviewed → building → done | escalated
risk: low|medium|high
risk_reason: <one line>
---
# <Feature name>
## Goal (one sentence, from the user's point of view)
## Requirements
- R1 …   (each one testable, numbered)
## Out of scope
## Decisions I made on my own (assumptions the user must confirm)
```

## 4. evals.md — strict enough that bad work fails

Every requirement is covered by at least one eval. Each eval is a fixed, repeatable check with an exact expected result. Format (keep the `- Result:` line exactly, the Stop hook reads it):

```
## E01 — <short name>
- Covers: R1
- Type: unit | api | e2e-browser | sql | visual
- Steps: <exact command, or exact browser steps with test data>
- Expected: <exact observable result — values, text, status codes, row counts>
- Would fail if: <the wrong/lazy implementation this catches>
- Result: PENDING
- Evidence: —
```

Strictness by risk:
- **low**: ≥3 evals. Happy path + visual match to mockup (desktop and mobile).
- **medium**: ≥6. Adds empty, loading and error states, validation, bad input, mobile layout, refresh/back-button behaviour.
- **high**: ≥10. Adds adversarial cases: another user's data is NOT visible/editable, double-submit/idempotency, boundary and rounding on amounts, partial failure leaves no half-written data, nothing is sent to real recipients from test, permission downgrade mid-session. Every expected value is exact (e.g. `total = 1,234.56 €`, not "correct total").

Self-check before finishing: for each eval ask "would a stub or a hard-coded page pass this?" If yes, tighten it. Remove vague evals ("works well", "looks good").

## 5. Mockup (if the feature has UI)

Build `specs/<slug>/mockup/index.html` — one self-contained HTML page, no build step, using the project's real design tokens/fonts/components if they exist. Show every state the screen can be in (empty, loading, filled, error, success) and each at desktop width and at 390px mobile, side by side. This is the design the real app is checked against; it is cheap to change now and expensive later.

## 6. Hand over for review — then STOP

1. Set `status: in-review`.
2. Tell the user, briefly: risk level and why, number of evals, and the list under "Decisions I made on my own".
3. Open the files for them (`open specs/<slug>/mockup/index.html` on macOS, plus evals.md).
4. Do not write any app code. Wait.
5. If they request changes, apply them to requirements/evals/mockup and hand over again.
6. On explicit approval: set `status: reviewed`. Tell them the next step is review-loop for this feature.
