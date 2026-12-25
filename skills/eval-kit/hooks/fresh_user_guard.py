#!/usr/bin/env python3
"""While .claude/fresh-user.lock exists, the first-time-user agent may not read the app's code.
A guardrail for a cooperative agent, not a sandbox."""
import json, os, re, shlex, sys
root = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd()))
lock = os.path.join(root, ".claude", "fresh-user.lock")
if not os.path.exists(lock):
    sys.exit(0)
allowed_dir = os.path.join(root, ".claude", "fresh-user")


def own(path):
    p = os.path.realpath(os.path.join(root, path))
    return p == allowed_dir or p.startswith(allowed_dir + os.sep)


def more_than_one_command(cmd):
    """True unless the shell would run exactly one plain command. Quoted text is data."""
    if "\n" in cmd:
        return True
    quote, i = "", 0
    while i < len(cmd):
        c = cmd[i]
        if c == "\\" and quote != "'":
            i += 2
            continue
        if quote != "'" and (c == "`" or cmd.startswith("$(", i)):
            return True
        if quote:
            quote = "" if c == quote else quote
        elif c in ";|&<>" or cmd.startswith(("$'", '$"'), i) or (c == "#" and cmd[i - 1].isspace()):
            return True
        elif c in "'\"":
            quote = c
        i += 1
    return bool(quote)


def curl_options(args):
    """Yield (option, value): "-sXPOST" is ("-X", "POST"), "-d x" is ("-d", "x"), "--data=x" is ("--data", "x")."""
    for i, a in enumerate(args):
        following = args[i + 1] if i + 1 < len(args) else ""
        if a.startswith("--"):
            name, eq, value = a.partition("=")
            yield name, value if eq else following
        elif a.startswith("-"):
            rest = a[1:].lstrip("sSfkLivgGNIOjq#0123456")  # flags that take no value
            if rest:
                yield "-" + rest[0], rest[1:] or following


def reads_local_file(args):
    if any(re.match(r"\s*file:", a, re.I) for a in args):
        return True
    if args[0] == "curl":
        for opt, value in curl_options(args[1:]):
            if opt in ("-T", "--upload-file", "-K", "--config"):
                return True
            source = {"-F": r"(?:^|=)[@<]([^;]*)", "--form": r"(?:^|=)[@<]([^;]*)", "--data-urlencode": r"^[^=]*?@(.*)"}
            m = re.search(source.get(opt, r"^@(.*)"), value)
            if m and not own(m.group(1)):
                return True
    # "playwright screenshot <url>" also accepts the path of a local file.
    if "playwright" in args and args[args.index("playwright") + 1:][:1] in (["screenshot"], ["pdf"]):
        return not any(re.match(r"https?://|localhost\b|127\.0\.0\.1\b", a) for a in args)
    return False


def matches(args, prefix):
    """The last word of an allowed prefix may go on as a URL: http://localhost -> http://localhost:3000/login."""
    n = len(prefix)
    return args[:n - 1] == prefix[:-1] and len(args) >= n and (
        args[n - 1] == prefix[-1] or ("://" in prefix[-1] and args[n - 1].startswith(tuple(prefix[-1] + c for c in ":/?"))))


def allowed(tool, ti):
    if tool in ("Read", "Grep", "Glob"):
        pattern = ti.get("pattern") or "" if tool == "Glob" else ""
        if ".." in pattern.split("/") or (os.path.isabs(pattern) and not own(pattern)):
            return False
        return own(ti.get("file_path") or ti.get("path") or ".")
    if tool == "Bash":
        cmd = re.sub(r"\s+2>&1$", "", ti["command"].strip())
        if cmd == "rm -f .claude/fresh-user.lock":
            return True
        if more_than_one_command(cmd):
            return False
        args = shlex.split(cmd)
        prefixes = [shlex.split(l) for l in open(lock, encoding="utf-8") if l.strip() and not l.startswith("#")]
        return any(matches(args, p) for p in prefixes) and not reads_local_file(args)
    return True


try:
    data = json.load(sys.stdin)
    ok = allowed(data.get("tool_name", ""), data.get("tool_input", {}))
except Exception:
    ok = False  # any other exit code than 2 would let the call through
if ok:
    sys.exit(0)
print("Blocked: first-time-user test is running. The app's code and files are off-limits; use only the live app in the browser. "
      "Allowed shell commands must run alone, on one line: no pipes, redirects, chaining or local files.", file=sys.stderr)
sys.exit(2)
