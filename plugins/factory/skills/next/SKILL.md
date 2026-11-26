---
name: next
description: Take the first unchecked item of factory/backlog.md and run it through the software factory, attended or unattended (asked at the start).
argument-hint: "[--attended | --unattended]"
disable-model-invocation: true
---

# /factory:next

Read `${CLAUDE_SKILL_DIR}/../../orchestrator/loop.md` before anything else: it holds the loop, the steps cited below by number, the files and the rules. `${FACTORY_ORCHESTRATOR}` there means `${CLAUDE_SKILL_DIR}/../../orchestrator`. Then read `.claude/factory.md`, the config.

Read `factory/backlog.md`. Take the first `- [ ]` line whose text is no job's `source` on the
board (`python3 ${CLAUDE_SKILL_DIR}/../../orchestrator/board.py --show`, or read the JSON).
None left: say so and stop. Otherwise run it as `/factory:job` does (mode question included), with
the line's text as the feature and `source` = `backlog: <line text>`. A line ending in `(owner)`
runs attended only: if the operator picks unattended, say so and stop.
