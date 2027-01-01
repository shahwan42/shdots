#!/usr/bin/env python3
"""Omarchy machine-kind checks. Only scratch state is written; no installers run.

Omarchy owns the shell, packages, Neovim, herdr, the mise user config and git
defaults; shdots manages a small agent-and-identity layer there. This pins that
layer exactly, so a new shdots file cannot reach an Omarchy machine unnoticed,
and proves the two places shdots writes into Omarchy-owned files leave
everything else alone: the marked block in ~/.agents/AGENTS.md and the one
include line in ~/.config/git/config.
"""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
AUDIT = Path(tempfile.mkdtemp(prefix='shdots-omarchy-audit-'))
HOME = '/home/as'

SKILLS = ['agent-continuity', 'browser-driving', 'code-review', 'empirical-research', 'grilling', 'handoff', 'migration',
          'pr', 'pr-diagrams', 'resolving-merge-conflicts', 'stack-review', 'stacked-prs', 'ux-research',
          'writing-for-agents']
# Claude adapters: every skill but code-review (a built-in Claude command) and
# browser-harness (only where its installer wrote the skill).
ADAPTERS = [s for s in SKILLS if s != 'code-review']
EXPECTED = sorted(
    ['.agents', '.agents/AGENTS.md', '.agents/skills'] + [f'.agents/skills/{s}' for s in SKILLS]
    + ['.claude', '.claude/skills'] + [f'.claude/skills/{s}' for s in ADAPTERS]
    + ['.config', '.config/git', '.config/git/allowed_signers', '.config/git/shdots.gitconfig',
       '.config/shell', '.config/shell/aliases.sh',
       '.config/mise', '.config/mise/conf.d', '.config/mise/conf.d/shdots.toml',
       '.config/worktrunk', '.config/worktrunk/config.toml', '.gitignore_global',
       '.local', '.local/bin', '.local/bin/chezmoi-health', '.local/bin/claude-local', '.local/bin/heavy',
       '.local/bin/shell-guard-hook', '.local/bin/stop-worktree-procs', '.local/share',
       '.ssh', '.ssh/config', '.ssh/config.d', '.ssh/config.d/personal', '.ssh/config.d/personal/github',
       '.ssh/config.d/work',
       '00-install-mise.sh', '10-configure-git-hooks.sh', '12-omarchy-git-include.sh', '13-omarchy-bash-aliases.sh', '20-mise-install.sh',
       '26-omarchy-packages.sh', '40-claude-mcp-sync.sh', '42-claude-settings.sh',
       '50-worktrunk-agent-plugins.sh'])
# Files Omarchy (or the user, the Omarchy way) owns. shdots must never manage them.
OMARCHY_OWNED = ['.bashrc', '.bash_profile', '.zshrc', '.gitconfig', '.config/git/config', '.config/nvim',
                 '.config/herdr', '.config/herdr/config.toml', '.config/mise/config.toml', '.config/hypr',
                 '.config/omarchy', '.claude/CLAUDE.md', '.claude/settings.json', '.XCompose']

BEGIN = '<!-- shdots:begin (managed by chezmoi from shdots; edit outside these markers) -->'
END = '<!-- shdots:end -->'
OMARCHY_HEADER = ('<!-- Your instructions for every coding agent. Omarchy links this file into each agent '
                  'harness (Claude Code, Codex, Pi, OpenCode, and the rest), so what you write here applies '
                  'to all of them. -->')


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def run(args, input=None, ok=True, env=None):
    result = subprocess.run(args, input=input, text=True, capture_output=True, env=env)
    check((result.returncode == 0) == ok,
          f'{args}: unexpected exit {result.returncode}\n{result.stdout}{result.stderr}')
    return result


