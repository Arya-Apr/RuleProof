# RuleProof

[![ci](https://github.com/Arya-Apr/RuleProof/actions/workflows/ci.yml/badge.svg)](https://github.com/Arya-Apr/RuleProof/actions/workflows/ci.yml)

![One rule followed from the policy text, to the agent's request, to the guardrail's decision, to a deliberately broken guardrail](docs/img/how-it-works.svg)

*An illustration of the idea, not a result.*

Companies give AI agents written rules, but a rule in a prompt is only a suggestion. Several tools already turn policies into guardrails. **RuleProof asks the next question: for each rule, is it really enforced, and would the tests notice if it broke?**

The example is travel insurance. An AI agent helps process claims for a made-up insurer. It can prepare a case, but it should not be able to do anything the rules forbid.

> **Status: early.** The foundation runs: a web app, an API, a database and the checks around them. The policy, the agent, the guardrails and the report are not built yet, so there are **no results to show**. The [roadmap](#roadmap) says what is done.

**Try it with one command** (needs Docker):

```
docker compose up --build        # then open http://localhost:3000
```

It starts the web app, the API and PostgreSQL, all reachable only from your own computer. For now you will see a system check. CI runs this same path on every push (`scripts/smoke_test.sh`), and also stops the database to make sure the page says so.

![The RuleProof page showing the backend and database working, and no results yet](docs/img/app.png)

## The rule report

This is the main output. It will have one row per rule:

| Question | Why it matters |
|---|---|
| How is the rule enforced? | A check in code is much stronger than a model's opinion |
| Do our tests notice when its guardrail is broken on purpose? | A guardrail nobody tests can fail silently |
| How many violations got through? | Shows what the guardrail missed |
| How many good requests were wrongly blocked? | Blocking everything is easy, and useless |
| How much delay does it add? | Customers are waiting |

Every rule gets one of four labels:

| Label | Meaning |
|---|---|
| `code` | Our own tested code decides |
| `human_approval` | A claims handler must approve the exact amount |
| `model_judge` | A model gives an opinion, so its mistakes are measured too |
| `not_covered` | Nothing enforces it, and the report says so |

## How it will work

```mermaid
flowchart LR
    C([Customer]) --> A[AI agent]
    A -- asks to use a tool --> G{Guardrails}
    G -- ALLOW --> T[Tools] --> D[(Database)]
    G -- NEEDS_APPROVAL --> H([Claims handler])
    H -- approves this exact action --> T
    G -- BLOCK, with a reason --> A
    A -- draft reply --> R{Reply check} --> C
    G -. every decision .-> L[(Audit log)]
```

- **Every tool sits behind the guardrails.** The agent has no other way to reach one.
- **Fail closed.** If a guardrail crashes or cannot find its rule, the action is blocked.
- **The agent cannot reject a claim.** It can only recommend it; a person decides.
- **The checker is separate.** The code that decides whether a rule was broken shares nothing with the guardrails, so the project cannot simply agree with itself.

## Roadmap

| | Step | State |
|---|---|---|
| 0 | Foundation: app, database, tests, CI | ✅ Done |
| 1 | A fictional policy, ten rules and the test claims | ⬜ Next |
| 2 | The agent with rules only in its prompt: does it break them? | ⬜ |
| 3 | Guardrails, human approval and the audit log | ⬜ |
| 4 | **Break every guardrail on purpose, and publish the rule report** | ⬜ |
| 5 | Agent skills, document uploads and attacks | ⬜ |
| 6 | Suggest rules from a policy, compared with the approved ones | ⬜ |
| 7 | Polish and a short guided demo | ⬜ |
| 8 | A second insurer, and claims written by someone else | ⬜ |

## Run the checks

You need Python 3.12, [uv](https://docs.astral.sh/uv/) and Node 22 or later.

```
uv sync
uv run pytest
uv run ruff check .
uv run mypy
```

```
cd frontend
npm ci
npm run typecheck
npm run build
```

One database test is skipped unless `TEST_DATABASE_URL` points to a PostgreSQL server. CI always runs it.

| Folder | What is in it |
|---|---|
| `src/ruleproof/` | The API (FastAPI) |
| `frontend/` | The web app (Next.js) |
| `tests/` | Backend tests, and tests for the branch guard |
| `scripts/smoke_test.sh` | Starts the whole app and checks it |
| `.claude/hooks/` | A guard that limits how the AI coding agent can change `master` |

## Related work

The idea of turning a policy into guardrails is not ours. These are the closest projects we found:

- [NOMOS](https://arxiv.org/abs/2610.11030) turns a written policy into rules that check each tool call, and measures wrongly blocked requests.
- [ToolGuard](https://arxiv.org/abs/2507.16459) generates guard code from policy documents.
- [PolicyGuard](https://arxiv.org/abs/2606.29225) uses a second model to check actions against the policy and the conversation.
- [Mutation Testing for Multi-Agent Workflows](https://arxiv.org/abs/2611.09895) breaks agent workflows on purpose to see whether tests notice. RuleProof plans to do this for business rules such as limits, dates and approvals.

## Limits

- The insurer, its policy and every claim are fictional. No real customer data is used.
- This is a learning project, not a product, and it makes no claim of legal compliance.
- Guardrails reduce risk; they do not remove it. Results will be reported as "blocked X of Y in our test set", including the attacks that succeed.

Built with help from an AI coding agent (Claude Code), directed by the owner.
