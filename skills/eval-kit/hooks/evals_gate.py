#!/usr/bin/env python3
import os, re, sys
root = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
active = os.path.join(root, ".claude", "active-feature")
if not os.path.exists(active):
    sys.exit(0)
slug = open(active, encoding="utf-8").read().strip()
d = os.path.join(root, "specs", slug)
def read(p):
    p = os.path.join(d, p)
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""
m = re.search(r"^status:\s*([\w-]+)", read("requirements.md"), re.M)
if not m or m.group(1) != "building":
    sys.exit(0)
if re.search(r"^status:\s*(escalated|waiting-user)", read("state.md"), re.M):
    sys.exit(0)
open_evals = re.findall(r"^\s*-\s*Result:\s*(PENDING|FAIL)", read("evals.md"), re.M | re.I)
if not open_evals:
    sys.exit(0)
print(f"Not done: {len(open_evals)} eval(s) in specs/{slug}/evals.md are PENDING or FAIL. Continue the review loop, or set status: waiting-user / escalated in state.md if you must stop and ask the user.", file=sys.stderr)
sys.exit(2)
