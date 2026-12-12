{{ if eq .kind "omarchy" -}}
**Shell note (Bash on Arch Linux, GNU tools)**
- GNU `sed -i 's/a/b/' file` edits in place with no suffix argument; use a short Python script for multi-line edits.
- Run `git rev-parse --short <revision>` once per revision; two revisions fail with `Needed a single revision`.
- Prefer `rg`, `fd`, `jq`, `yq`, `ast-grep` over `grep`/`find`/`sed`. Call `ast-grep` by its full name.
- Interactive Omarchy shells alias `ls` to `eza` and `cd` to zoxide; use `command ls` when parsing listings.
- Packages come from pacman (`omarchy pkg add <name>`, which needs sudo, so ask first); mise holds language runtimes only.
{{ else -}}
**zsh shell note**
- zsh does not word-split an unquoted `$VAR`: `cmd $FILES` passes one argument. Use an array (`files=(a b); cmd "${files[@]}"`) or a loop.
- In zsh, use `${VAR}:path` instead of `$VAR:path`; zsh treats the colon as a modifier.
- Run `git rev-parse --short <revision>` once per revision; two revisions fail with `Needed a single revision`.
- BSD `sed -i` needs `sed -i ''`; avoid GNU-only escapes and use a short Python script for multi-line edits.
- Prefer `rg`, `fd`, `jq`, `yq`, `ast-grep` over `grep`/`find`/`sed`. Call `ast-grep` by its full name; the `sg` shim is not it.
- Quote glob arguments (`--include='*.php'`, `'*.log'`); zsh aborts with `no matches found` before the command runs.
- Test strings with `[ "$a" = "$b" ]`; an unquoted `==` is expanded by zsh and fails with `== not found`.
- Do not name a function after an alias (`g`, `gc`); zsh fails with `defining function based on alias`. Use `unalias` first or pick another name.
- Use `/bin/ls` or `command ls` when parsing listings.
- `KSH_ARRAYS` also disables `$VAR:x`, but changes array indexing and expansion globally.
{{ end -}}
