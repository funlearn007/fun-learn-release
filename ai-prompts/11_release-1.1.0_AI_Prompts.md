# AI prompts — branch `release-1.1.0`

- **Branch:** `release-1.1.0`
- **Path:** `ai-prompts/11_release-1.1.0_AI_Prompts.md`
- **Session ID:** `session_01MBxjN7QK3H41mF9k5wmbbh`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*; GitHub account names are shown as `<github-account>`.


1. *(≈ 2026-12-01 05:20 UTC)*
> create the new release files in fun-learn-release  with latest code.. ensure not use to Kids Exam

## What was done

- Release 1.1.0 prepared (built from fun-learn main, which has everything up to PR #18).
- No "Kids Exam" in anything users see or download: no more copies of the downloads under the old `KidsExamStudio-…`
  names (`LEGACY_PREFIX` empty — version 1.0.0 is downloaded once by hand), release notes, user guide and changelog
  reworded. The build only accepts the current app (`fun_learn`); the old-source fallbacks are gone.
- Kept on purpose (invisible): moving an older version's data folder and database to the new names, so nobody loses
  students or results.
- CHANGELOG 1.1.0: everything new since 1.0.1.
