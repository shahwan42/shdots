# AI tooling consolidation — deferred parity work

Phase 1 (branch `chore/ai-tooling-consolidation`) set up the shared instruction
baseline, the portable skill source, the Claude symlink adapters, and the
normalized tool ownership. See "AI tooling layout" in `AGENTS.md` and
`docs/ai/skills.md`. The items below were deliberately left out of that phase.
as-dev no longer exists (2026-11-24), so items below that read or port from
as-dev are closed; nothing here requires copying its generated state.
On 2026-12-08 the items made moot by the VM, Codex, OpenCode and unused-skill
removals were deleted from the lists below; git history keeps them.

Priority: **P1** fixes a live gap or a correctness risk, **P2** improves parity,
**P3** is optional.

## Retired 2026-11-24

Codex and OpenCode are retired fleet-wide: Claude Code is the only managed
agent, and scripts 41, 43 and 49 are gone. Every item below about Codex or
OpenCode parity, configuration or skills is closed by that, not done. Items
about Claude, shared MCP servers and credentials still stand.

## Retired 2026-10-25

The `github`, `github-enterprise` and `postgres` MCP servers and the Caveman
integration are retired: GitHub goes through the `gh` CLI and databases through
`psql`. Scripts 40, 41 and 43 now remove those servers, and script 44 prunes
Caveman's skills, OpenCode plugin, commands, agents and `AGENTS.md` block. This
closes every item below that is about those servers or Caveman, except one: the
GitHub tokens that were stored inline (and once printed) still need rotating.

## Tool health findings (`ai-tools-doctor`, audited 2026-10-08, Mac `as`, personal)

Runtime health is separate from registration health. Each finding below was
confirmed by the doctor or by a direct observation during the audit. Re-check
with the listed command; none is repaired by the doctor.

## Credential exposure follow-ups

- **Pencil login-token report (unverified).** The archived chat *Review remaining UI studio
  steps* (`01a0f726-346f-7f81-8a7f-3d82233ce646`) quotes an earlier agent's report that Pencil
  setup inspection exposed a login token. The exposure and any rotation have not been verified.
  Do not reopen credential files or reproduce the report as part of diagnostics. Pencil (Pen.app,
  `~/.pencil`, the `pen` CLI and the `pencil-workflow` skill) was removed on 2026-11-25; removing
  the app does not revoke a token on the pen.dev side.
- **GitHub token printed during the doctor audit.** The audit recorded that `codex mcp list
  --json` output printed the inline GitHub token; the canonical registration scripts confirm
  inline credential delivery. Rotation status is unknown. The structured-output prevention
  work does not resolve this exposure. Credential storage migration and rotation remain
  separate follow-ups.

- **OpenCode `github` and `postgres` start with an empty credential.** OpenCode
  resolves `{env:GITHUB_READONLY_TOKEN}` and `{env:DATABASE_URI}` to empty
  strings because neither variable is exported to OpenCode's environment
  (`opencode debug config`). Started that way, `github-mcp-server` opened a
  browser GitHub login during the first audit probe, and `postgres-mcp` has no
  database. *Owner:* `run_onchange_after_41-opencode-mcp-sync.sh.tmpl` (the
  `servers["github"]` and postgres blocks). *Repair:* export the variables where
  OpenCode launches, or resolve them from the vault in the launch environment.
  *Verify:* `ai-tools-doctor --probe --server github --server postgres --client opencode`
  (expect `connection passed`, `smoke passed`). The doctor now refuses to start
  any server whose credential value is empty.
- **GitHub PAT is stored inline in Codex and Claude config.** `mcp-github-register`
  passes the token with `--env` / `-e`, so `codex mcp list --json` exposes it
  under `transport.env`, and an audit command printed it into an agent
  transcript. *Decision for Ahmed:* rotate that token (out of scope here).
  *Repair:* register the server with a forwarded variable (Codex `env_vars`)
  instead of an inline value. *Verify:* `ai-tools-doctor` lists `env_keys` only;
  `codex mcp list --json` shows `"env": null` for `github`.
- **Postgres cannot be smoke-tested through Codex or Claude.** Both register
  `npx -y @modelcontextprotocol/server-postgres` with the database URL in the
  arguments. The doctor skips package-manager launchers (they would download
  code), so no Postgres smoke pass exists on this account yet. Same root as
  *Postgres MCP divergence* below. *Verify:* after consolidation,
  `ai-tools-doctor --probe --server postgres`.
- **`citra` and `context7` are `npx -y` launchers in Codex and OpenCode.**
  Each `npx` start keeps an `npm exec` wrapper (50-80 MB) resident beside the
  server, once per agent session. Claude moved off them 2026-10-30 (script 40):
  citra is pinned in mise (`npm:@sylphx/citra`, approved below mise's
  low-downloads threshold at that exact version) and registered by its shim,
  which execs the server; context7 uses the hosted endpoint
  `https://mcp.context7.com/mcp` (no key). The doctor now connects to Claude's
  citra and discovers its 4 tools; no smoke call is defined for it yet.
  *Owner:* scripts 41 and 43 (plus `create_private_opencode.jsonc.tmpl`).
  *Repair:* register the same shim and URL there. *Verify:*
  `ai-tools-doctor --probe --server citra --server context7`.
- **`citra` is on a usage trial until 2027-01-28.** `chezmoi-usage --unused`
  found no citra MCP calls in the 90 days to 2026-10-30; Ahmed kept it for
  another 90. *Decide then:* if `chezmoi-usage --unused` still lists
  `mcp citra`, retire it from scripts 40/41/43, `create_private_opencode.jsonc.tmpl`,
  the mise pin and `.usage-keep`.
- **Doctor misreads Claude's native status.** `claude mcp get` now prints
  `Status: ✔ Connected`; `native_status()` in `ai_tools_doctor/probe.py`
  matches `^connected`, so every Claude server reports `native_status_failed`
  (all passed on 2026-10-08, before the format change). *Repair:* strip the
  leading status glyph before matching. *Verify:* `ai-tools-doctor --probe
  --server codebase-memory-mcp` shows `claude mcp get` passed.
- **Not defects, but limits to remember.** Codex has no per-server status
  command, so Codex native-client proof needs a call from a Codex session
  (`--native-note`). `opencode mcp list` health-checks every server including
  launchers, so the doctor does not run it. A direct unauthenticated probe of
  `sentry` returns `auth_required` while Claude reports it connected; OAuth
  stays client-owned.
- **Smoke proof on this account.** `codebase-memory-mcp` reached
  `smoke_passed` through all three clients' configuration, plus Claude native
  `Connected` and a live Claude session call. `github` reached `smoke_passed`
  for Codex and Claude. Interactive installs/updates remain `chezmoi-health`'s
  concern.

## P1

- **Codebase Memory hooks on existing machines.** Script 40 now installs with
  `--skip-config`, so a fresh machine gets no Codebase Memory hooks, skills, or
  instruction blocks. Machines configured earlier keep whatever the installer
  wrote then. Decide which hooks are wanted and declare them here.

## P2

- **Linear MCP is not declared in chezmoi.** It comes from a claude.ai
  connector, is Mac-native and works today. Only declare it if a new Mac needs
  it without manual setup.

## P3

- **frontend-design plugin.** Install it per machine through `/plugin` if
  wanted. Do not vendor it.
- **typesafe plugin.** Same as frontend-design.
