# Phase 0 research

Checked on 27 December 2026.

## Short answer

1. **The core idea is not new.** At least two systems already turn a written policy into checks that run before an AI agent's tool calls. The closest, NOMOS, also keeps the source sentence with each rule, uses an independent checker and measures wrongly blocked requests.
2. **I found nobody publishing the exact report we plan.** That report shows, for every rule in a business policy, how it is enforced, whether the tests notice when its guardrail is broken, and which rules are not covered at all. This was a limited search, not proof that no one has done it.
3. **InsClaimBench cannot be used now.** I found no download, and it does not cover travel insurance.
4. **The Irish claims rules are clear and useful** for making our fictional policy realistic.

## Existing work

"Read" says how much I read. Numbers come from the papers and have not been reproduced by us.

| Work | Read | What it does | How RuleProof differs |
|---|---|---|---|
| [NOMOS](https://arxiv.org/abs/2610.11030) (Oct 2026) | Method, results and limits in part | Turns a policy into rules stored as data, each with its source sentence. Checks tool calls without a model. Reports violations of the encoded clauses falling from 66.3% to 2.6% (airline) and 30.8% to 6.9% (retail) | It covers tool calls, not reply text. The code is not released. I saw no broken-guardrail testing and no handler approval step |
| [ToolGuard](https://arxiv.org/abs/2507.16459) (Jul 2025) | Method in part | Turns policy documents into guard code, with source quotes, examples that follow and break each policy, and optional expert review. [Public package](https://pypi.org/project/toolguard/) | It generates code; we use rules as data. I saw no broken-guardrail testing |
| [PolicyGuard](https://arxiv.org/abs/2606.29225) (Jun 2026) | Method, main results and limits | A second model reads the conversation and checks each tool call that changes something. Four-out-of-four task success rose by 6 to 12 points on the airline test | Its enforcement is a model's judgement. It says spoken promises are not checked separately, which is our rule 10 |
| [VIGIL](https://arxiv.org/abs/2606.26524) (Jun 2026) | Design, evaluation and real-world study in part | Checks the whole sequence of an agent's actions against rules from skill files. 95.8% recall at 89.6% precision on 152 labelled runs | Broader and more formal than ours. It measures detection, not whether a team's tests would notice a broken rule |
| [SkillGuard](https://arxiv.org/abs/2606.03024) (Jun 2026) | Introduction, related work and abstract | Gives agent skills declared permissions. Attack success fell from 35.3% to 20.7% for one attack type and 36.7% to 18.0% for another | It is about permissions for skills, not business rules |
| [Mutation Testing for Multi-Agent Workflows](https://arxiv.org/abs/2611.09895) | Nearly all | Breaks agent workflows on purpose in 14 ways and counts how many breaks the tests catch. Ordinary test suites caught about half of permission faults | It breaks the workflow's structure (who may use which tool). We break business rules (limits, dates, approvals) |
| [Which Prompt Mutations Can an Agent Actually See?](https://neurips.cc/virtual/2026/172920) (NeurIPS 2026 workshop) | Abstract only | Measures rule coverage and breaks rules inside prompts | It tests the prompt text, not enforced guardrails |
| [One Policy, Four Interception Points](https://arxiv.org/abs/2611.40820) (Nov 2026) | Abstract and excerpts | Breaks an agent policy engine's code on purpose; 25% of the engine versions that loaded survived every test | It tests whether one engine behaves the same in four places, not each business rule |
| [guardscope](https://arxiv.org/abs/2611.15223) (Nov 2026) | Abstract only | Measures which agent actions a control actually sees | It covers paths, not policy rules |
| [Chock](https://github.com/open-coder-ai/chock) | README in part | Labels coding rules "enforced" or "advisory" for each coding agent | Closest to our enforcement labels, but for coding agents |

Breaking access-control rules to test them is also older than AI agents. Search results credit Martin and Xie (2007); I have not read that paper.

## What I suggest we change

**Keep the project, but change the claim.** Do not say "RuleProof turns policy into guardrails" as if that were the new part. Say:

> Existing tools turn policies into guardrails. RuleProof asks the next question: for each rule, how is it enforced, would our tests notice if it broke, and what is not covered?

This makes the rule report and Phase 4 matter more, and Phase 6 matter less. Specific suggestions:

1. **Account for every policy sentence.** NOMOS says a clause its compiler misses is "silently unenforced". Our report should list every sentence that sets a rule, including the `not_covered` ones.
2. **Check the reason, not just the decision.** In the Four Interception Points study, 97 of 217 dropped-argument faults were found only by comparing the recorded request. A test should fail if the right action is blocked for the wrong reason.
3. **Keep Phase 6 small.** ToolGuard and NOMOS already extract rules from policies. Ours should be a comparison against the approved rules, and should cite them.
4. **Explain harmless breaks.** Some broken versions behave exactly like the original. List them separately from real gaps in the tests.
5. **Keep approvals and reply checks.** Handler approval tied to an exact amount, and checks on what the agent says, are less covered in the work I read.

## Dataset: InsClaimBench

[Paper](https://arxiv.org/abs/2610.09671), October 2026.

| Question | Finding |
|---|---|
| Can it be downloaded? | I found no download link in the paper, and nothing on Hugging Face, GitHub or Zenodo |
| What is its licence? | Unknown. The paper's text is CC BY 4.0, but that does not license the data. The authors say the full rule list is proprietary and not released |
| Does it fit? | Poorly. It has 3,780 synthetic motor, property and health claims, and no travel. It tests claim decisions, not whether an agent follows rules while using tools |

**Suggestion:** drop it from Phase 8 unless the authors publish it.

## Irish rules on claims handling

The 2012 Consumer Protection Code was replaced on **24 March 2026**. Claims handling is now in Part 4 of [S.I. No. 81 of 2025](https://www.irishstatutebook.ie/eli/2025/si/81/made/en/html), Regulations 353 to 368. [S.I. No. 111 of 2026](https://www.irishstatutebook.ie/eli/2026/si/111/made/en/html) changed the definition of "working day"; the part of it I read did not change the claims regulations.

| Regulation | In plain words | Use in our fictional policy |
|---|---|---|
| 354 | Try to verify a claim before deciding it | Supports checking evidence first |
| 355(2)(d) | Offer to help the claimant, including pointing out terms that may benefit them | The agent should help, not only block |
| 355(2)(f) | Keep a record of all conversations about the claim | Supports the audit log |
| 355(2)(h) | Give updates within 10 working days of a development | Possible time limit |
| 355(2)(i) | Say as soon as more documents are needed | Matches `request_document` |
| 363 | An offer must be the best estimate of what the claimant is reasonably entitled to | The agent must not make low offers |
| 364(1) | Give the outcome within 5 working days of the decision, with reasons if declined and any appeal route | A handler's rejection needs a reason |
| 364(2) | Before an offer: the event is proven or accepted, documents are in, and entitlement is established | Supports rule 10, no early promises |
| 365 | Allow at least 10 working days to accept or reject an offer | Possible time limit |
| 366 | Pay within 10 working days of acceptance | Possible time limit |

I read the claims regulations, not the whole instrument or the separate Standards for Business. This is background for a fictional policy. It is not legal advice, and we make no claim of compliance.

## Limits of this research

- Several papers were read in part, as the table shows. "I saw no" means it was not in the parts I read or in a keyword search of the text.
- Most of these papers are recent preprints and may not be peer reviewed.
- I ran seven web searches. A similar tool could exist under different words.
