# claude-factory

A Claude Code plugin that takes a feature from idea to merged code. Agents write the spec and
build it test-first. Four reviewers check security, UX, UI and code, an approver decides whether
it can merge unattended, and your test gate runs on what it approved before the merge.

## How it works

```
 you ──► grill ──► spec ──► build ──► 4 reviews ──► approver ──► gate ──► merge
                              ▲           │             │          │
                              └── fixes ◄─┴─────────────┼──────────┘
                                                        └──► needs you
```

| Stage | Who | Output |
|---|---|---|
| Grill | You and Claude | `brief.md`: what to build, the decisions made (`/factory:start`: an epic's spec and tickets instead) |
| Spec | `spec-writer` | `spec.md` with acceptance criteria, a GitHub issue |
| Build | `builder` | Commits on `feature/<id>`, test-first |
| Review | `security`, `ux`, `ui`, `code`, in parallel | `PASS` or `CHANGES` each |
| Approve | `approver` | `APPROVE` (on to the gate) or `ESCALATE` (waits for you) |
| Gate | Your test command (optional) | `PASS` (merged) or `FAIL` |

The approver runs before the gate so that an escalation, which usually ends in a rework, doesn't
throw away a full gate run. `CHANGES` or `FAIL` sends the job back to the builder, twice at most by default. After that, it
waits for you. Every hand-off is a file in `factory/jobs/<id>/`, so you can read what happened
and resume a job in a new session.

## Set up a repository (once)

You need `gh` signed in and `python3`. In the repository:

```bash
claude plugin marketplace add acastaner/claude-factory
```

```bash
claude plugin install factory@claude-factory --scope project
```

```bash
claude plugin install mattpocock-skills@claude-plugins-official --scope project
```

Then in Claude Code run `/factory:init`. It writes `.claude/factory.md` from your repo's docs and
asks about what it can't find. It also creates `factory/backlog.md` and updates `.gitignore`.
It also adds the claude-factory marketplace to `.claude/settings.json`. Review the config, then
commit it with the settings file, so anyone who clones the repo can install the same plugins.

Starting a factory command is your go-ahead for it to branch, commit and merge into your default
branch. It pushes only if the config says so, and it leaves untracked files alone.

Grilling, specs, TDD and code review come from
[mattpocock-skills](https://github.com/mattpocock/skills), so every run first checks that it is
installed.

## Day to day

Start each command in a fresh session. The orchestrator runs in the conversation you start it
from and re-reads all of it on every step, so a long session makes every job cost more; the
command asks before it runs in one.

### Start from an idea

```
/factory:start
/factory:start I'd like users to be able to share a session with a coach
/factory:start --unattended Rate-limit the public API
```

Explain what you want, in as many messages as you like. Claude grills you on it, and early on
proposes whether it is **one feature** or an **epic** (several slices that each ship on their
own); you decide. Once the grilling is settled:

- **Feature**: it becomes one job, briefed from the grilling, and runs the loop below.
- **Epic**: `/to-spec` publishes the spec as a GitHub issue, `/to-tickets` splits it into
  sub-issues (you approve the breakdown), then it offers to build them now, as `/factory:run #<spec>`
  would, or later.

The grilling always happens with you. Attended or unattended is asked after it, for the build,
so `--unattended` means "grill me, then I walk away".

### Build one feature

```
/factory:job Let users export their data as CSV
/factory:job #42
```

### Work through a backlog

Add one line per feature to `factory/backlog.md`, then:

```
/factory:next      one item
/factory:run       item after item
```

### Ship a planned epic

`/factory:start` does this for you. By hand: write the spec with `/to-spec` and split it into
sub-issues with `/to-tickets`. The factory takes the ones labelled `ready-for-agent`:

```
/factory:run #40   all open sub-issues of #40, in dependency order
```

With a gate, the run asks how to gate the tickets (or pass `--gate=ticket` / `--gate=spec`):

- **ticket**: the full gate on every ticket, each merged into your default branch as it passes.
- **spec**: each ticket gets a narrow gate (your Verify narrowly commands, or the Gate's Narrow
  command) and merges into a `spec/<id>` branch. When every ticket is in, the full gate runs
  once on that branch, and only then does it merge into your default branch. A run that stops
  halfway leaves the spec branch waiting; `/factory:run #40` again picks it up.

### One session per ticket

With `Checkout: session`, each ticket runs `/factory:job #<N>` in its own Claude Code session,
already in a worktree on its own branch. The job uses that branch as it is, keeps its files in
that worktree's `factory/`, and brings the branch up to date with your default branch first. It
does not merge: when the job is approved and gated it reports "ready to merge" with the branch
and the merge command, and the session that owns your main checkout merges. A session started on
the default branch runs as `main`.

### Unblock a job

`/factory:status` shows which jobs wait for you and why. Approve one as it is, or send it back
with a note:

```
/factory:approve f007-csv-export
/factory:rework f007-csv-export Keep the old endpoint until v3
```

## Attended or unattended

Each `start`, `job`, `next` and `run` asks how you want to run it (`start` asks after the
grilling). Add `--attended` or `--unattended` to
skip the question.

| | Attended | Unattended |
|---|---|---|
| Use it when | You are at the keyboard | You walk away |
| Brief | Claude grills you | Built from the ticket or your docs |
| An open question in the spec | Claude asks you, before the build | Claude answers it from the brief and the parent's decisions and lists it in the report; one they don't settle parks the job in `needs-human` |
| A stuck job | Stops and tells you | Stops the run, or skips to the next item (you pick) |

In either mode, the factory never deploys, tags or cuts a release.

## Commands

| Command | Does |
|---|---|
| `/factory:init` | Set up the factory in this repo |
| `/factory:start [idea]` | Explain what you want; grilled into a job or an epic, then built |
| `/factory:job <feature>` or `#<issue>` | Run one feature |
| `/factory:next` | Run the next backlog item |
| `/factory:run [#<parent>]` | Run the backlog, or every sub-issue of a parent |
| `/factory:status` | Show every job, its stage and its reviews |
| `/factory:approve <id>` | Merge a job that is waiting for you |
| `/factory:rework <id> <note>` | Send a job back to the builder with your note |

## Configure

Everything specific to your repo lives in `.claude/factory.md`: the docs agents read, the test
commands, the gate, where the UI lives, each reviewer's rules, and anything that needs you before
work starts (Before build). Its main settings:

| Setting | Default | Options |
|---|---|---|
| Checkout | `main` | `main` (a branch in your checkout), `worktree` (one per job; no untracked files) or `session` (the session's own worktree and branch; you merge) |
| Reviewers | all four | any of `security, ux, ui, code` |
| Max rework | `2` | any number: fix rounds before a job waits for you |
| Push | `ask` | `ask`, `after-merge`, `never` |
| Run gate | `ticket` | `ticket` or `spec`: the answer offered when a run over sub-issues asks how to gate |
| Job records | `ignore` | `ignore` (the issue is the record) or `commit` |

Set `UI paths` in the UI section (for example `web/, docs/ui`) and a review round whose diff
touches none of them skips the ui and ux reviewers.

To change a stage for one repo, put an agent with the same name in `.claude/agents/`, for example
`builder.md`, and the factory uses it instead of its own.

## License

MIT
