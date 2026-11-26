# claude-factory

A Claude Code plugin that takes a feature from idea to merged code. Agents write the spec, build
it test-first, review it from four angles, run your tests, and merge it or hand it back to you.

## How it works

```
 you ──► grill ──► spec ──► build ──► 4 reviews ──► gate ──► approver ──► merge
                              ▲           │           │          │
                              └── fixes ◄─┴───────────┘          └──► needs you
```

| Stage | Who | Output |
|---|---|---|
| Grill | You and Claude | `brief.md`: what to build, the decisions made |
| Spec | `spec-writer` | `spec.md` with acceptance criteria, a GitHub issue |
| Build | `builder` | Commits on `feature/<id>`, test-first |
| Review | `security`, `ux`, `ui`, `code`, in parallel | `PASS` or `CHANGES` each |
| Gate | Your test command (optional) | `PASS` or `FAIL` |
| Approve | `approver` | `APPROVE` (merged) or `ESCALATE` (waits for you) |

`CHANGES` or `FAIL` sends the job back to the builder, twice at most by default. After that, it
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
Review the config, then commit it along with `.claude/settings.json` so collaborators get the
same setup.

The factory relies on [mattpocock-skills](https://github.com/mattpocock/skills) for grilling,
specs, TDD and code review. The factory checks that it is installed before each run.

## Day to day

**Build one feature**

```
/factory:job Let users export their data as CSV
/factory:job #42
```

**Work through a backlog.** Add one line per feature to `factory/backlog.md`, then:

```
/factory:next      one item
/factory:run       item after item
```

**Ship a planned epic.** Write the spec with `/to-spec`, split it with `/to-tickets` into
sub-issues labelled `ready-for-agent`, then:

```
/factory:run #40   all open sub-issues of #40, in dependency order
```

**When a job needs you.** `/factory:status` shows why. Then either:

```
/factory:approve 007-csv-export
/factory:rework 007-csv-export Keep the old endpoint until v3
```

## Attended or unattended

Each `job`, `next` and `run` asks how you want to run it. Add `--attended` or `--unattended` to
skip the question.

| | Attended | Unattended |
|---|---|---|
| Use it when | You are at the keyboard | You walk away |
| Brief | Claude grills you | Built from the ticket or your docs |
| An open question | Claude asks you | The job waits in `needs-human` |
| A stuck job | Stops and tells you | Stops the run, or skips to the next item (you pick) |

No run deploys, tags or releases.

## Commands

| Command | Does |
|---|---|
| `/factory:init` | Set up the factory in this repo |
| `/factory:job <feature>` or `#<issue>` | Run one feature |
| `/factory:next` | Run the next backlog item |
| `/factory:run [#<parent>]` | Run the backlog, or every sub-issue of a parent |
| `/factory:status` | Show every job, its stage and its reviews |
| `/factory:approve <id>` | Merge a job that is waiting for you |
| `/factory:rework <id> <note>` | Send a job back to the builder with your note |

## Configure

Everything specific to your repo lives in `.claude/factory.md`: the docs agents read, the test
commands, the gate, where the UI lives, and each reviewer's rules. The knobs most people change:

| Knob | Default | Options |
|---|---|---|
| Checkout | `worktree` | `worktree` (one per job) or `main` |
| Reviewers | all four | any of `security, ux, ui, code` |
| Max rework | `2` | rounds before a job waits for you |
| Push | `ask` | `ask`, `after-merge`, `never` |
| Job records | `ignore` | `ignore` (the issue is the record) or `commit` |

To change a stage for one repo, add an agent with the same name to `.claude/agents/` (for
example `builder.md`). The factory uses yours instead of its own.

## License

MIT
