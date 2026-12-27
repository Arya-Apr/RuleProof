# Decisions

Newest last. "Owner" means the owner decided; "agent" means the AI agent decided a small matter.

| # | Date | By | Decision | Alternatives | Why |
|---|---|---|---|---|---|
| 1 | 2026-12-27 | Owner | Public repository, `Arya-Apr/RuleProof` | Private | Free GitHub accounts cannot protect branches in private repositories |
| 2 | 2026-12-27 | Owner | The agent works through the owner's GitHub account, with a local hook | A separate bot account | Simpler for one developer. It leaves the merge gap described below |
| 3 | 2026-12-27 | Owner | `master` requires pull requests and CI checks, but not approvals | Require approvals | The owner cannot approve pull requests opened from their own account |
| 4 | 2026-12-27 | Owner | Plain Git over HTTPS, no GitHub CLI | `gh`, SSH | Owner's preference. The owner opens each pull request from a link |
| 5 | 2026-12-27 | Owner | The detailed plan stays private and out of Git | Commit it | Owner's preference. Changes to it are summarised here instead |
| 6 | 2026-12-27 | Owner | Commits use a GitHub no-reply address, and messages contain no email | Personal address | Public commits show the address to everyone |
| 7 | 2026-12-27 | Owner | The checker also reads the conversation transcript | Database state only | Accusing a customer or promising a payout happens in text and leaves no trace in the database |
| 8 | 2026-12-27 | Owner | The owner labels a sample of replies without first seeing the checker's answer | Trust the checker | Gives an honest measure of how often the checker is wrong |
| 9 | 2026-12-27 | Owner | Broken-guardrail tests replay fixed tool calls | Run the live model each time | Ten rules, five breaks and 30 cases would be 1,500 agent runs per repeat. Replay tests the guardrails, not the agent, and the report must say so |
| 10 | 2026-12-27 | Owner | Show counts for single rules, not percentages | Percentages | With about one rule-breaking case per rule, a percentage would look more certain than it is |
| 11 | 2026-12-27 | Owner | Held-out claims stay outside the repository until Phase 8 | A folder in the repository | The agent could read them by accident |
| 12 | 2026-12-27 | Owner | Phase 2 starts with `qwen3:8b` on the owner's computer | A paid model | Free. A paid model needs an estimate and a yes |
| 13 | 2026-12-27 | Owner | Stop for review after the research, before building the skeleton | Continue if there is no conflict | The research could change the project |
| 14 | 2026-12-27 | Agent | The hook allows only named phase and rescue branches to be pushed | Block a list of bad commands | A short list of allowed pushes is harder to get around than a long list of forbidden ones |
| 15 | 2026-12-27 | Agent | The hook is written in Python with no dependencies | Bash, Node | It works in both shells on Windows and matches the project's language |
| 16 | 2026-12-27 | Agent | Text files use LF line endings (`.gitattributes`) | Windows defaults | Later phases hash skill files, and line endings would change the hash |

## The merge gap

GitHub sees the owner and the AI agent as the same person, because the agent uses the owner's saved login. Branch protection can stop direct pushes to `master`, but it cannot stop the agent merging a pull request.

What reduces the risk:
- a standing rule that the agent never merges
- the hook, which blocks the ordinary ways to push or merge from a command line
- the owner checking the merge history on GitHub

What remains: the hook reads command text, so a command hidden in a script could pass, and it cannot see website clicks. A separate bot account plus a required approval from the owner would close the gap. This will also go in the threat model.
