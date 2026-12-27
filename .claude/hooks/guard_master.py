"""Claude Code hook: stop the AI agent pushing to, committing on or merging into master.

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

# The only things the agent may push: phase branches, phase tags, rescue branches.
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

NEVER = {"merge", "send-pack", "http-push", "subtree"}
MAKES_COMMITS = {"commit", "cherry-pick", "revert", "rebase", "am"}


def check_push(args):
    """Allow only: git push [-u] origin <phase or rescue ref> ..."""
    args = re.sub(r"\s\d?>.*", "", args)  # drop output redirection
    words = [w.strip("\"'") for w in args.split()]
    words = [w for w in words if w not in ("-u", "--set-upstream")]
    if len(words) >= 2 and words[0] == "origin":
        if all(PUSHABLE.fullmatch(w) for w in words[1:]):
            return None
    return "only 'git push [-u] origin <phase-N-name or rescue/name>' is allowed"


def check_command(command, branch):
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
        if sub == "push":
            reason = check_push(args)
            if reason:
                return reason
        if sub in NEVER:
            return f"'git {sub}' is not allowed; only the owner merges"
        if sub == "pull" and "--ff-only" not in args:
            return "'git pull' can create a merge; use --ff-only"
        if sub in ("switch", "checkout") and re.search(r"(?<!\S)master(?!\S)", args):
            # "git switch -c new-branch master" ends up on the new branch.
            goes_to_master = not re.search(r"\s-[cCbB]\s", args)
        if sub in MAKES_COMMITS and (goes_to_master or branch == "master"):
            return f"'git {sub}' on master is not allowed; use a phase branch"
    return None


def check_github_tool(name, tool_input):
    """Return the reason to block a GitHub connector tool, or None."""
    if "merge" in name.lower():
        return "only the owner merges"
    writes = ("push_files", "create_or_update_file", "delete_file")
    if name.endswith(writes) and not PUSHABLE.fullmatch(str(tool_input.get("branch"))):
        return "files may only be written to a phase or rescue branch"
    return None


def current_branch(folder):
    result = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=folder, capture_output=True, text=True, timeout=10,
    )
    return result.stdout.strip()


def main():
    call = json.load(sys.stdin)
    name, tool_input = call["tool_name"], call["tool_input"]
    if name.startswith("mcp__"):
        reason = check_github_tool(name, tool_input)
    else:
        command = tool_input.get("command") or ""
        reason = check_command(command, current_branch(call.get("cwd") or "."))
    if reason:
        print(f"Blocked by guard_master: {reason}.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