def chezmoi(label, dest, data=None):
    audit = AUDIT / label
    audit.mkdir(parents=True, exist_ok=True)
    values = dict(kind='omarchy', hostname='zb14', role='personal', auto_update=False,
                  secret_integrations=False, git_signing=True)
    values.update(data or {})
    config = audit / 'chezmoi.toml'
    config.write_text('[data]\n' + '\n'.join(f'{k} = {json.dumps(v)}' for k, v in values.items()) + '\n')
    override = {'chezmoi': {'username': 'as', 'homeDir': HOME, 'sourceDir': HOME + '/.local/share/chezmoi',
                            'os': 'linux'}}
    base = ['chezmoi', '--config', str(config), '--source', str(ROOT), '--destination', str(dest),
            '--cache', str(audit / 'cache'), '--persistent-state', str(audit / 'state.boltdb'),
            '--refresh-externals=never', '--no-tty', '--no-pager', '--color=false',
            '--override-data', json.dumps(override)]
    return lambda *args, ok=True, input=None: run(base + list(args), input=input, ok=ok)


empty = AUDIT / 'empty-home'
empty.mkdir()
cz = chezmoi('render', empty)

# Init: the kind is offered, the role stays explicit, shells never consume secrets.
defaults = AUDIT / 'defaults.toml'
defaults.write_text('[data]\nkind = "omarchy"\nhostname = "zb14"\nrole = "personal"\n')
init = run(['chezmoi', '--config', str(defaults), '--source', str(ROOT), '--destination', str(empty),
            '--no-tty', '--override-data', json.dumps({'chezmoi': {'username': 'as', 'homeDir': HOME}}),
            'execute-template', '--init', '--file', str(ROOT / '.chezmoi.toml.tmpl')]).stdout
init_data = tomllib.loads(init)['data']
check(init_data['kind'] == 'omarchy' and init_data['role'] == 'personal', f'omarchy init data wrong: {init_data}')
check(init_data['secret_integrations'] is False, 'omarchy init enables secret integrations')
check(init_data['auto_update'] is False, 'omarchy init enables automatic updates')
check('"omarchy"' in (ROOT / '.chezmoi.toml.tmpl').read_text(), 'omarchy missing from the kind prompt')
check(tomllib.loads(init).get('lessInteractive') is True, 'omarchy config does not ask before overwriting')

# The managed set is exactly the shared layer: skill contents may change freely.
managed = cz('managed', '--include=all', '--exclude=encrypted').stdout.splitlines()
(AUDIT / 'managed.txt').write_text('\n'.join(managed) + '\n')
top = sorted({m for m in managed if not any(m.startswith(f'.agents/skills/{s}/') for s in SKILLS)})
missing, extra = sorted(set(EXPECTED) - set(top)), sorted(set(top) - set(EXPECTED))
check(not missing and not extra, f'omarchy managed set changed.\n  missing: {missing}\n  extra: {extra}')
for path in OMARCHY_OWNED:
    check(path not in managed, f'omarchy: shdots manages Omarchy-owned {path}')
check(cz('managed', '--include=externals').stdout.strip() == '', 'omarchy: an external is active')

entries = json.loads(cz('dump', '--exclude=encrypted', '--format=json').stdout)
check(not any(e['type'] == 'remove' for e in entries.values()), 'omarchy: a .chezmoiremove entry is active')

# Rendered files parse; scripts are valid sh.
for name, entry in entries.items():
    contents = entry.get('contents') or ''
    if entry['type'] == 'script' or contents.startswith('#!/bin/sh'):
        target = AUDIT / 'scripts' / name.replace('/', '_')
        target.parent.mkdir(exist_ok=True)
        target.write_text(contents)
        run(['sh', '-n', str(target)])
    if name.endswith('.toml'):
        tomllib.loads(contents)
mise = tomllib.loads(entries['.config/mise/conf.d/shdots.toml']['contents'])
check(list(mise['tools']) == ['npm:@sylphx/citra'], 'omarchy mise drop-in declares more than citra')
check('mise config hash: ' in entries['20-mise-install.sh']['contents'], 'script 20 lost its rerun hash')
check('Include ~/.ssh/config.d/personal/*' in entries['.ssh/config']['contents'], 'omarchy SSH skeleton lacks personal include')
check('pacman -Q' in entries['26-omarchy-packages.sh']['contents'] and 'sudo' not in
      entries['26-omarchy-packages.sh']['contents'].split('set -u', 1)[1], 'package check must only report')

