---
name: empirical-research
description: Test an uncertain idea with the smallest throwaway experiment before planning it. Use when a proposed feature, refactor or architecture has unproven value or feasibility. Bug fixes, documentation and approved work skip it.
---

# Empirical research

Find out cheaply whether an idea deserves a plan. The result is a **verdict** backed by evidence.

1. **Load the project's yardsticks.** Load its `decision-principles` and `project-goals` skills. Where one is missing, read the repository's `AGENTS.md` and docs instead, and name the gap in the report.
   Done: you can name the principle and the metric the idea touches, or say that none exists.

2. **Restate the idea** in three lines: the principle it serves or strains, the metric it should move and by how much, and the **riskiest assumption**, the one that sinks the idea if false.
   Done: the assumption is a statement that a test could show to be false. If the idea clearly conflicts with a principle, stop and report **reject**, citing the principle.

3. **Design the smallest experiment** that could prove the assumption wrong. Prefer reading existing logs or data, then a query, then a script, then a prototype. Write the pass and fail **threshold** to a file before running anything. Where the project has no target, set the threshold against the current value and mark it as your assumption.
   Done: the file states the experiment, the threshold and what each outcome means.

4. **Run it in throwaway space:** an ignored directory, a scratch directory or a disposable database. Production code, production data and tracked files stay unchanged. Keep the threshold as written; a better one is a new experiment.
   Done: the raw output is saved and `git status` matches its state before the run.

5. **Report** the idea, the threshold, the actual result with its evidence, and one verdict:

   | Verdict | When |
   | --- | --- |
   | **adopt** | The result met the threshold |
   | **reject** | The result missed the threshold, however narrowly |
   | **inconclusive** | The experiment could not run, or could not tell the two outcomes apart. Name the next smallest test |

   The user can overrule a reject; record in the report that they did, and why.
   Done: a reader can check the verdict from the report alone.

The verdict feeds the project's planning step. Approval to build still comes from the user, through the project's own process. Keep the raw output with the report. Clean up the rest under the repository's own rules, and ask before dropping a database.
