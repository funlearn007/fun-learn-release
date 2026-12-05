# AI prompts — branch `linux-build`

- **Branch:** `linux-build`
- **Path:** `ai-prompts/15_linux-build_AI_Prompts.md`
- **Session ID:** `session_01MBxjN9pSfVy5dptcffDiZy`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*.


1. *(2026-12-05)*
> Add setup for linux build which can run on chromebook

## What was done

- Branch made from `release-1.4.0` (PR #14, not merged yet), so it builds on the 1.4.0 changes; merge #14 first.
- `release.yml`: two new builds, `linux-x64` on `ubuntu-22.04` and `linux-arm64` on `ubuntu-22.04-arm` (public repos
  only). Built on Ubuntu 22.04 (glibc 2.35) so they run on Chromebook Linux (Debian 12+) and older Linux PCs. Tk and a
  virtual display are installed, the self-test runs under `xvfb-run` with `FUN_LEARN_SELFTEST_TK=1`, and the release
  gets `FunLearn-linux-x64` and `FunLearn-linux-arm64` (one file each) plus their manifest checksums.
- `check.yml`: the same two Linux builds and self-tests on every PR, next to Windows and Mac.
- Self-test: new Tk check — loads the bundled Tk on every system; with `FUN_LEARN_SELFTEST_TK=1` it also opens and
  closes a hidden window. macOS/Linux self-test steps now print `selftest.txt` even when the test fails (`|| rc=$?`).
- Studio on Linux: on start it adds itself to the app launcher (`~/.local/share/applications/funlearnstudio.desktop`
  and icon), so on a Chromebook it appears under **Linux apps** after the first start from the Terminal; the entry
  follows the file if it is moved. Button and title labels drop emoji/symbols on Linux, where Tk shows them as boxes.
  Windows and Mac unchanged.
- Spec: ships `icon.png` in the Linux build for the launcher.
- Updater: already handled a plain Linux file (`FunLearn-linux-<arch>`); now tested.
- Docs: USER_GUIDE § 1 (Chromebook and Linux PC steps, which file via `uname -m`), § 8 data folder, § 9 problems;
  README (download table, three-system table); release notes (download rows, first-time steps); RELEASING (ruleset
  checks `linux-x64` / `linux-arm64`, § 3.3 local Linux/Chromebook build with uv, glibc note, § 5 runner and Tk rows,
  three-system rule); CHANGELOG 1.4.0 entry.

## How tested

- On an Ubuntu 22.04 ARM64 Linux machine (same as the `ubuntu-22.04-arm` runner) with Python 3.14:
  `build/stage.py --version 1.4.0 --platform linux-arm64` (fun-learn `main` cd266c3), `build/release_gate.py --online`
  PASSED (0 HIGH), PyInstaller build, then `FUN_LEARN_SELFTEST_TK=1 xvfb-run -a dist/FunLearnStudio --selftest`:
  SELFTEST PASSED (server, admin setup, sign-up, all categories and pictures, Tk window, integrity of 2803 files,
  modules, settings).
- Started the real window under Xvfb with a fresh home folder: window and buttons shown, launcher entry and icon
  written.
- Updater swap on Linux with a fake download: new file in place and executable, old copy removed by `cleanup_old`.
- `build/release_notes.py 1.4.0`: Linux rows and Chromebook steps shown. Workflows parse as YAML.
- Not yet tested on a real Chromebook or on x64: the PR's Check workflow builds and self-tests `linux-x64` and
  `linux-arm64`.
