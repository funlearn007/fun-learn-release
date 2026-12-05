# AI prompts — branch `linux-portable`

- **Branch:** `linux-portable`
- **Path:** `ai-prompts/16_linux-portable_AI_Prompts.md`
- **Session ID:** `session_01MBxjN9pSfVy5dptcffDiZy`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*.


1. *(2026-12-05)*
> release was successfull.. error while trying to start the app.
> [PYI-521:ERROR] Failed to load Python shared library '/tmp/_MEI00000208g1mqfu/libpython3.14.so.1.0': /lib/x86_64-linux-gnu/libm.so.6: version `GLIBC_2.35' not found (required by /tmp/_MEI00000208g1mqfu/libpython3.14.so.1.0)

## What was done

- Cause: the Linux builds used `setup-python`'s Python, built for the runner's glibc 2.35, and PyInstaller also packed
  the runner's `libgcc_s` (needs glibc 2.35). Chromebooks with an older Linux have an older glibc.
- `release.yml` / `check.yml` (Linux): Python 3.14 from uv (python-build-standalone: needs glibc 2.17, Tk built in)
  instead of `setup-python`; no apt Tk packages needed any more (only xvfb).
- `build/fun_learn_studio.spec`: leaves `libgcc_s` out on Linux (every Linux has its own).
- New `build/check_glibc.py`: reads every library packed in the Linux app and fails if any needs glibc newer than 2.28.
- New workflow step **Runs on older Linux**: runs `check_glibc.py` and the app's self-test inside Debian 10
  (`debian:buster-slim`, glibc 2.28).
- Docs: CHANGELOG 1.4.1, README, USER_GUIDE (Linux PC versions), RELEASING § 3.3 (why uv's Python, how to check) and
  § 5 (two new rows). `.gitignore`: `selftest*.txt`.

## How tested

- Ubuntu 22.04 ARM64: the 1.4.0-style build fails `check_glibc.py` (`libgcc_s.so.1 needs glibc 2.35`); with the spec
  change it passes (newest glibc needed 2.17).
- Stage 1.4.1 (fun-learn cd266c3), release gate `--online` PASSED (0 HIGH), PyInstaller build,
  `FUN_LEARN_SELFTEST_TK=1 xvfb-run … --selftest`: SELFTEST PASSED including the Tk window.
- The Debian 10 self-test (Docker) and the x64 build run in this PR's Check workflow (no Docker on the test machine).
