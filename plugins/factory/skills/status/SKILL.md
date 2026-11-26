---
name: status
description: Show the software factory's board, every job with its stage, round, review chips and gate, plus what waits on the owner.
disable-model-invocation: true
---

# /factory:status

Run `python3 ${CLAUDE_SKILL_DIR}/../../orchestrator/board.py --show` from the repo root and show
its table as is. Then list each `needs-human` job with its `reason` and the two commands that move
it on (`/factory:approve <id>`, `/factory:rework <id> <note>`), and the backlog's unchecked
lines (`grep -n '^- \[ \]' factory/backlog.md`). For each `integrating` spec job, its branch and
its `integrated` tickets: they reach the default branch when `/factory:run #<parent>` gates the
spec branch. Change nothing.
