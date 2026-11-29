# Kids Exam Studio — Releases

This repository turns the **kids-exam** app into **one program file** that anyone can download and run. Nobody needs to install Python, set anything up or use a terminal. It also keeps the **version history**: every version is a GitHub Release with its files, checksums and security report.

## For users

1. Open the **Releases** page of this repository and download the file for your computer:
   - **Windows:** `KidsExamStudio-windows-x64.exe`
   - **Mac with Apple chip:** `KidsExamStudio-macos-arm64.zip`
   - **Mac with Intel chip:** `KidsExamStudio-macos-x64.zip`
2. Run it. A small **Kids Exam Studio** window opens with six buttons: **Start app**, **Stop app**, **Update app**, **User guide**, **Security check** and **Quit**.
3. Click **Start app**. The app opens in your browser. The first time, create the admin account (there is no built-in password).

Updates: the app tells you when a new version is out, and **Update app** installs it. Students and results are kept. Full instructions are in **[USER_GUIDE.md](USER_GUIDE.md)**, which is also inside the app (**User guide** button).

## For the maintainer

| Task | Where |
|---|---|
| One-time setup of this repo on GitHub | [docs/RELEASING.md § 1](docs/RELEASING.md#1-one-time-setup) |
| Make a new release | [docs/RELEASING.md § 2](docs/RELEASING.md#2-make-a-release) |
| Test a build on your own Mac first | [docs/RELEASING.md § 3](docs/RELEASING.md#3-test-a-build-on-your-mac-before-releasing) |
| What the security gate checks | [docs/SECURITY_GATE.md](docs/SECURITY_GATE.md) |
| Fix a bad release / roll back | [docs/RELEASING.md § 5](docs/RELEASING.md#5-if-something-goes-wrong) |
| Version history | [CHANGELOG.md](CHANGELOG.md) and the Releases page |

### How it works

```
kids-exam (source repo)
   │  release workflow checks out the chosen branch/tag
   ▼
build/stage.py          allow-list copy: only the app code, pages, questions and pictures
   ▼
security gates          kids-exam's own scanner + build/release_gate.py — any HIGH finding stops the release
   ▼
PyInstaller             Windows .exe (one file) · macOS .app (zipped) — Python and every module are inside
   ▼
self-test               each build starts the server, runs admin setup, student sign-up and an exam page
   ▼
GitHub Release vX.Y.Z   apps + SHA256SUMS.txt + security-report.md
   ▲
Update app (in the Studio) reads the latest release, checks SHA-256, swaps itself, restarts
```

### What's in this repo

| Path | What it is |
|---|---|
| `studio/` | The Studio window and launcher. The web app runs inside it, so no terminal windows open. Also has the updater and the module security check. |
| `build/stage.py` | Copies only allow-listed files from kids-exam. |
| `build/release_gate.py` | Security assessment before release. |
| `build/kids_exam_studio.spec` | PyInstaller build recipe. |
| `build/make_icon.py`, `build/release_notes.py` | App icon and release-page text. |
| `.github/workflows/release.yml` | Builds and publishes a release. |
| `.github/workflows/check.yml` | Pull-request check: gate plus a test build. |
| `USER_GUIDE.md` | The only document that ships inside the app. |
| `ai-prompts/` | Prompt history of this repo. Never shipped. |

**Never shipped in a release:** ai-prompts, design documents, developer READMEs, scripts, `data/`, databases, keys, logs or any password. The packaging is an allow-list, and the gate fails the release if anything else gets in.
