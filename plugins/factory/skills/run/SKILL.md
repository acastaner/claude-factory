---
name: run
description: Software-factory run over many items. Works through a parent issue's open sub-issues (#<parent>) or the backlog (no argument) one job at a time, merging each on APPROVE. Asks at the start whether the run is attended or unattended.
argument-hint: "[--attended | --unattended] [--gate=ticket | --gate=spec] [#<parent-issue>]"
disable-model-invocation: true
---

# /factory:run

Read `${CLAUDE_SKILL_DIR}/../../orchestrator/loop.md` before anything else: it holds the loop, the
steps cited below by number, the files and the rules. `${FACTORY_ORCHESTRATOR}` there means
`${CLAUDE_SKILL_DIR}/../../orchestrator`. Then read `.claude/factory.md`, the config.

Arguments: `$ARGUMENTS`. `#<parent>` → tickets; no issue → backlog. The mode comes from
`--attended` / `--unattended`, else from the question in loop.md → "Mode", asked once for the
whole run after preflight, naming the source and how many items are takeable now. Tickets with
a Gate: the same call asks how to gate them, unless `--gate=` is given or a spec job for this
parent is being resumed (spec-runs.md → "Choosing the gate").

- **Unattended**: the run never waits for the operator and never asks them anything after the
  start. Anything that would need an answer becomes a `needs-human` job. It never deploys, tags
  or releases, and pushes only when Push is `after-merge`.
- **Attended**: the same loop, but each job's brief is checked with the operator: write it as
  step 3u does, then ask only the questions it leaves open (a grilling for a backlog line without
  decision sources), and record the answers in brief.md. An escalation stops the run and tells
  them.

## The run

1. **Preflight** (step 1). Tickets: the parent exists
   (`gh issue view <parent> --json number,title,body,state`). After the questions, a `spec` run
   opens or resumes its spec job (spec-runs.md → "The spec job").
2. **Next item.** Stop (step 6 below) when this run has opened Max run jobs jobs, not counting
   a spec job. In `session`
   mode on a session branch (loop.md, step 1) the session owns one branch, so the run takes one
   item and stops.
   - **Tickets.** List the parent's open sub-issues and, for each in ascending number, its open
     blockers:

     ```bash
     gh api repos/{owner}/{repo}/issues/<parent>/sub_issues --paginate --jq '.[] | select(.state=="open") | .number'
     gh api repos/{owner}/{repo}/issues/<N>/dependencies/blocked_by --jq '[.[] | select(.state=="open") | .number]'
     ```

     Take the lowest-numbered ticket with no open blocker, the `ready-for-agent` label, and no job
     whose `source` is `run <parent>: #<N>` at any stage but `merged`. In a `spec` run a blocker
     with an `integrated` job in this spec does not count as open. Lowest first is dependency
     order: `to-tickets` publishes blockers first. None open (`spec`: none without an
     `integrated` job): the run is complete; a `spec` run then runs its Spec gate (spec-runs.md).
     Open ones but none takeable: stop, naming each one's open blockers.
   - **Backlog.** The first `- [ ]` line of `factory/backlog.md` that is no job's `source` and
     does not depend on a `needs-human` job (needs its code or its decision; when unsure, it
     does). A line ending in `(owner)` is never started unattended: in an unattended run, stop there. None left: the
     run is complete.
3. **Open the job** (step 2). Tickets: feature `#<N>`, `source` = `run <parent>: #<N>`; in a
   `spec` run also `target=spec/<spec-id>`, `gateScope=narrow`. Backlog:
   the line's text, `source` = `backlog: <line text>`.
4. **Brief.** Step 3u (attended: then the check with the operator above). Then steps 4 to 10
   and Merge (`spec` run: Merge into a spec branch).
5. **Escalations.** Attended: stop the run. Unattended: the escalation choice made at the start:
   - `stop`: after step 10, take no further item, not even an independent one.
   - `skip`: leave the job in `needs-human` and go back to item selection; items that depend on
     it are skipped.
6. **Between jobs** carry nothing but the board: the next job reads its own files. Back to 2.

## Report

Whether tickets were gated per ticket or per spec. Every job this run opened, in order: the
ticket or backlog line, the branch, the merge hash and what the gate covered (narrow or full), or
the reason it stopped, and the open questions answered for the owner (brief.md → Decided for
the owner). A `spec` run then gives the spec branch: merged into `<main>` with its
hash and full gate, or still `integrating` with the tickets in it and what is left; a job that merged only docs reads "docs only,
nothing built". Then what is left: open tickets with their blockers, or unchecked backlog lines.
A run that stopped at Max run jobs, or on an escalation, ends with **the hand-over**: the exact
command line for the owner to type in a new session (`/factory:run` starts only when a person
types it; an agent cannot invoke it), and every remaining ticket the config's Before build will
park (a new screen with no picked prototype, an owner fact), so the owner settles it before the
next run. Then **which merged jobs change UI**, each with its `shots/` folder: screenshots use fixtures, so
the owner checks them against real data. Then whether anything was pushed. Resume after a stop
with `/factory:approve` or `/factory:rework` on the stopped job, then `/factory:run` again.