# The shared instruction block: agent-neutral, Bash/GNU, no Mac or desktop-app lines.
block = cz('execute-template', '{{ includeTemplate "ai-baseline.md" . }}').stdout
for needle in ['Shell note (Bash on Arch Linux', 'Output for humans', 'Mermaid diagram validation']:
    check(needle in block, f'omarchy block lacks {needle!r}')
for needle in ['zsh shell note', "sed -i ''", 'Native-only Mac', 'ai-tools-doctor', 'preview_start', '/opt/homebrew']:
    check(needle not in block, f'omarchy block carries Mac-only {needle!r}')


def agents_apply(label, before):
    """Apply only ~/.agents/AGENTS.md to a scratch home holding `before` (None = absent)."""
    home = AUDIT / label
    (home / '.agents').mkdir(parents=True, exist_ok=True)
    target = home / '.agents' / 'AGENTS.md'
    if before is not None:
        target.write_text(before)
    return home, target, chezmoi(label, home)


# 1. Omarchy's header plus hand-written notes: kept byte for byte, block appended once.
notes = OMARCHY_HEADER + '\n\n## Browser automation (browser-use)\n\n- `bu-headless` is the headless CLI.\n'
home, target, czh = agents_apply('agents-notes', notes)
czh('apply', '--force', str(target))
first = target.read_text()
check(first.startswith(notes.rstrip('\n')), 'AGENTS.md: text before the block changed')
check(first.count(BEGIN) == 1 and first.count(END) == 1 and first.endswith(END + '\n'), 'AGENTS.md: block not appended once')
czh('apply', '--force', str(target))
check(target.read_text() == first, 'AGENTS.md: second apply is not a no-op')
check(czh('diff', str(target)).stdout == '', 'AGENTS.md: diff after apply is not empty')

# 2. Text after the block and edits inside it: the outside survives, the inside is restored.
tampered = first.replace(END + '\n', END + '\n\n## Later notes\n\nkeep me\n').replace('Output for humans', 'TAMPERED')
target.write_text(tampered)
czh('apply', '--force', str(target))
restored = target.read_text()
check('TAMPERED' not in restored and 'Output for humans' in restored, 'AGENTS.md: block not restored')
check(restored.startswith(notes.rstrip('\n')) and restored.endswith('## Later notes\n\nkeep me\n'),
      'AGENTS.md: text around the block changed')

# 3. A missing file gets just the block; Omarchy's linker then treats it as the user's rules.
home, target, czh = agents_apply('agents-missing', None)
czh('apply', '--force', str(target))
check(target.read_text().startswith(BEGIN) and target.read_text().endswith(END + '\n'), 'AGENTS.md: missing file not created')

# 4. A lone marker fails closed instead of appending a second block.
home, target, czh = agents_apply('agents-broken', notes + '\n' + BEGIN + '\nhalf\n')
czh('apply', '--force', str(target), ok=False)
check(target.read_text() == notes + '\n' + BEGIN + '\nhalf\n', 'AGENTS.md: broken file was rewritten')

# Git: the include is added once to Omarchy's file, which keeps its own settings.
git_home = AUDIT / 'git-home'
cfg_dir = git_home / '.config' / 'git'
cfg_dir.mkdir(parents=True)
omarchy_git = '[pull]\n\trebase = true\n[init]\n\tdefaultBranch = master\n[rerere]\n\tenabled = true\n'
(cfg_dir / 'config').write_text(omarchy_git)
(cfg_dir / 'shdots.gitconfig').write_text(entries['.config/git/shdots.gitconfig']['contents'])
script = AUDIT / 'git-include.sh'
script.write_text(entries['12-omarchy-git-include.sh']['contents'])
env = dict(os.environ, HOME=str(git_home), XDG_CONFIG_HOME=str(git_home / '.config'), GIT_CONFIG_NOSYSTEM='1')
env.pop('GIT_CONFIG_GLOBAL', None)
for _ in range(2):
    run(['sh', str(script)], env=env)
