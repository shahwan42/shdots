---
name: stack-review
description: Review a whole PR stack with several models, one per review aspect, and report what is worth handling and why.
argument-hint: "PR numbers, a branch, or empty for the current feature's stack; any extra focus"
disable-model-invocation: true
---

Review the stack as one change. A planner defines the **aspects**, one reviewer on a chosen model takes each, and you judge what they find. The run is read-only and ends at the report: fixes, issues and PR comments wait for the user's answer to it.

The repository's own rules (`AGENTS.md`, `REVIEW.md` and what they point to) decide severities, what counts as a finding, any reviewer or model it requires, and safety. This skill decides how many aspects and reviewers to run: a repository's reviewer limit governs its own pre-PR review, which this one adds to and never replaces.

## 1. Pin the stack

Fetch first. Resolve every layer from the bottom up: PR number, branch, head SHA, actual parent. Find the merge base with the target branch, and trial-merge the top into today's target with `git merge-tree --write-tree`. If that conflicts, record the conflict in the brief and the report, and give reviewers the stack's head only. A single PR is a stack of one.

Done when each layer has a SHA and the whole diff is one `git diff <base> <head>` command. Ask the user only if more than one stack fits the request.

## 2. Write the brief

Every agent below starts cold, so one shared file carries the context. Save it as `stack-review/brief.md` in the task's ignored checkpoint directory (`.ai-output/workflow/<task>/` where the repository uses one), otherwise under `${XDG_STATE_HOME:-$HOME/.local/state}/stack-review/<repo>-<topic>/`. It holds:

- **The feature**, in a few sentences, with absolute paths to its specs, decisions and proofs.
- **The layers** from step 1, the diff command, the trial-merge tree, generated files to skip, and how to read the head (`git show <sha>:<path>`), because a checkout's working files may be stale.
- **Ground rules**: read-only on every checkout and on the forge; no sub-agents; no builds, tests, servers or databases. Small standalone scripts in the agent's own temporary directory are fine. Whatever needs running is reported as "unverified", with the exact check that would settle it.
- **Settled** decisions, re-raised only on new evidence, and **known** issues, re-raised only when the impact is materially worse than recorded.
- **Review history**: who already reviewed what. The gaps between layers and between angles are the likeliest remainder.
- **Finding format**: severity; `file:line` at the head; concrete scenario (input or actions, wrong result, who is hurt); the layer that introduced it, or pre-existing; confidence; how it was verified; fix size. At most 5 nits. "No findings" is a good answer. End with what was not checked.

Gather settled and known items from the specs, PR bodies, review ledger and this conversation. Each one missing comes back as noise from several reviewers.

## 3. Plan the aspects

Look up the models and efforts that can run now. Then give one Fable agent, at high effort, the brief and that list, and have it plan the review rather than do it. It returns aspects that do not overlap, scaled to the stack (about 5 to 7 for a large feature, 2 or 3 for a small one), aimed at what per-layer reviews miss. Each aspect has:

- a name and the one question it answers;
- files to start from, and concrete failure modes to hunt;
- what belongs to another aspect;
- a model and effort, with a one-line reason.

It also names what it left out and why. Its staffing follows these rules:

- The strongest models at the highest effort go where money, permissions, data or old clients are at stake; lighter ones take mechanical angles.
- Grok takes at least one aspect.
- The riskiest aspect may get two independent reviewers from different providers.

Check the plan before launching: add an aspect it wrongly left out, and correct any model the repository's rules require.

## 4. Launch the reviewers

Start them all in parallel, in the background. Each task holds the brief's absolute path, the aspect pasted in full, and "do the work yourself". Then show the user a table of aspect, model and effort.

In T3 Code, use `delegate_task` for the planner and the reviewers, with role `review` for reviewers. Elsewhere use the host's own sub-agents, and the `grok` CLI for Grok.

When a named model cannot run, say so in the table and the report. Move its aspect to another model only under that model's own name.

Done when every reviewer has returned or is reported as failed. As each returns, give the user one line. Wait for completion notices; when one arrives without its result, read it once with `task_status`.

## 5. Assess the findings

A reviewer's claim is a lead, and its severity a suggestion. Merge duplicates, then settle each finding yourself:

- **Confirm** it by reading the code at the head. Reproduce it where a short test can, in a checkout nobody is using, and remove the test afterwards.
- **Refute** it with the evidence.
- **Mark it unverified** with the check that would settle it, when neither is possible here.

Re-rate by who is hurt and whether anyone would notice: a silent wrong result outranks a visible one. Two reviewers agreeing is still one claim to check.

Record every finding with its verdict and reason in the task's review ledger, or `ledger.md` beside the brief. Done when no finding lacks a verdict.

## 6. Report and stop

Lead with the verdict on the stack in one or two sentences. Then:

1. **Worth handling**, most serious first, at most 5 items. Each says what goes wrong and for whom, why it is worth handling, when (before merge, before release, or a follow-up issue), and how it was confirmed. Group small ones; say how many more the ledger holds.
2. **Skipped**: the count, the kinds, and a link to the ledger.
3. **Who reviewed**: aspects, models, and any that could not run.
4. **What nobody checked**, such as real devices, a real database or old clients.

End with one question: your recommended handling, and that nothing changes without an answer.
