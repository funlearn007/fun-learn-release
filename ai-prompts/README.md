# AI prompts

The prompts given to the AI assistant for each branch are saved here, one file per branch, added on that branch so
they arrive on `main` together with the code they produced.

**File name:** `NN_<branch>_AI_Prompts.md` — `NN` is a running number in the order the work was done
(01, 02, …; a `/` in a branch name becomes `-`). The next branch takes the next free number.

**Top of every file:**

```
# AI prompts — branch `<branch>`

- **Branch:** `<branch>`
- **Path:** `ai-prompts/NN_<branch>_AI_Prompts.md`
- **Session ID:** `session_…`
```

Then each prompt, numbered in the order it was given, verbatim (typos included) unless marked *(condensed)*,
with its time (UTC) where known. No e-mail addresses, tokens, passwords or GitHub account names in these files.

This folder is never part of a release: `build/stage.py` copies only allow-listed app files, and the release gate fails if anything else gets in.