text = (cfg_dir / 'config').read_text()
check(text.startswith(omarchy_git) and text.count('shdots.gitconfig') == 1, f'git include not added exactly once:\n{text}')


def git_get(key):
    return run(['git', 'config', '--includes', '--global', key], env=env).stdout.strip()


check(git_get('user.email') == 'a.shahwan42@gmail.com' and git_get('user.name') == 'Ahmed Shahwan', 'git identity not resolved')
check(git_get('pull.rebase') == 'true' and git_get('init.defaultBranch') == 'master', "Omarchy's git defaults overridden")
check(git_get('commit.gpgsign') == 'true' and git_get('gpg.format') == 'ssh', 'signing not enabled')
check(git_get('user.signingkey') == f'{HOME}/.ssh/id_ed25519.pub', 'wrong signing key')
signers = entries['.config/git/allowed_signers']['contents']
check('as@zb14' in signers, 'zb14 signing key not trusted')

# A first apply never overwrites the user's existing files silently: with the
# generated config and no answers, chezmoi stops and leaves them untouched.
ask_home = AUDIT / 'ask-home'
(ask_home / '.config' / 'worktrunk').mkdir(parents=True)
(ask_home / '.ssh').mkdir()
mine = {'.config/worktrunk/config.toml': 'worktree-path = "mine"\n', '.ssh/config': 'Host mine\n'}
for rel, text in mine.items():
    (ask_home / rel).write_text(text)
ask_cfg = AUDIT / 'ask.toml'
ask_cfg.write_text(init)
asked = subprocess.run(['chezmoi', '--config', str(ask_cfg), '--source', str(ROOT), '--destination', str(ask_home),
                        '--cache', str(AUDIT / 'ask-cache'), '--persistent-state', str(AUDIT / 'ask.boltdb'),
                        '--refresh-externals=never', '--no-tty', '--color=false',
                        '--override-data', json.dumps({'chezmoi': {'username': 'as', 'homeDir': HOME, 'os': 'linux'}}),
                        'apply', '--exclude=scripts'], input='', text=True, capture_output=True)
check(asked.returncode != 0 and 'already exists' in asked.stdout + asked.stderr, 'omarchy apply did not ask about existing files')
for rel, text in mine.items():
    check((ask_home / rel).read_text() == text, f'omarchy apply overwrote existing {rel} without asking')
check('sanitize_hash' in entries['.config/worktrunk/config.toml']['contents'], 'worktrunk path filter changed')

# Scripts run without a prompt, so on Omarchy they only add: no MCP server is
# removed or replaced, and Claude settings gain keys without losing any.
mcp = entries['40-claude-mcp-sync.sh']['contents']
check('mcp remove' not in mcp and 'mcp get "$name"' in mcp, 'omarchy MCP sync removes or replaces servers')
settings_home = AUDIT / 'settings-home'
(settings_home / '.claude').mkdir(parents=True)
user_hook = {'matcher': '*', 'hooks': [{'type': 'command', 'command': 'user-hook'}]}
retired = {'hooks': [{'type': 'command', 'command': f'{settings_home}/.local/bin/pr-watch-hook'}]}
before = {'cleanupPeriodDays': 30, 'theme': 'dark', 'permissions': {'allow': ['Bash(ls)']},
          'hooks': {'PreToolUse': [user_hook], 'SessionStart': [retired]}}
(settings_home / '.claude' / 'settings.json').write_text(json.dumps(before))
settings_script = AUDIT / 'settings.sh'
settings_script.write_text(entries['42-claude-settings.sh']['contents'])
senv = dict(os.environ, HOME=str(settings_home))
first_run = run(['sh', str(settings_script)], env=senv).stdout
after = json.loads((settings_home / '.claude' / 'settings.json').read_text())
check(after['cleanupPeriodDays'] == 30 and after['theme'] == 'dark', 'omarchy settings: a user value changed')
check(after['hooks']['SessionStart'] == [retired] and after['hooks']['PreToolUse'][0] == user_hook,
      'omarchy settings: a user hook was removed or changed')
