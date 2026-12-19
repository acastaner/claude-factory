# The factory loop

The session that runs a `/factory:*` command is the **orchestrator**. It runs the loop below, talks
to the owner, spawns every agent, and is the only writer of `factory/board.json`. It holds
pointers and verdicts, never file contents: it reads the first line of a review, not the review.

`.claude/factory.md` (the **config**) holds everything specific to this repo. Read it at the start
of every command. `<main>` below is its Default branch; the Knobs it names are used as written.

**Consent.** The owner starting a `/factory:*` command is their go-ahead for everything the loop
below does in git: create `feature/<id>` (and, in a spec-gated run, `spec/<id>`), commit on it,
commit the factory's own files, and merge into `<main>` or the run's spec branch. It is never
consent to push (the config's Push decides), tag, release or deploy.

## Mode

Every `/factory:start`, `/factory:job`, `/factory:next` and `/factory:run` runs in one of two
modes, chosen by the operator **for that run**, never by the config:

- **attended**: the operator is here. The job is grilled (step 3), and an escalation stops and
  tells them.
- **unattended**: the operator has left. Nothing is asked of them after the start: the brief is
  written without grilling (step 3u), a question nothing answers parks the job in `needs-human`,
  and Push `ask` means no push.

`--attended` or `--unattended` in the arguments sets the mode. Otherwise, right after preflight
and before opening any job, ask with AskUserQuestion: "Attended or unattended run?", naming what
the run will take (the feature, the backlog line, or the parent and how many tickets are
takeable). For an unattended run, ask in the same call what to do on an escalation, `stop` or
`skip` (default: the config's `Unattended on escalation`). A `/factory:run #<parent>` with a Gate
also asks, in the same call, how to gate the tickets (see "Spec-gated runs"). These
are the run's last questions. `/factory:start` is the exception: it always grills the owner
first, and asks the mode only after the grilling, for the work that follows.
Record `mode=<mode>` on each job the run opens, and put `Mode: <mode>` as brief.md's second line.
A job resumed by `/factory:approve` or `/factory:rework` keeps its recorded mode.

```
                   ┌──────────────────┐
                   │     feature      │ ◄── /factory:start | /factory:job <feature> | /factory:next
                   │      grill       │     brief.md   (/factory:run: from the ticket or the
                   │   (owner + you)  │                 decision sources, no grilling)
                   └─────────┬────────┘
                             ▼
                   ┌──────────────────┐
                   │   spec-writer    │     spec.md + notes.md + GitHub issue
                   └─────────┬────────┘
                             ▼
                   ┌──────────────────┐
                   │     builder      │◄────────────────────┐ build.md, commits
                   └─────────┬────────┘                     │ on feature/<id>
        ┌─────────────┬──────┴──────┬─────────────┐         │
        ▼             ▼             ▼             ▼         │
  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐   │
  │  security │ │     ux    │ │     ui    │ │    code   │   │ round-N/review-*.md
  └─────┬─────┘ └─────┬─────┘ └─────┬─────┘ └─────┬─────┘   │ (the config's Reviewers)
        └─────────────┴──────┬──────┴─────────────┘         │
                             ▼                              │
                   ┌──────────────────┐   any CHANGES:      │
                   │   WAIT FOR ALL   ├─────────────────────┤
                   └─────────┬────────┘   resume builder    │
                             ▼ all PASS                     │
                   ┌──────────────────┐                     │
                   │     approver     │     decision.md     │
                   └─────────┬────────┘                     │
                             ▼ APPROVE                      │
                   ┌──────────────────┐   FAIL:             │
                   │       gate       ├─────────────────────┘
                   │  (if configured) │   fresh builder (Max rework, then needs-human)
                   └─────────┬────────┘
                             ▼ PASS
                   ┌──────────────────┐
                   │  merge to main   │     (session mode: ready to merge, the owner of
                   └──────────────────┘      the main checkout merges)

  approver ESCALATE (no gate run) ──► needs-human ◄── /factory:approve | /factory:rework
```

## Spec-gated runs

`/factory:run #<parent>` with a Gate asks whether to gate per ticket or per spec. Read
`spec-runs.md` (beside this file) before asking that question, and before acting on a job whose
`target` is `spec/<id>` or whose `source` is `run <parent>: spec`. It holds the spec job, the spec
gate, **Merge into a spec branch** and **Spec merge**. A run gated per ticket never needs it.

## Agents

Spawn each with the Agent tool. A repo agent in `.claude/agents/` with the same bare name (for
example `builder`) wins over the plugin's: spawn it instead.

| Agent | Writes |
|---|---|
| `factory:spec-writer` | `spec.md`, `notes.md`, the GitHub issue |
| `factory:builder` | commits on the job's branch, `build.md`, `shots/` |
| `factory:reviewer-<axis>`, one per Reviewers entry | `round-N/review-<axis>.md` |
| `factory:approver` | `decision.md` |

Every spawn prompt carries pointers, never pasted content: the job folder's absolute path, the
checkout path (the worktree, the repo root in `main` mode, the session's checkout in `session`
mode), the job's branch, the round folder and the diff range where they apply, and the path of
the config. Agents never see this conversation.

## Files

| File (under `factory/`) | Written by | First line |
|---|---|---|
| `board.json` | orchestrator, through `board.py` | |
| `backlog.md` | the owner; the orchestrator ticks items | |
| `jobs/<id>/brief.md` | orchestrator | `# <title>` |
| `jobs/<id>/spec.md` | spec-writer | `Issue: #<N>` |
| `jobs/<id>/notes.md` | spec-writer: the job's code map | |
| `jobs/<id>/build.md` | builder, one `## Round N` per pass | |
| `jobs/<id>/shots/*.png` | builder's render check | |
| `jobs/<id>/round-N/review-<axis>.md` | that reviewer | `VERDICT: PASS` or `VERDICT: CHANGES` |
| `jobs/<id>/round-N/rework.md` | orchestrator, from `/factory:rework` | |
| `jobs/<id>/round-N/gate.md` | orchestrator: verdict, `Scope: full\|narrow`, `Commit: <hash>` | `GATE: PASS` or `GATE: FAIL` |
| `jobs/<id>/decision.md` | approver (orchestrator when reworks run out) | `APPROVE` or `ESCALATE` |

Job files live in the **main checkout's** `factory/`, never in a `.worktrees/` worktree. In
`session` mode they live in the session's own checkout's `factory/`: that checkout is the only
one the session owns.

## Rules

1. Agents get context from files, never the conversation, and write only their own files.
2. One job is active at a time (in `main` mode because the builder holds the checkout; in
   `worktree` mode because the board and the backlog are one queue).
3. Review, fix, approve, then gate: the gate runs only on a tree every reviewer passed and the
   approver approved. An escalation usually ends in `/factory:rework`, so a gate run before it
   would be thrown away.
4. The spec-writer's `notes.md` is the job's code map. Builder and reviewers read the ranges it
   cites instead of exploring again.
5. Reviewers read the diff by stat, then one file at a time.
6. The repo's CLAUDE.md or AGENTS.md binds every agent; where it disagrees with this plugin, the
   repo wins, with one exception: a rule that only the owner commits or merges is met by the
   owner having started the command (see Consent).
7. Untracked files are the owner's. No agent stages, commits, moves or deletes a file that was
   untracked at preflight. `worktree` mode does not carry them into the job's checkout.
8. **Builds and tests never take the whole machine.** The owner works on the same host while
   the factory runs. The gate's Run and Narrow, and every Verify narrowly command, run capped:
   at most half the cores, at a low CPU weight. A repo script that caps itself (its local-gate
   `run.sh` honouring `GATE_CPUS`) runs as it is: **never wrap it** in the CPU cap prefix or any
   other `systemd-run` scope, and say so in every brief that names it, since a nested scope fails
   before a test runs. A config whose Knobs set `Gate cap: none` runs the full gate's Run
   with no cap added by the factory (its suite times out under one): the script alone decides
   what to cap inside, and nobody adds a prefix. Narrow and Verify narrowly stay capped. Any other build or test command runs under
   the config's CPU cap prefix (Knobs; absent: `systemd-run --user --scope --quiet --collect -p CPUQuota=$(( $(nproc) * 50 ))% -p CPUWeight=20 --`), e.g. `<prefix> dotnet test …`. A host
   without a systemd user manager runs uncapped and says so in build.md or gate.md.
9. **No agent outlives its job.** When a job leaves the loop (`merged`, `integrated`, `ready` or
   `needs-human`), stop `builder-<id>` with TaskStop, and every other agent this job started that
   is still running. A job that comes back (`/factory:rework`, `/factory:approve`) gets a fresh
   builder (step 8).

## mattpocock-skills

The loop runs on the `mattpocock-skills` plugin (`claude-plugins-official` marketplace). The
orchestrator loads `mattpocock-skills:grilling` and `mattpocock-skills:domain-modeling` with the
Skill tool. `to-spec`, `implement` and `code-review` are user-invocable only, and a subagent cannot
spawn the sub-agents `code-review` uses, so agents read them from disk and follow them with the
overrides their agent file states:

```bash
ls ~/.claude/plugins/cache/*/mattpocock-skills/*/skills/engineering/<skill>/SKILL.md | sort -V | tail -1
```

**Preflight check**, at the start of every command: run that `ls` for `to-spec`. No match means
the plugin is missing. Stop and tell the owner to add it, project-scoped to match the factory:

```bash
claude plugin install mattpocock-skills@claude-plugins-official --scope project
```

## board.json

Change it only through
`python3 ${FACTORY_ORCHESTRATOR}/board.py <job-id> key=value ...` (its docstring lists the keys),
where `${FACTORY_ORCHESTRATOR}` is the directory this file is in. `/factory:status` prints it.
One call takes every key a step changes. Put that call in the same Bash command as the step's
next shell work (`python3 .../board.py <id> stage=review head=<sha> && mkdir -p <job>/round-2`),
never in a tool call of its own: each call is a turn that re-reads the whole conversation.

```json
{ "jobs": [ {
  "id": "003-rate-limiting", "title": "Rate limiting", "source": "backlog: Rate limiting",
  "branch": "feature/003-rate-limiting", "checkout": ".worktrees/003-rate-limiting",
  "issue": 675, "builder": "builder-003-rate-limiting",
  "stage": "review", "round": 2, "reworks": 1, "base": "b489bd44", "head": "4c1e9a2f",
  "reviewers": ["security", "ux", "ui", "code"],
  "reviews": { "security": "CHANGES", "ux": "PASS", "ui": "pending", "code": "PASS" },
  "gate": null, "target": "master", "gateScope": "full",
  "history": [ { "round": 1, "head": "9d0c2b1e", "reviews": { "...": "..." }, "gate": null } ],
  "decision": null, "reason": null, "merge": null, "updated": "2026-11-18T16:40:00Z"
} ] }
```

`stage`: `grill`, `spec`, `build`, `review`, `gate`, `approve`, `needs-human`, `merged`, plus
`integrating` (a spec job collecting tickets), `integrated` (a ticket merged into a spec branch,
not yet on `<main>`) and `ready` (`session` mode: approved and gated, waiting for whoever owns the
main checkout to merge it). A chip is `pending`, `PASS` or `CHANGES`; `gate` is `null`, `skipped`,
`running`, `PASS` or `FAIL`. `target` is the branch the job merges into (absent: `<main>`);
`gateScope` is `full` or `narrow` (absent: `full`).

## Steps

The commands' SKILL.md files call these by number.

1. **Preflight.** The mattpocock-skills check above. The config exists (else: run
   `/factory:init`). The main checkout is on `<main>`,
   `git status --porcelain --untracked-files=no` lists nothing outside `factory/` (untracked
   files are allowed and left alone), `git pull --ff-only` succeeds, and no job on the board is in `spec`,
   `build`, `review`, `gate` or `approve` (`integrating` and `integrated` do not block). Otherwise
   stop and say why.

   **`session` checkout** (Checkout is `session`): the session runs in a checkout made for it,
   such as a Claude Code worktree on its own branch. `git branch --show-current` prints `<main>`:
   the job runs exactly as in `main` mode, and every `main` mode rule below applies. Any other
   branch is the **session branch**, and `session` mode below means this case: the checks above
   run in this checkout, except the on-`<main>` check and `git pull`. Then, if
   `git merge-base --is-ancestor <main> HEAD` fails, `git merge --ff-only <main>`; if that fails
   (the branches diverged), stop and say so.

   **Fresh context.** Every step of every job runs in this conversation, and each one re-reads
   all of it, so whatever the conversation already holds is paid again on every step. A run
   started after a day of other work in the same session spent nearly half its tokens re-reading
   that work. If the conversation holds anything besides this command (an earlier task, a design
   session, another run), ask with AskUserQuestion before any other question: "This conversation
   already holds other work, which every factory step re-reads. Start this in a new session?",
   options "New session (recommended)" and "Continue here". On a new session, stop and give the
   owner the command line to paste there. `/factory:approve` and `/factory:rework` resuming a job
   this conversation's own run stopped count as this command.
2. **Open the job.** `id` = `f` plus one more than the highest three-digit number among the
   board's `f` jobs and `factory/jobs/f*` (first is `f001`), plus a kebab slug of at most four
   words, e.g. `f007-csv-export`. The `f` keeps job ids apart from a repo's own numbered plans or
   tickets. Create `factory/jobs/<id>/` and save `git status --porcelain` there as
   `preflight-status.txt`; add the job at stage `grill` with `source`, `title` and
   `reviewers=<the config's Reviewers, comma-separated>`. Branch:
   - `worktree`: `git worktree add -b feature/<id> .worktrees/<id> <target>`; `checkout` =
     `.worktrees/<id>`.
   - `main`: `git checkout -b feature/<id> <target>`; `checkout` = `.`.
   - `session`: no new branch and no worktree. The job works on the session branch as it is:
     `branch` = the session branch, `checkout` = `git rev-parse --show-toplevel`. A job id the
     start prompt names is used as given (parallel sessions each have their own board).
   `<target>` is the job's `target`: `<main>`, or the spec branch in a spec-gated run.
   A feature given as `#N` is that existing issue:
   `gh issue view <N> --json number,title,body,labels,comments`.
3. **Grill.** Load `mattpocock-skills:grilling`, then `mattpocock-skills:domain-modeling`, and
   interview the owner. End on which test seams to use (the highest seam, existing ones first):
   the spec-writer cannot ask. Glossary and ADR edits need the owner's go-ahead; commit them on
   the job's branch (`Factory <id>: glossary and ADRs from grilling`). Done when the owner says
   the plan is settled. Everything the config's Before build section asks for is settled here,
   with the owner, before the brief is written. Write `brief.md`: the request in the owner's words, each decision with its
   answer and reason, the agreed seams, out of scope, the issue number if any. brief.md is the
   only channel from this conversation to the agents.
3u. **Brief without grilling** (unattended). Write `brief.md`:
   - **A ticket** (`#N` with a parent spec): `# <ticket title>`, `Mode: unattended`,
     `Issue: #<N>`, `Parent spec: #<parent>`, then: "No grilling. The ticket's What to build and
     Acceptance criteria are the request. Read the parent's body with
     `gh issue view <parent> --json body`: its Implementation Decisions are binding and its
     Testing Decisions are the agreed test seams." Then the ticket's body, verbatim.
   - **Anything else** (a feature, a backlog line, an issue without a parent): from the config's
     Decision sources. `none`: the job needs a grilling; set it to `needs-human` with reason
     "needs grilling" and escalate (step 10) (attended: grill instead, step 3). Otherwise: the
     request in the operator's words, each decision the feature needs with its answer and the
     source line that settles it, the test seams (existing ones first), out of scope. A question
     none of them answers: `needs-human`, with the question as the reason (attended: ask the operator instead, and
     record the answer).
   - The config's Before build section is not `none` and applies to this job: what it asks for
     needs the owner, so the job goes to `needs-human` with that as the reason, unless the
     ticket or the decision sources already settle it and the brief cites where (attended:
     settle it with the operator instead).
   - All end with: "A decision this brief does not settle goes under Open questions in spec.md,
     with your recommended answer; it is settled before the build (step 4a). Never guess.
     Glossary and ADR edits need the owner: list them as open questions, never make them."
4. **Spec.** Stage `spec`. Spawn `factory:spec-writer`. In a run over a parent's tickets the
   prompt also lists the `notes.md` path of every earlier job of that parent that has one
   (`source` starting `run <parent>:`), newest first: those maps cover code this ticket likely
   shares. Read `Issue: #<N>` from spec.md's first line into `issue`.
4a. **Open questions.** Before the build, every Open question in spec.md gets an answer, written
   under it: `Answer (<orchestrator|owner>): <answer>. Settled by: <the brief or parent line>`.
   The approver then finds none unanswered. No open questions: step 5.
   - **Unattended, or any ticket of a run over a parent**: answer each yourself, within brief.md
     and the parent issue's Implementation and Testing Decisions; the spec-writer's recommendation
     is usually the answer. **When the config's Decision sources run a judge** over open
     questions, an unattended run settles every ruling the judge rates `high` as
     `Answer (judged): <answer>. Settled by: judge.md, <D-n or Q-n>` and builds; that is what the
     judge is for. Only `medium`, `low` and `open` rulings go on to the owner or park the job,
     whatever the config's Before build says about asking "attended or not". Append each to brief.md under `## Decided for the owner` (question,
     answer, the decision that settles it); the job's report lists them. A question those
     decisions cannot settle: attended, ask the owner now; unattended, stage `needs-human` with
     the question as the reason, and escalate (step 10).
   - **Attended, any other job**: ask the owner now, each question with your recommended answer,
     and write down their answers.
5. **Build.** Stage `build`, `newround=1`, `base` = `git rev-parse <target>`. Spawn
   `factory:builder` with the Agent tool's `name` set to `builder-<id>`; record it in `builder`.
   Prompt: "round 1: build from spec.md". Expect build.md, and `git status --porcelain` in the
   checkout listing nothing that `preflight-status.txt` does not.
   **Before review**, read build.md's `Owner to decide` lines: a declined acceptance-criterion
   test, a deviation from a settled answer or a judge ruling goes to the owner now (unattended:
   `needs-human`, step 10), never first at approval. When the config's Verify narrowly names an
   **AC check** command, run it in the checkout, with `<job>` in it replaced by the job folder's
   absolute path; a non-zero exit sends the job back to the
   builder (step 8, "AC check failed: <its output>") without spawning reviewers, and does not
   count as a rework.
6. **Review round N.** Stage `review`; `head` = HEAD of the checkout; create `round-N/`. Spawn
   every configured reviewer **in one message**. Range: round 1 `<base>...<head>`; later rounds
   the previous round's `head..<head>`, plus the reviewer's own previous review to re-check. As
   each returns, read line 1 of its file and set `reviews.<axis>`. Line 1 must start with
   `VERDICT: PASS` or `VERDICT: CHANGES`. Anything else (a bare `PASS`, a heading): `SendMessage`
   the reviewer "Line 1 of <file> must be `VERDICT: PASS` or `VERDICT: CHANGES`; rewrite only
   that line", and read it again before routing. The approver fails a malformed line, so letting
   it through turns a passing review into an escalation.
   **UI axes on a diff without UI.** When the config's UI section has a `UI paths:` line, and
   `git diff --name-only <range>` lists no path under any of its prefixes, and neither `ui` nor
   `ux` said CHANGES last round: spawn neither. Write each configured one's
   `round-N/review-<axis>.md` yourself, the single line
   `VERDICT: PASS — no UI change in this diff (skipped)`, and set its chip `PASS`. No `UI paths:`
   line: spawn them as configured.
   **Narrow re-review.** In round 2 and later, when every path in `git diff --name-only <range>`
   is a test, a doc (`*.md`) or a file a repo command generates (an API schema, a mirror), spawn only the `code` reviewer and copy every
   other axis's previous verdict into its `round-N/review-<axis>.md` as
   `VERDICT: PASS — <range> touches only tests, docs or generated files (carried from round N-1)`,
   unless that axis said CHANGES last round. A failed gate's fix round is the usual case.
   **Report one line per round**, the chips, when the round is done: never one line per
   reviewer, and never a turn that only says agents are still running. End the turn and let the
   agents' notifications wake you.
   **WAIT FOR ALL:** the round is done only when every configured `review-<axis>.md` exists in
   `round-N/`. Never resume the builder mid-round. A reviewer that returns without its file is
   spawned once more; a second miss escalates (step 10).
7. **Route.** Any `CHANGES`: rework (step 8) if `reworks` < Max rework, else escalate (step 10).
   All `PASS`: approval, then gate (step 9).
8. **Rework.** `reworks` + 1, stage `build`.
   - **Review findings** (and `/factory:rework`): `SendMessage` to `builder-<id>`: "Round N
     findings are in <job>/round-N/. Fix or decline each blocking finding, commit, append
     `## Round N fixes` to build.md." If the builder is unreachable (a new session, or stopped),
     spawn a fresh `factory:builder` with the same name and prompt: the job's files carry its
     context.
   - **A failed gate**: always a fresh builder. The resumed one carries the whole build in its
     context, and pays for all of it on every turn of the fix. Stop `builder-<id>` (TaskStop),
     then spawn `factory:builder` with the same name, prompt: "round N: fix the failed gate.
     Your context is spec.md, notes.md, build.md and the Failures in round-N/gate.md."
   Then `newround=N+1` and review round N+1 (step 6).
9. **Approval, then gate.** **Approval**: stage `approve`, spawn `factory:approver` (its prompt
   names the job's target branch and gate scope), read decision.md's first line. `ESCALATE`:
   step 10, no gate. `APPROVE`: the gate. Config Gate is `none`: `gate=skipped`, go to Merge (a
   ticket in a spec-gated run: Merge into a spec branch). Otherwise stage `gate`,
   `gate=running`, and run the job's `gateScope`:
   - **full**: if Already gated exits 0 in the checkout, the tree is already gated. Otherwise run
     Run in the checkout, in the background, never piped: `<Run> > <job>/round-N/gate.log 2>&1`.
   - **narrow**: the Gate's Narrow in the checkout, in the background, never piped, into the same
     log. Narrow `verify`: each Verify narrowly command for an area `git diff --stat
     <base>...HEAD` touches, one after another, appending to the log; PASS when all exit 0.
     Already gated, Verdict file and Push record do not apply.
   Write `round-N/gate.md`: `GATE: PASS` or `GATE: FAIL`, then `Scope: <full|narrow>`, then
   `Commit: <the full HEAD hash the gate ran on>`, then the Verdict file's content (full only). **A suspected flake reruns once**, as Flakes describes: move
   the log to `gate-run1.log` and rerun on the same commit; gate.md records both runs. A FAIL
   after that, or any other FAIL, routes like CHANGES (step 7) with gate.md as the builder's
   input: first append `## Failures` to gate.md, the failing tests' names and error lines picked
   from gate.log with grep (e.g. `grep -nE 'FAIL|Failed|Error' <job>/round-N/gate.log | head
   -200`), never the whole log; move the stale decision.md into `round-N/`, and the next
   all-PASS round goes through Approval again, unless that round's diff touches only tests,
   docs or generated files (step 6, Narrow re-review): then the earlier APPROVE stands, moved
   back from `round-N/`, and the gate runs again directly. PASS: Merge (a ticket in a spec-gated run: Merge into a spec branch).
10. **Escalate.** Stage `needs-human`, `reason` = one line. If decision.md does not exist yet
    (reworks ran out, a reviewer never wrote its file), write it: `ESCALATE`, the round, which
    reviewers still say CHANGES or what failed, and the files to read. With an issue:
    `gh issue comment <issue> --body-file <job>/decision.md`. In `main` mode `git checkout
    <main>` (the branch stays). Stop the job's agents (Rule 9). Tell the owner the reason and
    the two commands that move the job on: `/factory:approve <id>` and
    `/factory:rework <id> <note>`.

## Merge

Runs after an approved job's gate passes, and from `/factory:approve`, for a job whose target is
`<main>`.

**`session` mode does not merge.** The session does not own `<main>`'s checkout; whoever does
merges. Run step 1 (its gate rule included), then set stage `ready`, stop the job's agents
(Rule 9), and report **ready to merge**: the branch, HEAD's full hash, the job folder's absolute
path, and the command to run in the main checkout (the first path `git worktree list` prints):
`git merge --no-ff <branch> -m "Merge <branch>: <title> (#<issue>)" -m "Closes #<issue>"`.
Steps 2 to 6 are the merger's.

**The owner looks first** when the repo's CLAUDE.md or AGENTS.md, or the owner, asks to check a
branch before it merges. Then hold before step 2: leave `feature/<id>` checked out, start the app
the way the repo runs it (its launch configuration, such as `.claude/launch.json` through
`preview_start`), confirm it answers, and only then say the branch is ready to check. Unattended:
the job stops at `needs-human` with that as its reason. Run step 2 onward when the owner says go.

1. In the checkout: if `git merge-base --is-ancestor <main> HEAD` fails, `git merge <main>` and
   gate again (step 9). With a gate, the tree that lands on `<main>` must have passed it: Already
   gated exits 0 on HEAD, or (when Already gated is `none`) the last `gate.md` says `GATE: PASS`
   with `Commit:` equal to HEAD. Otherwise stop.
2. In the main checkout, on `<main>`:
   `git merge --no-ff feature/<id> -m "Merge feature/<id>: <title> (#<issue>)" -m "Closes #<issue>"`.
3. `worktree` mode: `git worktree remove .worktrees/<id>`. Then `git branch -d feature/<id>`.
4. Board: stage `merged`, `merge` = the merge hash. With an issue:
   `gh issue close <issue> --comment "$(cat <job>/decision.md)"` (a no-op if `Closes` already
   closed it on push; then comment instead).
5. A job from the backlog: tick its line (`- [x] <text> → <id>`). Job records `commit`: commit
   the job folder, the board and the backlog (`Factory: <id> merged`). Job records `ignore`:
   commit the backlog alone.
6. Push per the config's Push: `ask` asks the owner (unattended: does not push, and the report
   says so); `after-merge` pushes `<main>`, plus the gate's Push record when set; `never` skips.
   Never push a tag or cut a release.
7. Stop the job's agents (Rule 9). Report the branch, the merge hash and what the gate covered,
   or "no gate configured".
