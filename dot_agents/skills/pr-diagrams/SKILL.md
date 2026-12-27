---
name: pr-diagrams
description: Pull request diagrams — which Mermaid views a PR body earns, how to draw and place them. Use when writing or editing a pull request body.
---

# PR diagrams

Describe the change visually from the angles a reviewer needs, each drawn with the Mermaid type that fits that angle. One linear happy-path flowchart shows the flow, not what changed or where the risk is.

When the repository has its own PR-body or PR-diagram rules, they win over this whole skill. Follow this skill only where they are silent.

## Choose the views

The table is a **menu, not a quota**. A view appears only when the change contains its subject and a reviewer needs it. A change with nothing to describe (docs, a typo, a one-line fix) carries no diagram. Skip a view another view already shows, or that the diff shows faster, such as one added optional field. A before/after pair counts as one view.

| Subject in the change | View | Mermaid type | Placement |
| --- | --- | --- | --- |
| Several modules or layers | Overview: touched layers and modules, changes highlighted | `flowchart` | Visible when it is the visual that explains the diff best, else folded |
| Transaction, lock, retry, race, or another multi-step operation | Zoom-in on that operation | `sequenceDiagram` with `alt`, `opt`, `rect` | Folded unless the reshaped flow is the point |
| Migration: new or changed table, column, constraint, or relation | Data change: changed tables and the tables that explain them | `erDiagram` | Folded |
| New status or lifecycle | Lifecycle | `stateDiagram-v2` | Folded |
| A rule that decides an outcome changes: a new gate, a narrowed or widened condition, a reordered guard, a new outcome | Decision logic: the guards in the order the code runs them, every branch ending in a named outcome | `flowchart TD` | Visible when the rule change is the point of the pull request, else folded |
| API or contract shape | Request and response shape | `classDiagram` | Folded |
| Deploy order, rollback, or a stack of pull requests | Rollout | `flowchart LR` | Visible directly under the `> [!IMPORTANT]` box when a person must act in three or more ordered steps, else folded or dropped |
| Reshaped mechanism that highlights on the After diagram alone cannot show: a reordered step, moved ownership, a replaced flow, a split table | Before/after pair, in place of a highlighted After-only view of the same subject | Any type above, the same for both | Folded unless the reshaped flow is the point; when folded, each diagram gets its own block |

## Draw from the diff

Diagrams are claims about the diff; a reviewer may check them against the code. Read each one off the change itself:

- **Data change:** from the migrations and schema files in the diff.
- **Zoom-in:** from the entry point, service, and transaction code the request runs through, including its error codes and statuses.
- **Contract shape:** from the contract or API schema the diff touches.
- **Decision logic:** from the method that decides — the `match`, the guard clauses and early returns, the validation rules, the enum mapper — in the order the code evaluates them. One entry node, one diamond per guard, one terminal per outcome.
- **Before/after pair:** draw Before from the target branch and After from the PR head.
- **Rollout:** from the repository's deploy documentation or pipeline config, not from memory or an older PR's prose.

Label nodes with real module, table, column, and endpoint names, in the repository's glossary terms where it has one. Decision logic is the exception: see below.

## Business rules

A decision chart earns its place when it answers what the diff answers slowly: which branch an input now takes, and in what order the guards decide it.

