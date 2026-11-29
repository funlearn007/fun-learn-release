# AI prompts — branch `fun-learn-file-names`

- **Branch:** `fun-learn-file-names`
- **Path:** `ai-prompts/07_fun-learn-file-names_AI_Prompts.md`
- **Session ID:** `session_01MBxjNBKVwG25MjxkfHP1nf`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*; GitHub account names are shown as `<github-account>`.


1. *(2026-11-29)*
> even exe/zip supposed to name similar to fun-learn not KidsExamStudio

## What was done

- Download files renamed: `FunLearn-windows-x64.exe`, `FunLearn-macos-arm64.zip`, `FunLearn-macos-x64.zip`
  (`ASSET_PREFIX` in `studio/appinfo.py` and `release.yml`). Update app looks for the new names.
- Compatibility: each release also attaches the same files under the old `KidsExamStudio-…` names
  (`LEGACY_PREFIX` in `release.yml`), so v1.0.0 copies can still update; to be switched off later.
- The data folder keeps the name `KidsExamStudio`, so nobody loses students or results.
- README, USER_GUIDE, docs and release notes use the new names. Built on `download-links` (same lines).
