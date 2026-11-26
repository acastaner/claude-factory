---
name: rework
description: Send a software-factory job back to its builder with the owner's note, then carry on the review loop. For any job not yet merged.
argument-hint: "<job-id> <note>"
disable-model-invocation: true
---

# /factory:rework

Read `${CLAUDE_SKILL_DIR}/../../orchestrator/loop.md` before anything else: it holds the loop, the steps cited below by number, the files and the rules. `${FACTORY_ORCHESTRATOR}` there means `${CLAUDE_SKILL_DIR}/../../orchestrator`. Then read `.claude/factory.md`, the config.

Arguments: $ARGUMENTS. The first word is the job id, the rest is the note. No note: ask for it.

For a job not yet merged. In `main` mode, `git checkout feature/<id>`. Round N+1 = `round` + 1:
create `round-<N+1>/`, write the note verbatim to `round-<N+1>/rework.md`, move a stale
decision.md into `round-<N>/`, set `reworks=0`, `reason=null`, stage `build`. Resume the builder
as in step 8, pointing it at rework.md, then review round N+1 (step 6) and carry on with the loop.
