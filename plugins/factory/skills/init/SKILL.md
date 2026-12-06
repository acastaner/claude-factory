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

   Run it only on a yes. Then make sure the repo's `.claude/settings.json` declares the
   factory's own marketplace, so a collaborator who clones the repo can install both plugins
   (merge into existing keys, keep everything else):

   ```json
   "extraKnownMarketplaces": {
     "claude-factory": { "source": { "source": "github", "repo": "acastaner/claude-factory" } }
   },
   "enabledPlugins": {
     "factory@claude-factory": true,
     "mattpocock-skills@claude-plugins-official": true
   }
   ```
 Also suggest `/setup-matt-pocock-skills` if the repo has no
   `docs/agents/` yet: to-spec and to-tickets read the issue-tracker and domain docs it writes.
2. **Config.** If `.claude/factory.md` exists, stop: show it and say to edit it by hand. Otherwise
   start from `${CLAUDE_SKILL_DIR}/../../orchestrator/config-template.md` and fill each section
   from the repo: CLAUDE.md or AGENTS.md, the README, `docs/`, the test projects and CI or
   local-gate scripts, `git symbolic-ref --short refs/remotes/origin/HEAD` for the default
   branch. Cite paths, never paste content. A section you cannot fill from the repo becomes a
   question for the owner, asked together at the end, one line each. Ask about Checkout
   (default `main`; `worktree` only if agents need no untracked file; `session` when each job
   runs in its own Claude Code session and worktree, merged by another session) and about Before build
   (a rule in the repo's docs that needs the owner before work starts, such as a prototype to
   pick). Defaults: Job records `ignore`, Push `ask`, Unattended on escalation `stop`, Run gate
   `ticket`, the Gate's Narrow `verify`. A repo without UI: Reviewers
   `security, code`, UI `none`. A repo with UI: fill the UI section's `UI paths` from where UI
   code lives. Keep the HTML comments.
   **CPU cap** (a standing rule, loop.md Rules): keep the template's CPU cap knob. If the
   repo's gate script does not honour `GATE_CPUS`, write the Gate's Run with the CPU cap prefix
   and tell the owner the script should cap itself (the clean-room gate runbook, §1.12).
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
6. Tell the owner that starting a factory command is their go-ahead for the factory to branch,
   commit and merge into the default branch (never to push unless Push says so), and that
   untracked files are left alone. Then the commands: `/factory:start` (the usual way in: explain what you want, and it grills you and makes it a job or an epic), `/factory:job <feature>`, `/factory:next`, `/factory:status`,
   `/factory:approve <id>`, `/factory:rework <id> <note>`, `/factory:run [#parent]`, and that
   start, job, next and run ask each time whether the run is attended or unattended (or take
   `--attended` / `--unattended`).
