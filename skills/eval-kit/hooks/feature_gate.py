#!/usr/bin/env python3
import json, os, re, sys
root = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
active = os.path.join(root, ".claude", "active-feature")
if not os.path.exists(active):
    sys.exit(0)
slug = open(active, encoding="utf-8").read().strip()
req = os.path.join(root, "specs", slug, "requirements.md")
if not os.path.exists(req):
    sys.exit(0)
m = re.search(r"^status:\s*([\w-]+)", open(req, encoding="utf-8").read(), re.M)
status = m.group(1) if m else "draft"
if status not in ("draft", "in-review"):
    sys.exit(0)
ti = json.load(sys.stdin).get("tool_input", {})
path = ti.get("file_path") or ti.get("notebook_path") or ""
rel = os.path.relpath(os.path.abspath(path), root) if path else ""
if rel.startswith(("specs" + os.sep, ".claude" + os.sep)) or rel in ("REVIEW.md", "CLAUDE.md", ".gitignore"):
    sys.exit(0)
print(f"Blocked: feature '{slug}' is '{status}'. Evals and mockup must be approved by the user (status: reviewed) before any app code is written.", file=sys.stderr)
sys.exit(2)
