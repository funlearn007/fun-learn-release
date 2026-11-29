# AI prompts — branch `download-links`

- **Branch:** `download-links`
- **Path:** `ai-prompts/05_download-links_AI_Prompts.md`
- **Session ID:** `session_01MBxjNBKVwG25MjxkfHP1nf`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*; GitHub account names are shown as `<github-account>`.


1. *(2026-11-29)*
> where is the exe and zip file?

2. *(2026-11-29)* — answer to "Want me to add these direct links to the README and the user guide, through a branch and PR as usual?"
> yes

## What was done

- `README.md` and `USER_GUIDE.md`: download table with direct links to the newest Windows `.exe` and Mac `.zip`
  files, written as relative links (`../../releases/latest/download/…`) that GitHub turns into the real address,
  so no account name is stored in the repo; link to the Releases page; "which Mac do I have?" tip; sharing tip.
- `studio/kids_exam_studio.py`: the in-app User guide shows those links as full, clickable addresses (filled in from
  `build_info.json`, which the release workflow writes), shows tables as rows, and hides `*italic*` asterisks.
- `build/release_notes.py`: the release page's download table links each file directly (repository name from
  `GITHUB_REPOSITORY` at publish time).

## Follow-up

3. *(2026-11-29)*
> Apple could not verify “Kids Exam Studio” is free of malware that may harm your Mac or compromise your privacy.

- macOS 15+ no longer lets right-click → Open bypass Gatekeeper. `USER_GUIDE.md` (Mac steps), `README.md`,
  `build/release_notes.py` and `docs/RELEASING.md` now give the current steps: **Done** → **System Settings →
  Privacy & Security → Open Anyway** (one time), plus an optional one-line Terminal alternative.
