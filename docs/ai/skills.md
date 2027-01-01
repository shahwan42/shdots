# Portable AI skills

Portable skills live in `dot_agents/skills/<name>` and render to
`~/.agents/skills/<name>`. Claude reads selected skills through symlink adapters in
`dot_claude/skills/symlink_<name>` → `../../.agents/skills/<name>`.

Claude Code discovers symlinked skill directories. This was verified on
2026-09-30 with Claude Code 2.1.285: a temporary probe skill linked this way
appeared in the `skills` list of the `claude -p --output-format stream-json`
init event.

`~/.agents/skills` has other writers:
`npx skills` (`find-skills`, `.skill-lock.json`), herdr
(`herdr-gpui-browser`), and browser-harness. Do not make `dot_agents/skills` an
`exact_` directory, and do not manage `.skill-lock.json`.

## Locally authored skills

| Skill | Source | Claude adapter |
|---|---|---|
| `agent-continuity` | `dot_agents/skills/agent-continuity` | yes |
| `empirical-research` | `dot_agents/skills/empirical-research` | yes |
| `stack-review` | `dot_agents/skills/stack-review` | yes |
| `ux-research` | `dot_agents/skills/ux-research` | yes |

`agent-continuity` is model-invoked, covering resumption after interruption
or handoff, user scope corrections, and resource cleanup that preserves evidence.
It is a guide with a checkpoint template and cleanup reference; it has no
checker, hooks, or memory system. The agent verifies live state itself. Projects
choose the checkpoint location.

## Vendored skills

### From mattpocock/skills

Imported from the user-wide installation on 2026-10-12. The installer records
[`mattpocock/skills`](https://github.com/mattpocock/skills), each upstream path,
and a folder hash; it does not record an upstream commit. These are installed
snapshots, not a claim of byte-for-byte verification against a commit.
The installer lock remains account-local and is not managed by chezmoi.

Five of the 37 imported skills remain; the rest were removed on 2026-12-08
after no use in either Claude account for 60 days. All five have Claude
adapters except `code-review`, which collides with Claude's built-in command.
Installer-owned browser-harness, herdr and find-skills copies remain outside
this import.

| Skill | Upstream path | Installer skillFolderHash |
|---|---|---|
| `code-review` | `skills/engineering/code-review` | `fee7bb5fdddc069d58cbea09b2c36b5a859eac05` |
| `grilling` | `skills/productivity/grilling` | `28aceb4c9567b985cb47f7db88cf23c9f33af8b8` |
| `handoff` | `skills/productivity/handoff` | `ce24892bd2d4b9e7fd5ac9b95c03175e18bef388` |
| `pr` | `skills/engineering/pr` | `00b896d811adffad747c7ca30078d909d60c7f93` |
| `writing-for-agents` | `skills/productivity/writing-for-agents` | `ad2925850efb8973a72d2e666f7a975f9a2d4a9b` |

`agents/openai.yaml` files are imported metadata.

### Local adaptations to re-apply after a snapshot sync

| Skill | Adaptation | Reason |
| --- | --- | --- |
| `handoff` | Ignored `.ai-output/prompts` save location with a `~/.local/state/handoffs` fallback, dated snapshot, "what worked, what failed" section, checkpoint export, portable skill names, reference repository rules, and checkpoint transfer | Agent handoffs between sessions |
| `code-review` | Tracker fallback and repository standards sources | No setup-skill dependency |
| `pr` | Repository rules and GitHub templates win; optional glossary wording | FMS and other repos own their PR body |
| `pr-diagrams` | `77fefcc` repository precedence and one diagram per fold; local validation only | Repo rules win; Ahmed decided 2026-10-15 |
| `migration` | Local adaptation below | Version overlap and rollback proof |

After a sync, diff each listed skill against its pre-sync version and re-apply the adaptations in this table before committing.

### From Caveman

Source: [`JuliusBrussee/caveman`](https://github.com/JuliusBrussee/caveman)
`v2.6.0` (`b82c0ad42c2bedc1f2cd78e414dadfaffbaaeec3`), `skills/<name>/`.
Byte-identical except the local `migration` adaptation below.

| Skill | Claude adapter |
|---|---|
| migration | every account |

Only `migration` remains (the other three were removed on 2026-12-08). The
Caveman plugin, persona and its own
`caveman*`/`cavecrew` skills are retired (2026-10-25); script 44 now prunes
them from every agent.

Local adaptation of `migration` (2026-10-09): `SKILL.md` gains one bullet
pointing to `references/compatibility-proof.md`, a locally authored recipe for
version-overlap and rollback proof. On upgrade, re-copy from the upstream tag,
then re-apply the bullet and keep the reference file.

`browser-harness` is not vendored: the browser-harness install writes the
canonical copy to `~/.agents/skills/browser-harness` (newer releases print it
with `browser-harness skill`). Claude gets a symlink adapter only where that
file exists (`.chezmoiignore.tmpl` uses `stat`).

## Locally authored companions

`browser-driving` is maintained here in `dot_agents/skills/browser-driving`,
with a standard Claude symlink adapter. It supplies verified call recipes and
task ownership/resumption rules alongside the installed `browser-harness` skill;
it does not vendor or replace that skill. Its ChatGPT reference loads only for
webpage interaction. Automatic discovery remains enabled.

Recipes were checked against installed browser-harness 0.1.13 on 2026-10-08.
When upgrading the harness, inspect its installed signatures and recheck the
recipes on a disposable mobile fixture; follow the linked upstream recovery
guidance rather than copying its manual into this companion.

The `agent-continuity` reference `references/discovery.md` is the single discovery reference: tool
choice per question type, identity, completeness, and response-shape recipes. The
baseline (`ai-baseline.md`, `codebase-memory.md`) and continuity section 5 point to it;
keep the details there. Its recipes were checked on 2026-10-09 against the
codebase-memory-mcp tool schemas. Recheck them when those schemas change.

## Name clashes with project skills

Project skills must win, and Claude does not guarantee that: it runs a
personal skill (`~/.claude/skills`) over a project skill (`.claude/skills`)
with the same name.

So a global skill must not use a name that any project defines. `tdd`
(mattpocock `skills/engineering/tdd`, skillFolderHash
`79288be15c67b849f22b6572056601090fd20913`) was removed from the global set on
2026-09-30 for this reason. Before adding a global skill, check:

```sh
find ~/Code -maxdepth 7 -not -path '*/node_modules/*' \( -path '*/.claude/skills/<name>' \
  -o -path '*/.agents/skills/<name>' \
  -o -path '*/.claude/commands/<name>.md' \)
```

## Upgrading a vendored skill

1. Pick an upstream commit, then fetch the skill directory at that commit
   (`gh api repos/mattpocock/skills/contents/<path>?ref=<sha>`, or a shallow
   clone).
2. Replace `dot_agents/skills/<name>` with it, and re-apply the adaptations
   listed above.
3. Review `git diff`, update the commit and hash in this file, then run
   `chezmoi apply`.
