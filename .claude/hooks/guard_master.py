"""Claude Code hook: allow the AI agent only one careful route into master.

The owner lets the agent merge a phase branch once it is safe. The route is: push
the phase branch, wait for CI, fast-forward master to it, then push master. Direct
commits on master, force pushes, deletions and merges through the GitHub API stay
blocked. The hook does not check that CI passed; the agent must do that.

Claude Code runs this before every shell command and GitHub tool call. It sends
the call as JSON on standard input. Exit code 2 blocks the call; 0 lets it go on.
Any crash also blocks, because settings.json sets "onFailure": "block".

This is a safety net, not a security boundary. It reads the text of the command,
so a command hidden in a script or an encoded string can get past it, and it
cannot see a button being clicked on the GitHub website.
"""

import json
import re
import subprocess
import sys

# Refs the agent may push freely: phase branches, phase tags, rescue branches.
PUSHABLE = re.compile(r"(phase-\d+-[a-z0-9-]+|rescue/[A-Za-z0-9._-]+)")

# One command-line value, with or without quotes.
VALUE = r"""(?:"[^"]*"|'[^']*'|[^\s;&|]+)"""

# "git", then any global options such as -C <folder>, then the subcommand and the
# rest of that command, up to the next separator.
GIT = re.compile(
    r"(?<![\w.-])git(?:\.exe)?[\"']?"
    rf"(?P<options>(?:\s+(?:-[cC]\s+{VALUE}|--?[\w-]+(?:={VALUE})?))*)"
    r"\s+(?P<sub>[a-z][a-z-]*)(?P<args>[^;&|\n]*)"
)
GH = re.compile(r"(?<![\w.-])gh(?:\.exe)?[\"']?\s+(?:pr|api|repo)\b")
GITHUB_API = re.compile(r"api\.github\.com|github\.com/graphql", re.I)
API_WRITE = re.compile(
    r"\b(?:POST|PUT|PATCH|DELETE)\b|\s(?:-d|--data\S*|--json|-Body)\b|/merges?\b", re.I
)

NEVER = {"send-pack", "http-push", "subtree"}
MAKES_COMMITS = {"commit", "cherry-pick", "revert", "rebase", "am"}


def split_args(args):
    args = re.sub(r"\s\d?>.*", "", args)  # drop output redirection
    return [word.strip("\"'") for word in args.split()]


def check_push(args, master_is_on_phase_branch):
    """Allow phase and rescue refs, or master alone once GitHub has its commit."""
    words = [w for w in split_args(args) if w not in ("-u", "--set-upstream")]
    if words == ["origin", "master"]:
        if master_is_on_phase_branch:
            return None
        return "push the phase branch first; master may only follow a pushed phase branch"
    if len(words) >= 2 and words[0] == "origin":
        if all(PUSHABLE.fullmatch(w) for w in words[1:]):
            return None
    return "only 'git push [-u] origin <phase-N-name or rescue/name>' is allowed"


def check_merge(args):
    """Allow only: git merge --ff-only <phase branch>"""
    words = split_args(args)
    if len(words) == 2 and words[0] == "--ff-only" and PUSHABLE.fullmatch(words[1]):
        return None
    return "only 'git merge --ff-only <phase branch>' is allowed"


def check_command(command, branch, master_is_on_phase_branch=False):
    """Return the reason to block a shell command, or None to let it run."""
    if GH.search(command):
        return "the GitHub CLI is not used in this project"
    if GITHUB_API.search(command) and API_WRITE.search(command):
        return "changing GitHub through its API is not allowed"
    if re.search(r"alias\.", command) and GIT.search(command):
        return "git aliases could hide a push or a merge"

    goes_to_master = False
    for match in GIT.finditer(command):
        sub, args = match["sub"], match["args"]
        reason = None
        if sub == "push":
            reason = check_push(args, master_is_on_phase_branch)
        elif sub == "merge":
            reason = check_merge(args)
        elif sub in NEVER:
            reason = f"'git {sub}' is not allowed"
        elif sub == "pull" and "--ff-only" not in args:
            reason = "'git pull' can create a merge; use --ff-only"
        elif sub in ("switch", "checkout") and re.search(r"(?<!\S)master(?!\S)", args):
            # "git switch -c new-branch master" ends up on the new branch.
            goes_to_master = not re.search(r"\s-[cCbB]\s", args)
        elif sub in MAKES_COMMITS and (goes_to_master or branch == "master"):
            reason = f"'git {sub}' on master is not allowed; use a phase branch"
        if reason:
            return reason
    return None


def check_github_tool(name, tool_input):
    """Return the reason to block a GitHub connector tool, or None."""
    if "merge" in name.lower():
        return "merges go through plain Git, not the GitHub API"
    writes = ("push_files", "create_or_update_file", "delete_file")
    if name.endswith(writes) and not PUSHABLE.fullmatch(str(tool_input.get("branch"))):
        return "files may only be written to a phase or rescue branch"
    return None


def git_output(folder, *args):
    result = subprocess.run(
        ["git", *args], cwd=folder, capture_output=True, text=True, timeout=10
    )
    return result.stdout.strip()


def master_is_on_pushed_phase_branch(folder):
    """True if a phase or rescue branch on GitHub already has master's latest commit."""
    names = git_output(
        folder, "branch", "-r", "--contains", "master", "--format=%(refname:lstrip=3)"
    )
    return any(PUSHABLE.fullmatch(name) for name in names.splitlines())


def main():
    call = json.load(sys.stdin)
    name, tool_input = call["tool_name"], call["tool_input"]
    if name.startswith("mcp__"):
        reason = check_github_tool(name, tool_input)
    else:
        folder = call.get("cwd") or "."
        reason = check_command(
            tool_input.get("command") or "",
            git_output(folder, "branch", "--show-current"),
            master_is_on_pushed_phase_branch(folder),
        )
    if reason:
        print(f"Blocked by guard_master: {reason}.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
