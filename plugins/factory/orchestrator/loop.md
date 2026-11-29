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
also asks, in the same call, how to gate the tickets (see "Gate per ticket or per spec"). These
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
                   │  (if configured) │   resume builder (Max rework, then needs-human)
                   └─────────┬────────┘
                             ▼ PASS
                   ┌──────────────────┐
                   │  merge to main   │
                   └──────────────────┘

  approver ESCALATE (no gate run) ──► needs-human ◄── /factory:approve | /factory:rework
```

## Gate per ticket or per spec

Only for `/factory:run #<parent>` (tickets) when the config's Gate is not `none`. The operator
picks one **for that run**; `--gate=ticket` or `--gate=spec` in the arguments picks it, otherwise
ask with AskUserQuestion alongside the mode question: "Full gate on every ticket, or a narrow gate
per ticket and the full gate once on the spec branch?", default the config's `Run gate` (a config
without that knob: `ticket`; without the Gate's Narrow: `verify`). Say how many tickets are
takeable and, when the Gate's Run is slow, that `spec` trades per-ticket certainty for one full
run. A run that resumes a spec job (below) does not ask: it is `spec`.

- **`ticket`**: every ticket is an ordinary job: full gate (step 9), merged into `<main>`.
- **`spec`**: tickets build on a **spec branch**, each gated narrowly (the Gate's Narrow), and
  merge into it. The full gate runs once, on the spec branch, when every ticket is in; only then
  does the spec branch merge into `<main>`. `<main>` never gets a tree that skipped the full gate.

**The spec job.** A `spec` run first looks for a job with `source` = `run <parent>: spec`:
- at `integrating`: resume it, and say so;
- at `needs-human`: stop, naming its reason and `/factory:approve` / `/factory:rework`;
- none: open one. Id and folder as in step 2 (slug from the parent's title), `title` = the
  parent's title, `issue=<parent>`, `branch=spec/<id>`, `target=<main>`, `gateScope=full`,
  `reviewers=<the config's Reviewers>`, `base` = `git rev-parse <main>`, stage `integrating`.
  Branch: `worktree`: `git worktree add -b spec/<id> .worktrees/<id> <main>`, `checkout` =
  `.worktrees/<id>`; `main`: `git branch spec/<id> <main>`, `checkout` = `.`. Write `spec.md`:
  `Issue: #<parent>`, a blank line, then the parent's body (`gh issue view <parent> --json body`).

**Ticket jobs** in a `spec` run carry `target=spec/<spec-id>` and `gateScope=narrow`. They run the
ordinary loop, except: step 2 branches from the target, step 9 runs the Narrow gate, and on
APPROVE they take **Merge into a spec branch** (below) and stop at stage `integrated`. Their issues
stay open until the spec branch lands. A ticket with an `integrated` job in this spec is never
taken again, and counts as closed when its dependents' blockers are checked.

**Spec gate.** When every open sub-issue of the parent has an `integrated` job in this spec (and
at least one does), the run gates the spec job. If the run stops first (an escalation, Max run
jobs, blocked tickets), the spec job stays `integrating` and the report says how many tickets are
in and what is left; the next `/factory:run #<parent>` resumes it.
1. Stage `gate`, `round=1` (later passes: the round step 8 opened). In `main` mode
   `git checkout spec/<id>`. If `git merge-base --is-ancestor <main> HEAD` fails, `git merge <main>`.
2. Run the full gate exactly as step 9 (Already gated, Run, Flakes), writing `round-N/gate.md`.
3. FAIL: route as a job's gate FAIL (step 7). For the first rework there is no builder yet: spawn
   `factory:builder` named `builder-<spec-id>`, prompt "round N: fix the failed spec gate in
   round-N/gate.md; the tickets were each reviewed and approved, change only what the failure
   needs", then `newround=N+1` and review round N+1 (step 6) on `<previous head>..<head>`. When
   it passes, approval (step 9's Approval; spec.md is the parent's body): `ESCALATE` is step 10,
   `APPROVE` goes back to 1. Out of reworks: escalate (step 10).
4. PASS: **Spec merge**. Every ticket was approved, and so was any rework of the spec branch; the
   full gate was the one check left.

## Agents

Spawn each with the Agent tool. A repo agent in `.claude/agents/` with the same bare name (for
example `builder`) wins over the plugin's: spawn it instead.

| Agent | Writes |
|---|---|
| `factory:spec-writer` | `spec.md`, `notes.md`, the GitHub issue |
| `factory:builder` | commits on `feature/<id>`, `build.md`, `shots/` |
| `factory:reviewer-<axis>`, one per Reviewers entry | `round-N/review-<axis>.md` |
| `factory:approver` | `decision.md` |

Every spawn prompt carries pointers, never pasted content: the job folder's absolute path, the
checkout path (the worktree, or the repo root in `main` mode), the round folder and the diff range
where they apply, and the path of the config. Agents never see this conversation.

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

Job files always live in the **main checkout's** `factory/`, never in a worktree.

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
`integrating` (a spec job collecting tickets) and `integrated` (a ticket merged into a spec branch,
not yet on `<main>`). A chip is `pending`, `PASS` or `CHANGES`; `gate` is `null`, `skipped`,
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
   - All end with: "A decision this brief does not settle goes under Open questions in spec.md;
     the approver escalates on it. Never guess. Glossary and ADR edits need the owner: list them
     as open questions, never make them."
4. **Spec.** Stage `spec`. Spawn `factory:spec-writer`. In a run over a parent's tickets the
   prompt also lists the `notes.md` path of every earlier job of that parent that has one
   (`source` starting `run <parent>:`), newest first: those maps cover code this ticket likely
   shares. Read `Issue: #<N>` from spec.md's first line into `issue`.
5. **Build.** Stage `build`, `newround=1`, `base` = `git rev-parse <target>`. Spawn
   `factory:builder` with the Agent tool's `name` set to `builder-<id>`; record it in `builder`.
   Prompt: "round 1: build from spec.md". Expect build.md, and `git status --porcelain` in the
   checkout listing nothing that `preflight-status.txt` does not.
6. **Review round N.** Stage `review`; `head` = HEAD of the checkout; create `round-N/`. Spawn
   every configured reviewer **in one message**. Range: round 1 `<base>...<head>`; later rounds
   the previous round's `head..<head>`, plus the reviewer's own previous review to re-check. As
   each returns, read line 1 of its file and set `reviews.<axis>`.
   **WAIT FOR ALL:** the round is done only when every configured `review-<axis>.md` exists in
   `round-N/`. Never resume the builder mid-round. A reviewer that returns without its file is
   spawned once more; a second miss escalates (step 10).
7. **Route.** Any `CHANGES`: rework (step 8) if `reworks` < Max rework, else escalate (step 10).
   All `PASS`: approval, then gate (step 9).
8. **Rework.** `reworks` + 1, stage `build`. `SendMessage` to `builder-<id>`: "Round N findings
   are in <job>/round-N/. Fix or decline each blocking finding, commit, append `## Round N fixes`
   to build.md." If the builder is unreachable (a new session), spawn a fresh `factory:builder`
   with the same name and prompt: the job's files carry its context. Then `newround=N+1` and
   review round N+1 (step 6).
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
   input; move the stale decision.md into `round-N/`, and the next all-PASS round goes through
   Approval again. PASS: Merge (a ticket in a spec-gated run: Merge into a spec branch).
10. **Escalate.** Stage `needs-human`, `reason` = one line. If decision.md does not exist yet
    (reworks ran out, a reviewer never wrote its file), write it: `ESCALATE`, the round, which
    reviewers still say CHANGES or what failed, and the files to read. With an issue:
    `gh issue comment <issue> --body-file <job>/decision.md`. In `main` mode `git checkout
    <main>` (the branch stays). Tell the owner the reason and the two commands that move the job
    on: `/factory:approve <id>` and `/factory:rework <id> <note>`.

## Merge

Runs after an approved job's gate passes, and from `/factory:approve`, for a job whose target is
`<main>`.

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
7. Report the branch, the merge hash and what the gate covered, or "no gate configured".

## Merge into a spec branch

For a ticket job whose `target` is `spec/<spec-id>`, on APPROVE and from `/factory:approve`.

1. In the checkout: if `git merge-base --is-ancestor spec/<spec-id> HEAD` fails,
   `git merge spec/<spec-id>` and gate again (step 9, narrow). The last `gate.md` must say
   `GATE: PASS`, `Scope: narrow`, and `Commit:` equal to HEAD. Otherwise stop.
2. Where the spec branch is checked out (`worktree`: its worktree; `main`: `git checkout
   spec/<spec-id>` in the main checkout):
   `git merge --no-ff feature/<id> -m "Merge feature/<id>: <title> (#<issue>)" -m "Closes #<issue>"`.
   `Closes` acts only when the commit reaches the default branch.
3. `worktree` mode: `git worktree remove .worktrees/<id>`. `main` mode: `git checkout <main>`.
   Then `git branch -d feature/<id>`.
4. Board: stage `integrated`, `merge` = the merge hash. With an issue:
   `gh issue comment <issue> --body "Integrated into spec/<spec-id> at <hash>, narrow gate passed. Lands on <main> when the spec branch passes the full gate."`
5. No job-record commit and no push yet: both happen at the Spec merge.
6. Report the merge hash and what the narrow gate covered.

## Spec merge

For a spec job, after its full gate passed (Spec gate, step 4) or from `/factory:approve`.

1. Merge step 1's rule against `<main>`, at full scope.
2. In the main checkout, on `<main>` (`main` mode: `git checkout <main>` first): `git merge --no-ff spec/<id> -m "Merge spec/<id>: <title>
   (#<parent>)"`, with one `-m "Closes #<N>"` per `integrated` ticket of this spec.
3. `worktree` mode: `git worktree remove .worktrees/<id>`. Then `git branch -d spec/<id>`.
4. Board: the spec job and every `integrated` ticket of it: stage `merged`, `merge` = this merge
   hash. Close each ticket's issue with its own decision.md (as Merge step 4). Comment on the
   parent with the merge hash, the tickets it carries and what the gate covered; close the parent
   only when none of its sub-issues is left open.
5. Job records `commit`: commit every job folder of this spec and the board (`Factory: <id>
   merged`).
6. Push as Merge step 6.
7. Report the branch, the merge hash, the tickets it carries and what the full gate covered.
