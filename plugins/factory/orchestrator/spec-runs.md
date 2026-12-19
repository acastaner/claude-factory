# Spec-gated runs

Read this, after `loop.md`, only in a `/factory:run #<parent>` that gates per spec, or when a
command touches a job whose `target` is `spec/<id>` or whose `source` is `run <parent>: spec`. The
steps it cites by number are `loop.md`'s.

## Choosing the gate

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
- none: open one. The spec job does not count towards Max run jobs: only tickets do. Id and folder as in step 2 (slug from the parent's title), `title` = the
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

## Merge into a spec branch

For a ticket job whose `target` is `spec/<spec-id>`, on APPROVE and from `/factory:approve`.

1. In the checkout: if `git merge-base --is-ancestor spec/<spec-id> HEAD` fails,
   `git merge spec/<spec-id>` and gate again (step 9, narrow). The last `gate.md` must say
   `GATE: PASS`, `Scope: narrow`, and `Commit:` equal to HEAD. Otherwise stop.
2. Where the spec branch is checked out (`worktree`: its worktree; `main`: `git checkout
   spec/<spec-id>` in the main checkout):
   `git merge --no-ff feature/<id> -m "Merge feature/<id>: <title> (#<issue>)" -m "Closes #<issue>"`.
   `Closes` acts only when the commit reaches the default branch.
3. `worktree` mode: `git worktree remove .worktrees/<id>`, then `git branch -d feature/<id>`.
   `main` mode: `git branch -d feature/<id>` while `spec/<spec-id>` is still checked out (from
   `<main>` git refuses: the branch is merged into the spec branch, not into `<main>`), then
   `git checkout <main>`.
4. Board: stage `integrated`, `merge` = the merge hash. Stop the job's agents (Rule 9). With an issue:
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
   hash. Stop the spec job's agents (Rule 9). Close each ticket's issue with its own decision.md (as Merge step 4). Comment on the
   parent with the merge hash, the tickets it carries and what the gate covered; close the parent
   only when none of its sub-issues is left open.
5. Job records `commit`: commit every job folder of this spec and the board (`Factory: <id>
   merged`).
6. Push as Merge step 6.
7. Report the branch, the merge hash, the tickets it carries and what the full gate covered.
