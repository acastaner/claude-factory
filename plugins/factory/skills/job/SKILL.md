---
name: job
description: Run one feature through the software factory, attended or unattended (asked at the start). Grill it with the owner or brief it from the docs, then spec, build, parallel reviews, the gate and an approver, then merge to the default branch or park it for a human.
argument-hint: "[--attended | --unattended] <feature in your words> | #<issue>"
disable-model-invocation: true
---

# /factory:job

Read `${CLAUDE_SKILL_DIR}/../../orchestrator/loop.md` before anything else: it holds the loop, the steps cited below by number, the files and the rules. `${FACTORY_ORCHESTRATOR}` there means `${CLAUDE_SKILL_DIR}/../../orchestrator`. Then read `.claude/factory.md`, the config.

Feature: $ARGUMENTS. Empty: ask the owner for one and stop.

1. Preflight (step 1).
2. Mode (loop.md → "Mode"): from the arguments, else ask.
3. Open the job (step 2) with `source` = `job: <feature>` (or `job: #<N>`) and `mode`.
4. Attended: grill (step 3). Unattended: brief without grilling (step 3u).
5. Steps 4 to 10, then Merge on APPROVE. Unattended: report as `/factory:run` does.