- **A table beats a flowchart when one input decides the outcome.** A handful of input values mapping one-to-one to outcomes is a Who / Before / After table. Reach for the flowchart when an earlier guard hides a later one, because a table cannot show precedence.
- **Domain words in the nodes, code names in the caption.** This view explains a business rule, so its nodes read in the words the product uses, not in class and method names. Name the method the chart was drawn from in the caption, where a reviewer can find it without it crowding the diagram.
- **Draw the delta, not the whole rule.** Collapse the branches the change leaves alone into one `asis` node, such as "the existing checks", so a reviewer sees where the new guard sits without re-reading the rule. A chart with no `asis` node in it says the whole mechanism is new, which is itself worth seeing at a glance.
- **A long ordered ladder is drawn only where the guards overlap.** A list of disjoint cases belongs in a table. The chart takes the segment where the order changes the answer, and names the rest in one terminal node.
- **One rule per chart.** A chart answering two questions splits into two, each in its own fold. Labels stay under about eight words, and the rule's detail goes in the caption.
- **A narrowed or widened condition earns a before/after pair**, since an After-only chart cannot show which inputs stopped passing. Keep the node IDs and move only the guard's label and its edges.
- **Every terminal names an outcome a test pins.** A branch no test covers is a claim the reviewer cannot check: add the test, or leave the branch out and say so.

## Conventions

- **Highlight changes** in an overview or a decision chart with these four classes, one on every node, so a reviewer reads new, changed, removed and untouched apart at a glance. A rollout chart draws deploy steps rather than a change, so it carries none of them. A removed node stays in the diagram, marked `removed`, so a removal alone needs no before/after pair. Both the fill and the text colour are explicit, which keeps labels readable in GitHub's light and dark themes. Leave no node unstyled: an untouched node is `asis`, and bare grey from the theme reads as a node somebody forgot.

  ```text
  classDef new fill:#1a7f37,stroke:#116329,color:#ffffff
  classDef changed fill:#9a6700,stroke:#7d4e00,color:#ffffff
  classDef removed fill:#cf222e,stroke:#a40e26,color:#ffffff,stroke-dasharray:5 3
  classDef asis fill:#eaeef2,stroke:#8c959f,color:#1f2328
  ```

- **Before/after pairs** are two separate diagrams, Before stacked above After, each with a one-line caption.
  - Same type for both, and the same direction where the type has one.
  - Nodes in both keep the same IDs and labels, so only the real difference stands out.
  - Mark removed nodes `removed` in Before; mark new or changed nodes in After.
  - Sequence and ER diagrams have no classes: mark changes with ER column comments or in the caption.
- **Mark ER columns** with a quoted comment, such as `"new, nullable"` or `"changed: now required"`.
- **Stay small:** about 12 nodes or 10 messages per diagram. Split a bigger picture into two views.
- **Caption** each diagram with one line saying what to look at.
- **Conservative syntax**, because GitHub pins its own Mermaid version:
  - stable diagram types only, nothing ending in `-beta`;
  - quoted labels;
  - commas inside sequence notes and messages (a semicolon ends the statement and breaks the parse);
  - one connected chain instead of unconnected subgraphs, since GitHub may reverse their order (draw rollback as a dotted `rollback` edge off the deploy chain).

## Placement

The visible part of the body carries the visual that explains the diff best: a table, a diagram, both, or none. It sits beside the prose it replaces. Diagrams do not count toward the prose budget.

- **Rollout:** when a person must act in three or more ordered steps, the rollout sits visible directly under the `> [!IMPORTANT]` action box, outside it. With fewer steps the box's text is enough, so the rollout folds or is dropped.
- **Decision logic** stays visible when the rule change is the point of the pull request, since it is then the visual that explains the diff best. A decision chart drawn beside a bigger change folds.
- **Everything else folds.** A zoom-in or before/after pair stays visible only when the reshaped flow is the point.
- **One diagram per fold.** Each folded diagram gets its own `<details>` block, so a before/after pair takes two. GHE leaves the first of two Mermaid fences in one fold stuck on "Loading" (verified 2026-10-14).
- **Summary line:** each `<summary>` names the view and its point, for example `Sequence: saving output locks the parent row before checking the cap`. Leave a blank line after `</summary>`, or the diagram renders as text.

## Done when

Every diagram passed the shared Mermaid validation rule rendered in `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md` (one `.mmd` per fence, exit 0, no `Syntax error in text`), re-run after any edit.

Promoting this rule into a team repository: follow [`team-port.md`](team-port.md).
