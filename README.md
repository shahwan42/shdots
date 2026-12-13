# shdots

Account-aware dotfiles managed with [chezmoi](https://chezmoi.io): shell, Git,
terminal, Worktrunk and coding-agent (Claude Code) configuration for a few Macs
and one Omarchy laptop.

## Machines

| Machine | Kind | Username | Role | Default Git identity |
| --- | --- | --- | --- | --- |
| as-host | `mac` | as | personal | Ahmed Shahwan / a.shahwan42@gmail.com |
| as-host | `mac` | foodics | work | A. S. Foodics / a.shahwan@foodics.com |
| zb14 | `omarchy` | as | personal | Ahmed Shahwan / a.shahwan42@gmail.com |

fdx-host is a migrated copy of as-host.

`kind=mac|omarchy` selects platform behaviour, `hostname` names the physical
machine, and `username` and `role=personal|work|combined` select account
behaviour. Mismatched account data fails closed. `.chezmoi.toml.tmpl` holds the
prompts and defaults.

## What each kind gets

**Mac** gets the full configuration: zsh, Git, Ghostty, mise toolchain, Homebrew
`Brewfile`, herdr, Worktrunk, agent instructions and skills, and `~/.local/bin`
tools. Neovim comes from the separate `nvim-config` repository and the zsh
plugins from pinned release archives (`.chezmoiexternal.toml.tmpl`).

**Omarchy** owns its shell (Bash), packages (pacman), Neovim, herdr, mise config
and Git defaults. shdots only adds:

- a marked block of shared instructions in `~/.agents/AGENTS.md`;
- portable skills, their Claude adapters, Claude settings keys and MCP servers;
- Git identity and SSH signing in `~/.config/git/shdots.gitconfig`, included
  from Omarchy's Git config;
- the Worktrunk config and plugin, `~/.gitignore_global`, a few
  `~/.local/bin` tools and a mise drop-in for tools Arch does not package;
- an SSH skeleton (`~/.ssh/config` and the GitHub host).

`tests/omarchy_profile.py` pins that exact set.

## Install

First provisioning is manual on both kinds: initialise without `--apply`, review,
then apply.

```sh
chezmoi init https://github.com/shahwan42/shdots.git
chezmoi managed
chezmoi diff
chezmoi apply --dry-run --verbose
chezmoi apply
```

Before applying on **Omarchy**:

1. `omarchy pkg add chezmoi`.
2. Back up what you have customised.
3. Copy your SSH host entries to `~/.ssh/config.d/personal/shahwan`, because
   shdots replaces `~/.ssh/config`.

chezmoi then asks before overwriting any file it did not write. The apply prints
an `omarchy pkg add ...` line for missing packages and never runs sudo.

New Mac profiles default to `auto_update=false`. Work profiles also default to
`secret_integrations=false` and `git_signing=false`. See
[native onboarding and boundaries](docs/plans/account-aware-macos.md).

## Update

```sh
chezmoi update
```

A Mac with `auto_update=true` also updates on a timer. It follows `origin/main`
only and refuses unsigned commits, so review rollout before pushing to `main`.
Omarchy updates are manual.

`chezmoi-health` shows what recent runs did, and `chezmoi-health problems` shows
what is still open.

## Layout

| Path | Contents |
| --- | --- |
| `dot_*`, `private_*` | Files rendered into `$HOME` |
| `run_*` | Setup scripts: packages, mise, MCP servers, Claude settings, plugins |
| `.chezmoitemplates/` | Shared instruction text and role checks |
| `.chezmoidata/` | Fleet public keys and per-host herdr plugins |
| `.chezmoiignore.tmpl` | What each kind and role does *not* get |
| `dot_agents/skills/` | Portable agent skills ([notes](docs/ai/skills.md)) |
| `tests/` | Isolated checks that never write a real home |
| `docs/` | Plans and AI tooling notes |

`AGENTS.md` has the maintenance workflow and the rules behind these choices.

## Tests

```sh
python3 tests/omarchy_profile.py
python3 tests/account_profiles.py
```

Each file in `tests/` runs on its own. Some assume macOS or zsh:
`account_profiles.py`, `shell_guard_hook.py` and `stop_worktree_procs.py` fail on
Omarchy today. `ai_tools_doctor_test.py` needs the doctor's private runtime.

## Secrets

This repository is public. It holds no private keys, tokens, or server hosts and
IPs; server entries are added by hand on each machine. A gitleaks pre-commit hook
guards every commit.

Authentication is provisioned separately in each account: personal consumers stay
personal, and work tokens need an explicit opt-in after reviewing the work vault.
SSH keys, AWS logins, AI sessions, approvals and scheduled AI tasks are
unmanaged.

## Mac account boundaries

One `/opt/homebrew` installation is maintained by `as`. Both users use its
binaries and `/Applications`; `foodics` neither bootstraps Homebrew nor runs the
Brewfile script. chezmoi and mise are installed per user in `~/.local/bin`, and
each user keeps its own mise config, data and runtimes. Global versions are
pinned in `dot_config/mise/config.toml.tmpl`; project `mise.toml` files win.
