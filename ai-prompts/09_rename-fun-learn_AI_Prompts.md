# AI prompts — branch `rename-fun-learn`

- **Branch:** `rename-fun-learn`
- **Path:** `ai-prompts/09_rename-fun-learn_AI_Prompts.md`
- **Session ID:** `session_01MBxjN7QK3H41mF9k5wmbbh`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*; GitHub account names are shown as `<github-account>`.


1. *(≈ 2026-12-01 02:00 UTC — given for the app repository; this repository is changed to match)*
> now change Kids Exam Studio to Fun Learn Studio.. Kids Exam get replaces with Fun Learn.. in app and in file name , scripts etc.

   Answers to Claude's questions: update both repositories (the app and this release repository); rename the app
   repository from kids-exam to fun-learn.

## What was done

- Names: window, Mac app (`Fun Learn Studio.app`), Windows program (`FunLearnStudio.exe` in the build), user guide,
  README, docs, workflows; `build/fun_learn_studio.spec`, `studio/fun_learn_studio.py`; source repository default
  `<owner>/fun-learn`.
- Data kept: the data folder is now `FunLearnStudio`; the first start moves the old `KidsExamStudio` folder there
  (only while no other copy runs; if the move fails the old folder stays in use). The app renames `kids_exam.db` to
  `fun_learn.db`. Settings: `FUN_LEARN_*` (old `KIDS_EXAM_*` still read). A Mac app updated from the old version
  is renamed to `Fun Learn Studio.app`.
- Older app source still builds: stage, spec and gate accept `fun_learn/` or `kids_exam/`; the studio imports either.
  `LEGACY_PREFIX: KidsExamStudio` stays so v1.0.0 copies can still update.
- Fix: the package now includes `content/*/tour.json` (World Flag Tour) and optional `content/*/sounds/` recordings.
- Checked: stage + release gate + self-test (from source) pass for the renamed app and for an old kids_exam version;
  the data-folder move was tested.
