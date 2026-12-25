"""The hooks are the part that enforces the loop, so they are the part with tests. No dependencies."""
import json, os, subprocess, sys, tempfile, unittest
HOOKS = os.environ.get("HOOKS_DIR") or os.path.join(os.path.dirname(__file__), "..", "skills", "eval-kit", "hooks")


class HookCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.addCleanup(self.tmp.cleanup)

    def write(self, path, text):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(text)

    def run_hook(self, name, tool="", **tool_input):
        return subprocess.run([sys.executable, os.path.join(HOOKS, name)], text=True, capture_output=True,
                              input=json.dumps({"tool_name": tool, "tool_input": tool_input}),
                              env={**os.environ, "CLAUDE_PROJECT_DIR": self.root}).returncode

    def feature(self, status, result="PENDING", state="running"):
        self.write(".claude/active-feature", "demo")
        self.write("specs/demo/requirements.md", f"---\nstatus: {status}\n---\n")
        self.write("specs/demo/evals.md", f"## E01\n- Result: {result}\n")
        self.write("specs/demo/state.md", f"---\nstatus: {state}\n---\n")


class FeatureGate(HookCase):
    def edit(self, path):
        return self.run_hook("feature_gate.py", "Edit", file_path=os.path.join(self.root, path))

    def test_no_active_feature_does_nothing(self):
        self.assertEqual(self.edit("src/app.js"), 0)

    def test_app_code_is_blocked_until_approval(self):
        for status in ("draft", "in-review"):
            self.feature(status)
            self.assertEqual(self.edit("src/app.js"), 2, status)

    def test_specs_stay_editable_before_approval(self):
        self.feature("in-review")
        self.assertEqual(self.edit("specs/demo/evals.md"), 0)

    def test_approved_feature_can_be_built(self):
        self.feature("reviewed")
        self.assertEqual(self.edit("src/app.js"), 0)


class EvalsGate(HookCase):
    def stop(self):
        return self.run_hook("evals_gate.py")

    def test_cannot_finish_with_open_evals(self):
        for result in ("PENDING", "FAIL"):
            self.feature("building", result)
            self.assertEqual(self.stop(), 2, result)

    def test_can_finish_when_all_pass(self):
        self.feature("building", "PASS")
        self.assertEqual(self.stop(), 0)

    def test_can_stop_to_ask_the_user(self):
        for state in ("waiting-user", "escalated"):
            self.feature("building", "FAIL", state)
            self.assertEqual(self.stop(), 0, state)


class FreshUserGuard(HookCase):
    def lock(self):
        self.write(".claude/fresh-user.lock", "npx playwright\ncurl -s http://localhost\n")

    def bash(self, cmd):
        return self.run_hook("fresh_user_guard.py", "Bash", command=cmd)

    def read(self, path):
        return self.run_hook("fresh_user_guard.py", "Read", file_path=os.path.join(self.root, path))

    def test_without_lock_everything_is_allowed(self):
        self.assertEqual(self.read("src/app.js"), 0)

    def test_code_is_off_limits(self):
        self.lock()
        self.assertEqual(self.read("src/app.js"), 2)
        self.assertEqual(self.bash("cat src/app.js"), 2)

    def test_own_folder_and_allowed_commands_work(self):
        self.lock()
        self.assertEqual(self.read(".claude/fresh-user/report.md"), 0)
        self.assertEqual(self.bash("npx playwright test"), 0)
        self.assertEqual(self.bash("curl -s http://localhost:3000/"), 0)
        self.assertEqual(self.bash("rm -f .claude/fresh-user.lock"), 0)

    def test_allowed_prefix_cannot_carry_a_second_command(self):
        self.lock()
        for cmd in ("npx playwright test; cat src/app.js", "npx playwright test && cat src/app.js",
                    "npx playwright $(cat src/app.js)", "curl -s http://localhost < src/app.js"):
            self.assertEqual(self.bash(cmd), 2, cmd)

    def test_allowed_prefix_cannot_read_a_local_file(self):
        self.lock()
        for cmd in ("curl -s http://localhost file:///app/src/app.js", "npx playwright screenshot FILE:///app/src/app.js x.png",
                    "curl -s http://localhost:3000 -d @src/app.js", 'curl -s http://localhost:3000 -F "f=@src/app.js"',
                    "curl -s http://localhost:3000 --data=@src/app.js"):
            self.assertEqual(self.bash(cmd), 2, cmd)
        self.assertEqual(self.bash("curl -s http://localhost:3000/login -d email=guest@example.com"), 0)

    def test_lookalike_paths_are_blocked(self):
        self.lock()
        self.assertEqual(self.read(".claude/fresh-user-notes/app.js"), 2)
        self.assertEqual(self.read(".claude/fresh-user/../../src/app.js"), 2)


if __name__ == "__main__":
    unittest.main()
