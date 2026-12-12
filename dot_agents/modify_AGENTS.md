{{- /* chezmoi:modify-template */ -}}
{{- /*
  Omarchy keeps one instruction file for every coding agent, ~/.agents/AGENTS.md,
  and links ~/.claude/CLAUDE.md (and Codex, Pi, OpenCode, ...) to it. The file is
  the user's: shdots owns only the block between the two markers below and
  leaves every other byte as it found it, so hand-written notes and anything
  Omarchy writes survive each apply. Ignored on every kind but omarchy
  (.chezmoiignore.tmpl); Macs render ~/.claude/CLAUDE.md instead.
*/ -}}
{{- $begin := "<!-- shdots:begin (managed by chezmoi from shdots; edit outside these markers) -->" -}}
{{- $end := "<!-- shdots:end -->" -}}
{{- $block := printf "%s\n%s\n%s" $begin (includeTemplate "ai-baseline.md" . | trim) $end -}}
{{- $current := .chezmoi.stdin -}}
{{- $hasBegin := contains $begin $current -}}
{{- $hasEnd := contains $end $current -}}
{{- if and $hasBegin $hasEnd -}}
{{-   $before := first (splitList $begin $current) -}}
{{-   $after := rest (splitList $end $current) | join $end -}}
{{-   if or (ne (len (splitList $begin $current)) 2) (ne (len (splitList $end $current)) 2) (contains $end $before) -}}
{{-     fail "~/.agents/AGENTS.md has duplicate or out-of-order shdots markers; fix them by hand" -}}
{{-   end -}}
{{-   printf "%s%s%s" $before $block $after -}}
{{- else if or $hasBegin $hasEnd -}}
{{-   fail "~/.agents/AGENTS.md has only one shdots marker; fix it by hand" -}}
{{- else if eq (trim $current) "" -}}
{{-   printf "%s\n" $block -}}
{{- else -}}
{{-   printf "%s\n\n%s\n" (regexReplaceAll "\n+$" $current "") $block -}}
{{- end -}}
