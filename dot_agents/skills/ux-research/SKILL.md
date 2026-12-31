---
name: ux-research
description: Research how others solve a UX problem, pick the best fit for our audience, adapt it to our system.
disable-model-invocation: true
argument-hint: <screen or problem> [model or effort overrides]
---

Problem and overrides: $ARGUMENTS
With no problem given, take it from the conversation.

## Choose models

Run each step on the table's Default and Effort. Use Claude models unless the
user names another. The user's overrides win. The Demands column is for picking
a substitute.

| Step | Demands | Default | Effort |
|---|---|---|---|
| Research | strong tool use, broad reading | Opus | medium |
| Choose | best judgment, short input | Fable | high |
| Adapt | strong design and code reading | Opus | high |

For a narrow problem (one control or message), lower Research
and Adapt by one effort level and keep the models. For a whole flow or a costly-to-reverse design, raise Adapt
to the top effort below max.

If a default is unavailable, use the most capable available Claude model that
meets the step's Demands; with no Claude model, pick by Demands from what is
available. Say which. If a sub-agent cannot take an effort setting, run it at its
usual effort and say so.

## Run

One sub-agent per step, in order, each in a fresh context. Each brief carries the
problem, two lines on the product (platform, users, language) and the previous
steps' full output.

1. **Research.** Search online for how comparable products handle this
   situation. Done: 3–5 examples, each with a source link actually opened, how
   it works, and its trade-offs.
2. **Choose.** Read the project's docs on audience and UI principles, then pick
   the one example that suits that audience best. Done: the pick, the reason,
   and why each other one lost. If the docs do not describe the audience, state
   the assumed one.
3. **Adapt.** Read the current screens and components, then adapt the pick to
   our system. Follow the project's UI mockup rules up to showing the design;
   where they ask for alternatives, show the pick as Recommended beside the
   runner-up. Without such rules, render one HTML page. Write only the mockup,
   outside tracked files. Done: a rendered file path, plus a list of reused and
   new components.

## Report

Show the shortlist with links, the pick with its reason, the adapted design, and
the model and effort each step ran on. Stop there; recording the decision and building
wait for the user's approval.
