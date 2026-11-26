---
name: init
description: Set up the software factory in this repository. Writes .claude/factory.md from the repo's own docs, scaffolds factory/, updates .gitignore, and offers to add the mattpocock-skills plugin the factory relies on.
disable-model-invocation: true
---

# /factory:init

Read `${CLAUDE_SKILL_DIR}/../../orchestrator/loop.md` to know what the config feeds. Then set the
factory up here. Show the owner each file before writing it; change nothing outside the paths below.

1. **mattpocock-skills.** Run the preflight check from loop.md → "mattpocock-skills". Missing:
   tell the owner the factory runs on it (grilling, domain-modeling, to-spec, tdd, implement,
   code-review, to-tickets) and offer to enable it for this repo, beside the factory, by running

   ```bash
   claude plugin install mattpocock-skills@claude-plugins-official --scope project
   ```

   Run it only on a yes. Also suggest `/setup-matt-pocock-skills` if the repo has no
   `docs/agents/` yet: to-spec and to-tickets read the issue-tracker and domain docs it writes.
2. **Config.** If `.claude/factory.md` exists, stop: show it and say to edit it by hand. Otherwise
   start from `${CLAUDE_SKILL_DIR}/../../orchestrator/config-template.md` and fill each section
   from the repo: CLAUDE.md or AGENTS.md, the README, `docs/`, the test projects and CI or
   local-gate scripts, `git symbolic-ref --short refs/remotes/origin/HEAD` for the default
   branch. Cite paths, never paste content. A section you cannot fill from the repo becomes a
   question for the owner, asked together at the end, one line each. Defaults: Checkout
   `worktree`, Job records `ignore`, Push `ask`, Unattended on escalation `stop`. A repo without UI: Reviewers
   `security, code`, UI `none`. Keep the HTML comments.
3. **Scaffold.** `factory/backlog.md`:

   ```markdown
   # Backlog

   `/factory:next` takes the first unchecked line and turns it into a job. One feature per line,
   in the owner's words; the grilling fills in the rest. A line ending in `(owner)` is never
   started by an unattended run.

   - [ ] <first feature>
   ```

4. **.gitignore.** Add `.worktrees/` when Checkout is `worktree`. Add `factory/board.json` and
   `factory/jobs/` when Job records is `ignore`, with a comment: the GitHub issue and the merge
   commit are a job's durable record.
5. **Commit** on the default branch, explicit paths: `.claude/factory.md`, `factory/backlog.md`,
   `.gitignore`, and `.claude/settings.json` if step 1 changed it (`Factory: set up`). Do not push.
6. Tell the owner the commands: `/factory:job <feature>`, `/factory:next`, `/factory:status`,
   `/factory:approve <id>`, `/factory:rework <id> <note>`, `/factory:run [#parent]`, and that
   job, next and run ask each time whether the run is attended or unattended (or take
   `--attended` / `--unattended`).