check(after['permissions']['allow'][0] == 'Bash(ls)' and len(after['permissions']['allow']) > 1, 'omarchy settings: allow rules not added')
check(any(h['command'].endswith('/shell-guard-hook') for e in after['hooks']['PreToolUse'] for h in e['hooks']),
      'omarchy settings: guard hook not added')
check('added to' in first_run, 'omarchy settings: additions not reported')
run(['sh', str(settings_script)], env=senv)
check(json.loads((settings_home / '.claude' / 'settings.json').read_text()) == after, 'omarchy settings: second run changed the file')

# Shared aliases: one file for zsh and Bash. On Omarchy a line appended once to
# ~/.bashrc sources it after Omarchy's own aliases; Omarchy's n() survives, the
# git aliases win, and the rest of ~/.bashrc is untouched.
bash_home = AUDIT / 'bash-home'
(bash_home / '.config' / 'shell').mkdir(parents=True)
(bash_home / '.config' / 'shell' / 'aliases.sh').write_text(entries['.config/shell/aliases.sh']['contents'])
omarchy_rc = ('source /dev/null  # stands in for Omarchy\'s rc\n'
              'ga() { echo omarchy-worktree; }\nn() { echo omarchy-n; }\nz() { :; }\nalias ls=\'eza -lh\'\n')
(bash_home / '.bashrc').write_text(omarchy_rc)
bash_script = AUDIT / 'bash-aliases.sh'
bash_script.write_text(entries['13-omarchy-bash-aliases.sh']['contents'])
benv = dict(os.environ, HOME=str(bash_home))
for _ in range(2):
    run(['sh', str(bash_script)], env=benv)
bashrc = (bash_home / '.bashrc').read_text()
check(bashrc.startswith(omarchy_rc) and bashrc.count('.config/shell/aliases.sh') == 2,
      f'bashrc source line not appended exactly once:\n{bashrc}')
probe = 'for a in g ga gc gco gl glo gp gst n j cw l la -; do printf "%s=%s\\n" "$a" "$(type -t -- "$a")"; done'
kinds = dict(line.split('=', 1) for line in run(
    ['bash', '-c', f'shopt -s expand_aliases; source "$HOME/.bashrc"; {probe}'], env=benv).stdout.split())
check(all(kinds[a] == 'alias' for a in ['g', 'ga', 'gc', 'gco', 'gl', 'glo', 'gp', 'gst', 'j', 'l', 'la', '-']),
      f'bash: shared aliases missing: {kinds}')
check(kinds['n'] == 'function', f"bash: Omarchy's n() was replaced: {kinds}")
check(run(['bash', '-c', 'shopt -s expand_aliases; source "$HOME/.bashrc"\nalias gst'], env=benv).stdout.strip()
      == "alias gst='git status'", 'bash: gst is not git status')
zsh_kinds = run(['zsh', '-f', '-c', 'z() { :; }; source $HOME/.config/shell/aliases.sh; '
                 'for a in gst ga n j l -; do print -r -- "$(whence -w -- $a)"; done'], env=benv).stdout.split('\n')
check(zsh_kinds[:6] == ['gst: alias', 'ga: alias', 'n: alias', 'j: alias', 'l: alias', '-: alias'],
      f'zsh: shared aliases wrong: {zsh_kinds}')
check("alias a='php artisan'" not in entries['.config/shell/aliases.sh']['contents'], 'personal zb14 got the work alias')

# Every Mac-only gate still holds: no zsh, launchd, Homebrew or Paseo targets.
for name in entries:
    check(not name.startswith(('Library', '.paseo', '.config/ghostty', '.config/zsh', '.config/1Password')),
          f'omarchy: Mac-only target {name}')
print('PASS: omarchy managed set, init defaults, asks before overwriting, add-only scripts, shared aliases, no removals or externals, AGENTS.md block, git include.')
print('Audit artifacts:', AUDIT)
