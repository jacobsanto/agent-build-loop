#!/usr/bin/env python3
import json, os, re, sys
root = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd()))
lock = os.path.join(root, ".claude", "fresh-user.lock")
if not os.path.exists(lock):
    sys.exit(0)
data = json.load(sys.stdin)
tool, ti = data.get("tool_name", ""), data.get("tool_input", {})
allowed_dir = os.path.join(root, ".claude", "fresh-user")
if tool in ("Read", "Grep", "Glob"):
    p = os.path.realpath(os.path.join(root, ti.get("file_path") or ti.get("path") or "."))
    if p == allowed_dir or p.startswith(allowed_dir + os.sep):
        sys.exit(0)
elif tool == "Bash":
    cmd = ti.get("command", "").strip()
    if cmd == "rm -f .claude/fresh-user.lock":
        sys.exit(0)
    # An allowed prefix must not smuggle in a second command ("npx playwright test; cat src/app.js")
    # or a local file ("curl -s http://localhost file:///app/src/app.js", "curl ... -d @src/app.js").
    smuggled = re.search(r"[;|&`<>\n]|\$\(|file:|(?:^|[\s\"'=])@", cmd, re.I)
    allowed = [l.strip() for l in open(lock, encoding="utf-8") if l.strip() and not l.startswith("#")]
    if not smuggled and any(cmd == a or cmd.startswith((a + " ", a + "/", a + ":")) for a in allowed):
        sys.exit(0)
else:
    sys.exit(0)
print("Blocked: first-time-user test is running. The app's code and files are off-limits; use only the live app in the browser. Allowed shell commands must run alone: no pipes, redirects or chaining.", file=sys.stderr)
sys.exit(2)
