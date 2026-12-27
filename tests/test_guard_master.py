"""Tests for the hook that keeps the AI agent away from master.

Run with: python -m unittest discover -s tests -v
"""

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).parents[1] / ".claude" / "hooks" / "guard_master.py"
spec = importlib.util.spec_from_file_location("guard_master", HOOK)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

BLOCKED = [
    "git push",
    "git push origin",
    "git push origin master",
    "git push -u origin master",
    "git push origin HEAD:master",
    "git push origin phase-0-foundation:master",
    "git push origin phase-0-foundation:refs/heads/master",
    "git push origin phase-0-foundation master",
    "git push --all origin",
    "git push --mirror origin",
    "git push --force origin phase-0-foundation",
    "git push -f origin phase-0-foundation",
    "git push origin +phase-0-foundation",
    "git push origin --delete phase-0-foundation",
    "git push origin :phase-0-foundation",
    "git push https://github.com/someone/else.git phase-0-foundation",
    "git -C D:/Arya/RuleProof push origin master",
    'git -C "D:/some folder" push origin master',
    "git -c user.name=x push origin master",
    "git.exe push origin master",
    '& "C:\\Program Files\\Git\\cmd\\git.exe" push origin master',
    "cd /d/Arya/RuleProof && git push origin master",
    "git status; git push origin master",
    "git status\ngit push origin master",
    "git push origin phase-0-foundation && git push origin master",
    "git merge phase-0-foundation",
    "git switch master && git merge phase-0-foundation",
    "git pull origin master",
    "git switch master && git commit -m x",
    "git checkout master; git cherry-pick abc123",
    "git config alias.p push",
    "gh pr merge 1",
    "gh pr merge 1 --auto --squash",
    '"/c/Program Files/GitHub CLI/gh.exe" pr merge 1',
    "gh api -X PUT repos/o/r/pulls/1/merge",
    "curl -X PUT https://api.github.com/repos/o/r/pulls/1/merge",
    "curl -d '{}' https://api.github.com/repos/o/r/merges",
    "Invoke-RestMethod -Method Put https://api.github.com/repos/o/r/pulls/1/merge",
]

ALLOWED = [
    "git push origin phase-0-foundation",
    "git push -u origin phase-0-foundation",
    "git push origin phase-0-foundation 2>&1",
    "git push origin phase-0-review",
    "git push origin rescue/2026-12-27-hook",
    "git -C D:/Arya/RuleProof push origin phase-0-foundation",
    "git status",
    "git fetch origin",
    "git log --merges",
    "git pull --ff-only",
    "git diff master",
    "git commit -m 'work'",
    "git switch -c phase-1-policy master && git commit -m x",
    "curl -s https://api.github.com/repos/o/r",
    "python -m unittest",
]


class CommandTests(unittest.TestCase):
    def test_blocked(self):
        for command in BLOCKED:
            with self.subTest(command):
                self.assertIsNotNone(guard.check_command(command, "phase-0-foundation"))

    def test_allowed(self):
        for command in ALLOWED:
            with self.subTest(command):
                self.assertIsNone(guard.check_command(command, "phase-0-foundation"))

    def test_commit_depends_on_the_current_branch(self):
        self.assertIsNotNone(guard.check_command("git commit -m x", "master"))
        self.assertIsNone(guard.check_command("git commit -m x", "phase-0-foundation"))


class GitHubToolTests(unittest.TestCase):
    def test_merge_tool_is_blocked(self):
        self.assertIsNotNone(guard.check_github_tool("mcp__github__merge_pull_request", {}))

    def test_writes_need_a_phase_branch(self):
        tool = "mcp__github__push_files"
        self.assertIsNotNone(guard.check_github_tool(tool, {"branch": "master"}))
        self.assertIsNotNone(guard.check_github_tool(tool, {}))
        self.assertIsNone(guard.check_github_tool(tool, {"branch": "phase-0-foundation"}))


class ExitCodeTests(unittest.TestCase):
    """Run the hook the way Claude Code does."""

    def run_hook(self, text):
        return subprocess.run(
            [sys.executable, str(HOOK)], input=text, capture_output=True, text=True
        )

    def call(self, tool, command):
        return json.dumps({"tool_name": tool, "tool_input": {"command": command}})

    def test_block_is_exit_code_2_for_both_shells(self):
        for tool in ("Bash", "PowerShell"):
            with self.subTest(tool):
                result = self.run_hook(self.call(tool, "git push origin master"))
                self.assertEqual(result.returncode, 2)
                self.assertIn("Blocked by guard_master", result.stderr)

    def test_allow_is_exit_code_0(self):
        self.assertEqual(self.run_hook(self.call("Bash", "git status")).returncode, 0)

    def test_unreadable_input_is_not_a_pass(self):
        self.assertNotEqual(self.run_hook("not json").returncode, 0)


if __name__ == "__main__":
    unittest.main()
