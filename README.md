# agent-build-loop

AI coding agents are quick to say "done". These skills and hooks make them prove it first.

I'm not a traditional coder. I diagnose systems, design the fix and direct the agents that build it, so I can't rely on spotting a bad line of code by eye. I need a process where weak work fails on its own. This is the one I use on my own projects, with [Claude Code](https://code.claude.com/docs).

## The loop

```mermaid
flowchart LR
    A[feature-evals<br>what does done mean?] --> B{You approve?}
    B -- no --> A
    B -- yes --> C[review-loop<br>build, verify, review]
    C -- an eval fails --> C
    C -- all pass --> D[app-qa<br>a first-time user tries it]
    D -- bug found --> C
    D -- clean --> E[You decide to ship]
```

1. **Define done before building.** The agent rates the risk by asking what happens to a customer if this breaks. Then it writes requirements and exact evals. Each eval names the lazy implementation it would catch.
2. **Nobody reviews their own work.** Builder, verifier and reviewer are separate agents with separate context. The builder isn't allowed to change the evals.
3. **Loops have a limit.** After five rounds, or two failed attempts at the same problem, the agents stop and come back to you.
4. **Someone tries it cold.** A last agent uses the live app as a new customer, locked out of the code.

## What enforces it

Instructions can be forgotten, so three small hooks block the shortcuts:

| Hook | What it blocks |
|---|---|
| `feature_gate.py` | Editing app code before you approve the evals |
| `evals_gate.py` | Finishing while an eval is pending or failing |
| `fresh_user_guard.py` | Reading the code during the first-time-user test |

## Skills

| Skill | Use it |
|---|---|
| [`eval-kit`](skills/eval-kit/SKILL.md) | Once per repo, to install the review rules and hooks |
| [`feature-evals`](skills/feature-evals/SKILL.md) | Before a new feature |
| [`review-loop`](skills/review-loop/SKILL.md) | To build it, once you approve |
| [`app-qa`](skills/app-qa/SKILL.md) | After the build, or to fix a bug from its root cause |
| [`tests-first`](skills/tests-first/SKILL.md) | Before a change or refactor that must not alter today's behavior |
| [`verify-setup`](skills/verify-setup/SKILL.md) | To teach a repo how to check itself from a clean clone |
| [`feature-audit`](skills/feature-audit/SKILL.md) | To check an app that was built without any of this |

See [a short example](examples/checkout-coupon) of what the agent writes before it is allowed to build.

## Two things it caught

- **A saving that removed the tests.** To cut CI costs, an agent changed an expensive macOS workflow to run only on demand. The change looked right and passed its checks. An independent reviewer noticed that this workflow was the only place the web tests ran. They now run on Linux.
- **A hole in its own guard.** While preparing this repo, I had tests written for the hooks. The first-time-user guard accepted `npx playwright test; cat src/app.js`, because it only looked at how the command started. The fix and its test are in this repo.

## Install

```bash
git clone https://github.com/jacobsanto/agent-build-loop.git
mkdir -p ~/.claude/skills
cp -R agent-build-loop/skills/* ~/.claude/skills/
```

Then open a project in Claude Code and run `/eval-kit`. It works on a branch and opens a pull request for you to review. The hooks need Python 3.

## Limits

- `feature_gate.py` watches the edit tools. An agent that writes files through the shell can still get past it.
- The hooks guide a cooperative agent. They are not a security sandbox.
- Separate agents cost more tokens than one. For a low-risk change, `tests-first` alone is often enough.
- Evals are only as good as the risks you thought of. That is why the last step is someone who has never seen the app.

## Test the hooks

```bash
python3 -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
