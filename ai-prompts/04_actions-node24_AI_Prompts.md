# AI prompts — branch `actions-node24`

- **Branch:** `actions-node24`
- **Path:** `ai-prompts/04_actions-node24_AI_Prompts.md`
- **Session ID:** `session_01MBxjNBKVwG25MjxkfHP1nf`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*; GitHub account names are shown as `<github-account>`.


1. *(2026-11-29)* *(condensed — the pasted annotations are summarised)*
> Tag ruleset created. Where are the exe and zip files.. 
>
> Also workflow run had few warnings: Annotations — 5 warnings and 1 notice: "Node.js 20 is deprecated. The following
> actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, actions/setup-python@v5,
> actions/upload-artifact@v4 [and actions/download-artifact@v4 in Publish release]."

## What was done

- Both workflows moved to the Node.js 24 versions: `actions/checkout@v6`, `actions/setup-python@v6`,
  `actions/upload-artifact@v7`, `actions/download-artifact@v8`. No other workflow change.
