# AI prompts — branch `ruleset-instructions`

- **Branch:** `ruleset-instructions`
- **Path:** `ai-prompts/03_ruleset-instructions_AI_Prompts.md`
- **Session ID:** `session_01MBxjNBKVwG25MjxkfHP1nf`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*; GitHub account names are shown as `<github-account>`.


1. *(2026-11-29)*
> 2. Instructions were not clear..   <repo> Settings --> Branches --> Ruleset  --> Ruleset Name : firstrule,  Enforcement Status: Active,  Bypass list: Repository Admin,   Target branches : main,  Branch rules -- > restrict deletion, require status check to pass -->  Windows-x64 (GitHub Actions).. macos-arm64 (Github Actions). 
> 3. Created release and run workflow completed successfully ..

## What was done

- `docs/RELEASING.md` §1.2 rewritten as click-by-click steps: Actions (no change), pull-request merge options,
  branch ruleset for `main` (field by field, as on GitHub's screen: name, enforcement, bypass, target, rules incl.
  the two status checks windows-x64 / macos-arm64), and an optional tag ruleset protecting `v*` release tags.
