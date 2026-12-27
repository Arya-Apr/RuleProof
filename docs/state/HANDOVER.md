# Handover

For anyone, human or AI, taking over with no other context.

## What this is
RuleProof takes a written policy, enforces it with guardrails around an AI agent, and reports for each rule how it is enforced, whether the tests notice when its guardrail is broken, how many violations got through, how many good requests were wrongly blocked, and the delay added. The example is travel insurance claims for a fictional insurer, with synthetic data only.

## Current state
Phase 0, foundation and research. **There is no application yet.**

| Part | State |
|---|---|
| Hook that keeps the agent off `master` | Finished and tested |
| Research | Written; waiting for the owner's review |
| State files and `CLAUDE.md` | Finished |
| Protection for `master` on GitHub | Not set up; the owner must do it |
| Project skeleton, Docker Compose, CI | Not started |
| Threat model | Not started |

## Set up from nothing
1. Install Git, Python 3.12 and `gitleaks`.
2. `git clone https://github.com/Arya-Apr/RuleProof.git`
3. Set `git config user.email` to the owner's GitHub no-reply address.
4. Ask the owner for the private plan, `RULEPROOF_INSTRUCTIONS.md`. It is not in Git.

## Test
`python -m unittest discover -s tests` should report 8 tests and `OK`.

## Where things are
| Path | What it is |
|---|---|
| `.claude/hooks/guard_master.py` | The hook. Settings are in `.claude/settings.json` |
| `tests/test_guard_master.py` | Its tests |
| `docs/RESEARCH.md` | Related work, dataset and Irish claims rules |
| `docs/state/` | Checkpoint, log, decisions, issues and this file |

## Do not undo without asking
Everything marked "Owner" in `DECISIONS.md`. Above all: the agent never merges, the plan stays private, and held-out claims stay outside the repository until Phase 8.

## Next step
The owner reviews `docs/RESEARCH.md` and decides whether to accept the suggested change of focus. Only then build the skeleton.
