# Factory config

This file tells the factory plugin how this repository works. The orchestrator and every factory
agent read it before they act. Each `##` section is read by name, so keep the headings. Write
`none` in a section that does not apply; never delete one.

## Project

<One paragraph: what this repo is, who uses it, and the stack. The agents start here.>

## Knobs

- Default branch: <detected by init, e.g. main or master>
- Checkout: main
  <!-- main: the builder works in the main checkout on `feature/<id>`; one job at a time.
       worktree: each job gets `.worktrees/<id>` on `feature/<id>` (add `.worktrees/` to
       .gitignore); the main checkout stays on the default branch. A worktree has no untracked
       files, so pick it only if agents need nothing that is untracked.
       session: each job runs in a session that already sits in its own checkout on its own
       branch (a Claude Code worktree, one session per ticket); the job uses that branch as it
       is, keeps its files in that checkout's `factory/`, and stops at "ready to merge": whoever
       owns the main checkout merges. A session on the default branch runs as `main`. -->
- Job records: ignore
  <!-- ignore: `factory/board.json` and `factory/jobs/` are git-ignored; the GitHub issue and the
       merge commit are the durable record.
       commit: the job folder and the board are committed on the default branch after the merge. -->
- Reviewers: security, ux, ui, code
- Max rework: 2
- Push: ask
  <!-- ask: ask the owner after each merge (in an unattended run: no push).
       after-merge: push the default branch, and the gate record when there is one, after each
       merge. never: the owner pushes. -->
- Unattended on escalation: stop
  <!-- The default offered when an operator picks an unattended run (the mode itself is asked
       every run, never set here). stop: a job that needs a human stops the run. skip: the run
       takes the next item that does not depend on it. -->
- Run gate: ticket
  <!-- The default offered when a `/factory:run #<parent>` asks how to gate its tickets (asked
       every such run when a Gate is set). ticket: the full gate on every ticket, each merged
       into the default branch. spec: a narrow gate per ticket on a spec branch, then the full
       gate once on that branch before it merges. -->
- Max run jobs: 12
- CPU cap: `systemd-run --user --scope --quiet --collect -p CPUQuota=$(( $(nproc) * 50 ))% -p CPUWeight=20 --`
  <!-- The prefix for every build or test command the factory runs that does not cap itself:
       half the cores at most, at a low CPU weight, so the owner's desktop stays usable. Tune
       the quota here; never remove the cap. -->
- Gate cap: half
  <!-- half: the full gate's Run caps itself or runs under the CPU cap prefix. none: the factory adds
       no cap to the full gate's Run, for a suite that times out under one; the script decides
       what to cap inside (e.g. the UI suite uncapped, memory-heavy suites capped). Run it when
       the owner is not using the host. Narrow and Verify narrowly stay capped either way. -->

## Docs

<The documents agents read before they work, each with a word on when: mission, architecture,
glossary, ADR folder, design system, coding standards. Paths only.>

## Decision sources

<For an unattended run of a backlog item, the documents that answer design questions without the
owner (decision logs, ADRs, the current behaviour of some part of the app). `none` means every
backlog item needs a grilling, so an unattended run takes tickets only. A config may also run a
challenge and a judge over the decisions: an unattended run then settles every `high` ruling
itself (loop.md, step 4a).>

## Verify narrowly

<The commands the builder runs to test what it touched, per area: a suite, a project, a filter.
Not the whole gate.>

- AC check: <optional command, run in the job's checkout before review, that exits non-zero
  when an acceptance criterion in the job's spec.md has no test naming it; `<job>` in it is
  replaced by the job folder's absolute path; or `none`>

## Gate

<The clean-room check that every merged tree must pass, or `none`.>

- Run: <command, run from the job's checkout, e.g. `./tools/local-ci/run.sh`. It must cap its
  own CPU (`GATE_CPUS`, see the clean-room gate runbook §1.12) or start with the CPU cap prefix>
- Already gated: <command that exits 0 when HEAD already carries a pass record, or `none`: then
  the factory trusts its own gate.md for the exact commit it ran on>
- Verdict file: <path the run writes its summary to, or `none`>
- Push record: <ref to push beside the default branch, e.g. `refs/notes/gate`, or `none`>
- Flakes: <how to recognise a flake worth one rerun on the same commit, or `none`>
- Narrow: <the per-ticket gate in a spec-gated run: a command run from the job's checkout, or
  `verify`: the Verify narrowly commands for every area the ticket's diff touches>

## Before build

<What must be settled with the owner before a job is specced, beyond the grilling: e.g. "a new
screen needs a prototype the owner has picked". Attended runs settle it during the grill;
unattended runs park the job unless the ticket or a decision source settles it. Or `none`.>

## UI

<Where UI code lives (paths or globs), the skill or design doc to load before writing UI, and how
the builder takes screenshots for a change that draws something. `none` if the repo has no UI;
then drop `ui` and `ux` from Reviewers if nothing user-facing exists either.>

- UI paths: <comma-separated path prefixes, e.g. `web/, docs/ui`>
  <!-- A review round whose diff touches none of them skips the ui and ux reviewers and records
       them as PASS. Leave the line out to run them on every round. -->

## Review: security

<This repo's security rules for the security reviewer: authorization model, data scoping, secrets,
privacy and data-protection seams, accepted risks to ignore.>

## Review: ux

<What the UX reviewer checks: user-facing paths, units and dates, accessibility, copy and voice.>

## Review: ui

<What the UI reviewer checks: tokens, primitives, theming, layout, the design doc's sections.>

## Review: code

<Coding standards, test framework and libraries (allowed and forbidden), conventions.>

## Approval

<Repo-specific checks the approver adds to its standard ones.>

- Protected files: <paths that change only when the brief says the owner asked>
- Escalate on: <e.g. a migration that drops a column, a new dependency the spec does not name, a
  change to a settled decision>

## Commits

<Message style and trailer, e.g. `<Title>: <what changed> (#<issue>)`, ending with a
Co-Authored-By line.>
