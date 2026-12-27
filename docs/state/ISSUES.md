# Issues and open questions

## Open

| # | Found | Issue | Next step |
|---|---|---|---|
| 1 | 2026-12-27 | `master` is not protected on GitHub yet | Owner adds the ruleset. CI checks are added to it once CI exists |
| 2 | 2026-12-27 | The agent could technically merge through the owner's account | Accepted for now; see "The merge gap" in `DECISIONS.md` |
| 3 | 2026-12-27 | Turning policies into guardrails is not new (NOMOS, ToolGuard) | Owner decides on the change of focus suggested in `docs/RESEARCH.md` |
| 4 | 2026-12-27 | InsClaimBench has no public download that we could find | Owner decides whether to drop it from Phase 8 |
| 5 | 2026-12-27 | The hook sometimes blocks harmless commands. It stopped a read-only search because one command both read the GitHub API and sent form data to another site. It also stops commands whose text only quotes a blocked command | Keep it strict; run such commands separately and write files with the file tool |
| 6 | 2026-12-27 | Docker Desktop is installed but was not running | Start it before the skeleton is built |

## Resolved

| # | Found | Issue | Outcome |
|---|---|---|---|
| R1 | 2026-12-27 | SSH to GitHub was refused because no key is registered on the account | Switched to HTTPS, which works |
