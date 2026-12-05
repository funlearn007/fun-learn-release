# AI prompts — branch `release-1.3.0`

- **Branch:** `release-1.3.0`
- **Path:** `ai-prompts/13_release-1.3.0_AI_Prompts.md`
- **Session ID:** `session_01MBxjN9pSfVy5dptcffDiZy`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*.


1. *(2026-12-04)*
> create new release

## What was done

- Next version: **1.3.0** (latest published: 1.2.0, built from fun-learn `1c0bc238eca2`; new since then: Maths Olympiad
  category, Maths Quest game, Hindi for all Maths Olympiad questions, more World Flag Tour commentary).
- `build/stage.py`: the allow-list now includes `content/*/quest/*.yaml` (Maths Quest settings, villains and
  commentary). Without it a released app's Maths Quest would fall back to one level, five villains and no commentary.
- `CHANGELOG.md`: 1.3.0 entry (the release page's "What's new"). `USER_GUIDE.md`: the Maths Olympiad and the games.

## How tested

- `build/stage.py --source ../fun-learn` (fun-learn `main` b3fb6e8): 2798 files, exams bcc-grade5-6, flag-challenge,
  maths-olympiad; the quest settings and commentary are in; no scripts, prompts or developer docs (only USER_GUIDE.md).
- `build/release_gate.py --online` with pip-audit and Bandit: PASSED, 0 HIGH. fun-learn `security/scan.py` with current
  packages: 0 HIGH.
- The staged app (Flask test client): 3 categories load with no problems (Maths Olympiad 1120 questions), Maths Quest
  has 4 levels, 10 villains and its commentary; dashboard, Maths Olympiad, Maths Quest, World Flag Tour, scripts and
  pictures all answer 200.
- The PyInstaller builds and self-tests for Windows and both Macs run in the release workflow (and in the Check
  workflow of this PR).
