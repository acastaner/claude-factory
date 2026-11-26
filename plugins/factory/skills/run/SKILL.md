---
name: run
description: Unattended software-factory run. Works through a parent issue's open sub-issues (#<parent>) or the backlog (no argument) one job at a time, merging each on APPROVE, without asking the owner anything. Only when the config sets Unattended to on.
argument-hint: "[#<parent-issue>]"
disable-model-invocation: true
---

# /factory:run

Read `${CLAUDE_SKILL_DIR}/../../orchestrator/loop.md` before anything else: it holds the loop, the
steps cited below by number, the files and the rules. `${FACTORY_ORCHESTRATOR}` there means
`${CLAUDE_SKILL_DIR}/../../orchestrator`. Then read `.claude/factory.md`, the config.

**Opt-in.** The config's Knobs say `Unattended: on`, or stop: tell the owner to set it and that
`/factory:job` and `/factory:next` run the same loop attended.

**Unattended** means: the owner's command starts the run; the run never waits for them and never
asks them anything. Anything that would need an answer becomes a `needs-human` job instead. It
never deploys, tags or releases, and pushes only when Push is `after-merge`.

Source: `$ARGUMENTS`. `#<parent>` → tickets. Empty → backlog.

## The run

1. **Preflight** (step 1). Tickets: the parent exists
   (`gh issue view <parent> --json number,title,body,state`).
2. **Next item.** Stop (step 6 below) when this run has opened Max run jobs jobs.
   - **Tickets.** List the parent's open sub-issues and, for each in ascending number, its open
     blockers:

     ```bash
     gh api repos/{owner}/{repo}/issues/<parent>/sub_issues --paginate --jq '.[] | select(.state=="open") | .number'
     gh api repos/{owner}/{repo}/issues/<N>/dependencies/blocked_by --jq '[.[] | select(.state=="open") | .number]'
     ```

     Take the lowest-numbered ticket with no open blocker, the `ready-for-agent` label, and no job
     whose `source` is `run <parent>: #<N>` at any stage but `merged`. Lowest first is dependency
     order: `to-tickets` publishes blockers first. None open: the run is complete. Open ones but
     none takeable: stop, naming each one's open blockers.
   - **Backlog.** The first `- [ ]` line of `factory/backlog.md` that is no job's `source` and
     does not depend on a `needs-human` job (needs its code or its decision; when unsure, it
     does). A line ending in `(owner)` is never started unattended: stop there. None left: the
     run is complete.
3. **Open the job** (step 2). Tickets: feature `#<N>`, `source` = `run <parent>: #<N>`. Backlog:
   the line's text, `source` = `backlog: <line text>`.
4. **Brief without grilling.** Write `brief.md`, then go on with steps 4 to 10 and Merge.
   - **Tickets.** `# <ticket title>`, `Issue: #<N>`, `Parent spec: #<parent>`, then: "Unattended
     run of #<parent>: no grilling. The ticket's What to build and Acceptance criteria are the
     request. Read the parent's body with `gh issue view <parent> --json body`: its
     Implementation Decisions are binding and its Testing Decisions are the agreed test seams."
     Then the ticket's body, verbatim.
   - **Backlog.** Config Decision sources is `none`: the item needs a grilling; set the job to
     `needs-human` with reason "needs grilling" and handle it as an escalation (step 5 below).
     Otherwise write the brief from those sources: the line in the owner's words, then each
     decision the feature needs with its answer and the source line that settles it, the test
     seams (existing ones first), out of scope. A question none of them answers: `needs-human`,
     with the question as the reason.
   - Both: end the brief with "A decision this brief does not settle goes under Open questions
     in spec.md; the approver escalates on it. Never guess. Glossary and ADR edits need the
     owner: list them as open questions, never make them."
5. **Escalations.** Config `Unattended on escalation`:
   - `stop`: after step 10, take no further item, not even an independent one.
   - `skip`: leave the job in `needs-human` and go back to item selection; items that depend on
     it are skipped.
6. **Between jobs** carry nothing but the board: the next job reads its own files. Back to 2.

## Report

Every job this run opened, in order: the ticket or backlog line, the branch, the merge hash and
what the gate covered, or the reason it stopped; a job that merged only docs reads "docs only,
nothing built". Then what is left: open tickets with their blockers, or unchecked backlog lines.
Then **which merged jobs change UI**, each with its `shots/` folder: screenshots use fixtures, so
the owner checks them against real data. Then whether anything was pushed. Resume after a stop
with `/factory:approve` or `/factory:rework` on the stopped job, then `/factory:run` again.
