# claude-factory

A Claude Code plugin that runs a feature through a small software factory:

```
grill → spec → build → reviews (security, ux, ui, code, in parallel) → gate → approver → merge
                 ▲                              │ CHANGES / gate FAIL
                 └──────────────────────────────┘ (up to Max rework, then a human decides)
```

Your session is the orchestrator. Each stage is a subagent that gets its context from files under
`factory/jobs/<id>/` and writes only its own file, so a job can be resumed in a new session and
every hand-off can be read afterwards.

## What it needs

- [Claude Code](https://code.claude.com) with plugin support.
- The [`mattpocock-skills`](https://github.com/mattpocock/skills) plugin from the
  `claude-plugins-official` marketplace. The factory runs its `grilling`, `domain-modeling`,
  `to-spec`, `tdd`, `implement` and `code-review` skills, and `to-tickets` for unattended runs.
  `/factory:init` offers to add it.
- `gh`, signed in. Each job gets a GitHub issue.
- `python3`, for the board script.

## Install in a repository

The factory is meant to be enabled per repository, not globally. In the repository:

```bash
claude plugin marketplace add acastaner/claude-factory
```

```bash
claude plugin install factory@claude-factory --scope project
```

```bash
claude plugin install mattpocock-skills@claude-plugins-official --scope project
```

`--scope project` writes to the repo's `.claude/settings.json`. Commit that file and everyone who
clones the repo gets the same plugins. Then, in Claude Code:

```
/factory:init
```

It writes `.claude/factory.md` from the repo's own docs (asking you about what it cannot find),
scaffolds `factory/backlog.md`, and updates `.gitignore`.

## Commands

| Command | Does |
|---|---|
| `/factory:init` | Sets the factory up in this repo |
| `/factory:job <feature>` or `#<issue>` | One feature, attended: you are grilled first |
| `/factory:next` | The first unchecked line of `factory/backlog.md`, attended |
| `/factory:run [#<parent>]` | **Unattended**: a parent issue's sub-issues, or the backlog. Off unless the config turns it on |
| `/factory:status` | The board: every job, its stage, review chips and gate |
| `/factory:approve <id>` | Merges a job parked in `needs-human` |
| `/factory:rework <id> <note>` | Sends a job back to its builder with your note |

## Per-repo config

Everything repo-specific is in `.claude/factory.md`: the docs agents read, the narrow test
commands, the gate (or `none`), where UI lives and how to screenshot it, each reviewer's rules,
protected files, and the knobs:

| Knob | Values |
|---|---|
| Checkout | `worktree` (a worktree per job) or `main` (the builder uses the main checkout) |
| Job records | `ignore` (issue and merge commit are the record) or `commit` |
| Reviewers | any of `security, ux, ui, code` |
| Max rework | builder resumes per job before it needs a human |
| Push | `ask`, `after-merge` or `never` |
| Unattended | `off` or `on` |
| Unattended on escalation | `stop` the run, or `skip` to the next independent item |
| Max run jobs | jobs one unattended run opens before it stops |

To change one stage for one repo, put an agent with the same bare name (for example
`.claude/agents/builder.md`) in the repo. The orchestrator spawns it instead of the plugin's.

## Unattended runs

`/factory:run #<parent>` takes the parent's open sub-issues that carry `ready-for-agent` and have
no open blockers, lowest number first, which is the order `to-tickets` creates them in. The
ticket and the parent spec make up the brief, so there is no grilling. `/factory:run` with no
argument goes through the backlog and writes each brief from the config's Decision sources.
Either way, a question nothing answers parks the job for a human instead of guessing. An
unattended run never deploys, tags or releases.

## License

MIT
