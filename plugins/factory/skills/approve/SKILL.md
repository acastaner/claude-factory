---
name: approve
description: Merge a software-factory job that is waiting in needs-human. The owner typing it is the approval the approver withheld; the gate rule still holds.
argument-hint: "<job-id>"
disable-model-invocation: true
---

# /factory:approve

Read `${CLAUDE_SKILL_DIR}/../../orchestrator/loop.md` before anything else: it holds the loop, the steps cited below by number, the files and the rules. `${FACTORY_ORCHESTRATOR}` there means `${CLAUDE_SKILL_DIR}/../../orchestrator`. Then read `.claude/factory.md`, the config.

Job: $ARGUMENTS. Only for a job in `needs-human`; otherwise say its stage and stop.

1. Mergeability: the job's branch exists and its checkout is clean.
2. With a Gate: unless HEAD already passed it at the job's `gateScope` (the rule of the merge
   below), run the gate at that scope (step 9's run and flake rule, without the approver). A
   failed gate stops here: report it, no merge.
3. Append to decision.md: `Approved by the owner with /factory:approve on <date>.`; set
   `approvedBy=owner` on the board.
4. Merge by the job's kind: target `<main>`: Merge; target a spec branch: Merge into a spec
   branch (spec-runs.md); a spec job (`source` `run <parent>: spec`): Spec merge (spec-runs.md). All steps.
