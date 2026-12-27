# Log

Append only. Oldest first. Times are UTC.

## 2026-12-27 00:43 | Phase 0.1 | First commit
Did:       Installed `gitleaks` 8.30.1. Made the first commit with the README and `.gitignore`, and pushed it to `master` with the owner's approval. This was the only direct push to `master` allowed.
Commands:  `git push -u origin master`
Result:    `* [new branch] master -> master`. Secret scan: no leaks found. SSH was refused, so the remote uses HTTPS. The GitHub CLI was also installed, then dropped at the owner's request.
Commit:    151e18b
Next:      Protect `master` and add the hook.

## 2026-12-27 00:45 | Phase 0.3 | Hook that protects master
Did:       Read the current Claude Code hook documentation. Wrote the hook, its settings and its tests.
Commands:  `python -m unittest discover -s tests`; then `git push --dry-run origin master` in Bash and in PowerShell
Result:    `Ran 8 tests ... OK`. Both real attempts were stopped: "Blocked by guard_master: only 'git push [-u] origin <phase-N-name or rescue/name>' is allowed."
Commit:    1776f37
Next:      Research.

## 2026-12-27 00:46 | Phase 0.5 | The hook blocked a harmless command
Did:       Ran a read-only search of several sites in one command.
Result:    Blocked: "changing GitHub through its API is not allowed". The command only read GitHub, but it also sent form data to another site. Ran the searches separately. The hook was not changed.
Commit:    none
Next:      Recorded as issue 5.

## 2026-12-27 00:47 | Phase 0.5 | Research written
Did:       Read the five listed papers in part or nearly in full, found five more related projects, looked for the InsClaimBench data, and read the Irish claims regulations. `docs/RESEARCH.md` says how much of each was read.
Result:    Turning policies into guardrails is not new. No published report like ours was found. InsClaimBench has no public download that we could find.
Commit:    0b8e409
Next:      Stop for the owner's review before building the skeleton.
