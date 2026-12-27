# RuleProof: rules for AI agents working here

RuleProof takes a written policy, enforces it with guardrails around an AI agent, and reports rule by rule what is really enforced and what is not. The example is travel insurance claims for a fictional insurer, using synthetic data only.

**Start here:** read `docs/state/CHECKPOINT.md`, then `HANDOVER.md`, `ISSUES.md` and the last five entries of `LOG.md` in the same folder. Compare them with `git status` and `git fetch`. If the files and the code disagree, trust the code, tell the owner and correct the files.

The owner's detailed plan is `RULEPROOF_INSTRUCTIONS.md`. It is private, stays on the owner's computer and is ignored by Git. If it is present, read it in full. Never commit it, and never copy sections of it into other files. If it is missing, ask the owner.

## Git
- Never commit to, push to or merge into `master`. Never merge by any method, including the GitHub API or website, and never turn on auto-merge. Only the owner merges.
- Work on one branch per phase, such as `phase-0-foundation`, created from an up-to-date `master`.
- Make small commits and push after each one. Scan for secrets with `gitleaks` before each push.
- Use plain Git over HTTPS, not the GitHub CLI.
- Use the owner's GitHub no-reply address, already set in this clone's Git settings. A fresh clone needs it set again. Put no email address in commit messages.
- Never force-push, rewrite pushed history, delete a branch, or run `git reset --hard` or `git clean` without asking.
- `.claude/hooks/guard_master.py` blocks pushes and merges to `master`. Do not weaken or work around it.
- At the end of a phase, give the owner a pull request link and text, then stop. Silence or "looks good" is not permission to merge or to start the next phase.

## Honesty
- Every number comes from a committed results file and states its sample size. For a single rule, use counts such as "3 of 5 runs".
- Never weaken a test, delete a case or change a threshold to improve a result.
- Say "blocked X of Y attacks in our test set", never "secure" or "compliant".

## Ask first
- Before using any paid model: give the number of calls and the estimated cost, and wait for a yes.
- Before changing scope, cost or the security design.
- Do not ask to see the held-out claims before Phase 8.
