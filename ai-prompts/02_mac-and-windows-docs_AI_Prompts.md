# AI prompts — branch `mac-and-windows-docs`

- **Branch:** `mac-and-windows-docs`
- **Path:** `ai-prompts/02_mac-and-windows-docs_AI_Prompts.md`
- **Session ID:** `session_01MBxjNBKVwG25MjxkfHP1nf`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*; GitHub account names are shown as `<github-account>`.


1. *(2026-11-29)*
> it supposed to be both for windows and Mac.. please update memory for entire project.. All design/release should consider about Mac and Windows.. update Readme .. instructions accordingly

## What was done

- `check.yml`: the PR check now builds and self-tests the real app on **Windows and macOS** (was a Linux test copy),
  as two checks: `Check / windows-x64` and `Check / macos-arm64`.
- `README.md`: "Windows and Mac: equal support" table (release files, builds, PR checks, update method, data folder,
  first-launch warning, local test build) and the rule that every change is designed, tested and documented for both.
- `docs/RELEASING.md`: both systems in the intro, branch protection requires both checks, after-release test on both,
  local test build for Mac (3.1) **and** Windows (3.2), "only one system built" troubleshooting, Windows+Mac rule
  in "Changing this repo".
- `USER_GUIDE.md`: says it works on Windows and Mac; Windows troubleshooting (no permission in Program Files, antivirus).
- PR template: separate Windows and Mac checkboxes.
