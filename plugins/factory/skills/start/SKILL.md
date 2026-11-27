---
name: start
description: The software factory's front door. The owner explains what they want in their own words; the factory grills them, decides with them whether it is one feature or an epic, then runs it as one job, or publishes a spec issue with sub-issue tickets and runs those.
argument-hint: "[--attended | --unattended] [what you want, in your words]"
disable-model-invocation: true
---

# /factory:start

Read `${CLAUDE_SKILL_DIR}/../../orchestrator/loop.md` before anything else: it holds the loop, the steps cited below by number, the files and the rules. `${FACTORY_ORCHESTRATOR}` there means `${CLAUDE_SKILL_DIR}/../../orchestrator`. Then read `.claude/factory.md`, the config.

Request: $ARGUMENTS, without any `--attended` / `--unattended` flag.

This command starts from a conversation, not a finished request. The grilling is always done
with the owner. The mode (loop.md → "Mode") covers only the work **after** the grilling, so the
question comes once the grilling is done, not after preflight. `--unattended` therefore means
"grill me now, then I leave".

## 1. Preflight

Step 1.

## 2. Listen

- Empty request: ask "What do you want to build?" and wait. Unlike `/factory:job`, do not stop.
- `#<N>`: read the issue (`gh issue view <N> --json number,title,body,labels,comments`). If it
  already has open sub-issues, it is a planned epic: say so and go to step 4 of section 5, with `<N>` as the parent.
  Otherwise its body is the owner's starting description.
- Let the owner explain in as many messages as they like. Facts about the code are yours to find,
  never theirs (sub-agents, as the grilling skill says).

## 3. Grill and settle the shape

Load `mattpocock-skills:grilling`, then `mattpocock-skills:domain-modeling`, and grill the owner
under step 3's rules: the test seams, the config's Before build section, and glossary and ADR
edits only with their go-ahead.

**The shape** is the first decision on the frontier, asked as soon as the request makes it clear
(usually round 1 or 2). Give your recommendation and the reason:

- **Feature**: one spec, one branch, one review. A builder can do it in one context, and a
  reviewer can read the diff in one sitting.
- **Epic**: several slices that can each ship and be checked on their own. Or more than one
  builder's worth of work, or parts whose decisions can be settled separately.

The owner decides. If later answers change the shape, say so and ask again.

The grilling ends as the grilling skill says: the frontier is empty and the owner confirms the
shared understanding.

## 4. Feature

1. **Mode.** From the flags, else ask now (loop.md → "Mode", escalation choice included), naming
   the feature.
2. **Open the job** (step 2): `source` = `start: <the request's first line, at most 80 characters>`,
   `mode`. Glossary and ADR edits from the grilling are in the working tree. Commit them on the
   new branch (step 3's commit message).
3. **Brief.** Write `brief.md` as step 3 describes, from this grilling. `Mode: <mode>` is its
   second line.
4. Steps 4 to 10, then Merge on APPROVE. Unattended: report as `/factory:run` does.

## 5. Epic

1. **Glossary and ADRs.** Commit the agreed edits on `<main>`, with explicit paths
   (`Factory: glossary and ADRs for <title>`), so the spec, the tickets and every builder read
   them. Do not push.
2. **Spec.** Find `to-spec` on disk (loop.md → "mattpocock-skills") and follow it. This grilling
   is the conversation it synthesizes. The seams were agreed here, so its seam check is a
   one-line confirmation. It publishes the parent issue. Note its number as `<parent>`.
3. **Tickets.** Find `to-tickets` the same way and follow it with `#<parent>` as its source, so
   every ticket becomes a sub-issue of `<parent>` with native blocked-by edges and the
   `ready-for-agent` label. Its quiz is part of this conversation: the owner approves the
   breakdown before anything is published. The factory runs tickets only from GitHub
   sub-issues. If the repo's tracker is local files, stop before publishing and say so.
   Afterwards, check that
   `gh api repos/{owner}/{repo}/issues/<parent>/sub_issues --jq '.[] | [.number, .title, ([.labels[].name] | join(","))] | @tsv'`
   lists every ticket with `ready-for-agent`.
4. **Run.** From the flags, else ask with AskUserQuestion: "Build #<parent> now?", with
   attended, unattended and not now as options, and in the same call the questions that
   `/factory:run` asks (escalation choice, and with a Gate, ticket or spec gating). Not now:
   report the parent, its tickets in dependency order, and `/factory:run #<parent>`, then stop.
   Otherwise, read `${CLAUDE_SKILL_DIR}/../run/SKILL.md` and carry on as `/factory:run #<parent>`
   with the answers already given. Preflight is done, the parent exists, and the run's
   questions are answered. A `spec` run opens its spec job (the end of its step 1), and then
   every run continues from its step 2. In an attended run, the per-ticket brief check only
   confirms what this grilling already settled: ask only what the ticket leaves open.
