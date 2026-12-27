"""Tests for the hook that guards the route into master."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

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
    "git merge --no-ff phase-0-foundation",
    "git merge --squash phase-0-foundation",
    "git merge --ff-only some-other-branch",
    "git merge --ff-only phase-0-foundation --no-ff",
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
    "git merge --ff-only phase-0-foundation",
    "git switch master && git merge --ff-only phase-0-foundation",
    "git status",
    "git fetch origin",
    "git log --merges",
    "git pull --ff-only",
    "git diff master",
    "git commit -m 'work'",
    "git switch -c phase-1-policy master && git commit -m x",
    "curl -s https://api.github.com/repos/o/r",
    "python -m pytest",
]

BLOCKED_EVEN_AFTER_THE_PHASE_BRANCH_IS_PUSHED = [
    "git push --force origin master",
    "git push origin +master",
    "git push origin --delete master",
    "git push origin :master",
    "git push origin phase-0-foundation:master",
    "git push origin master phase-0-foundation",
]


@pytest.mark.parametrize("command", BLOCKED)
def test_blocked(command):
    assert guard.check_command(command, "phase-0-foundation")


@pytest.mark.parametrize("command", ALLOWED)
def test_allowed(command):
    assert guard.check_command(command, "phase-0-foundation") is None


def test_commit_depends_on_the_current_branch():
    assert guard.check_command("git commit -m x", "master")
    assert guard.check_command("git commit -m x", "phase-0-foundation") is None


def test_master_push_needs_a_pushed_phase_branch():
    assert guard.check_command("git push origin master", "master", False)
    assert guard.check_command("git push origin master", "master", True) is None


@pytest.mark.parametrize("command", BLOCKED_EVEN_AFTER_THE_PHASE_BRANCH_IS_PUSHED)
def test_unsafe_master_pushes_stay_blocked(command):
    assert guard.check_command(command, "master", True)


def test_pushed_phase_branch_is_read_from_a_real_repository(tmp_path):
    def git(*args):
        identity = ["-c", "user.name=test", "-c", "user.email=test@example.invalid"]
        subprocess.run(["git", *identity, *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-b", "master")
    git("commit", "--allow-empty", "-m", "one")
    assert not guard.master_is_on_pushed_phase_branch(tmp_path)

    git("update-ref", "refs/remotes/origin/phase-0-test", "master")
    assert guard.master_is_on_pushed_phase_branch(tmp_path)

    git("commit", "--allow-empty", "-m", "two")
    assert not guard.master_is_on_pushed_phase_branch(tmp_path)


def test_github_merge_tool_is_blocked():
    assert guard.check_github_tool("mcp__github__merge_pull_request", {})


def test_github_file_writes_need_a_phase_branch():
    tool = "mcp__github__push_files"
    assert guard.check_github_tool(tool, {"branch": "master"})
    assert guard.check_github_tool(tool, {})
    assert guard.check_github_tool(tool, {"branch": "phase-0-foundation"}) is None


def run_hook(text):
    """Run the hook the way Claude Code does."""
    return subprocess.run([sys.executable, str(HOOK)], input=text, capture_output=True, text=True)


def shell_call(tool, command):
    return json.dumps({"tool_name": tool, "tool_input": {"command": command}})


@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
def test_a_block_is_exit_code_2(tool):
    result = run_hook(shell_call(tool, "git push --force origin master"))
    assert result.returncode == 2
    assert "Blocked by guard_master" in result.stderr


def test_an_allowed_command_is_exit_code_0():
    assert run_hook(shell_call("Bash", "git status")).returncode == 0


def test_unreadable_input_is_not_a_pass():
    assert run_hook("not json").returncode != 0
