# Kids Exam Studio — Releases

This repository turns the **kids-exam** app into **one program file for Windows and one for Mac** that anyone can download and run. Nobody needs to install Python, set anything up or use a terminal. It also keeps the **version history**: every version is a GitHub Release with its files, checksums and security report.

## For users

1. Download the file for your computer:

   | Computer | Download (always the newest version) |
   |---|---|
   | **Windows** 10 / 11 | [KidsExamStudio-windows-x64.exe](../../releases/latest/download/KidsExamStudio-windows-x64.exe) |
   | **Mac with Apple chip** (M1, M2, M3 …) | [KidsExamStudio-macos-arm64.zip](../../releases/latest/download/KidsExamStudio-macos-arm64.zip) |
   | **Mac with Intel chip** | [KidsExamStudio-macos-x64.zip](../../releases/latest/download/KidsExamStudio-macos-x64.zip) |

   All versions, with their checksums and security reports, are on the [Releases page](../../releases).

   **Sharing the app?** Send people these download links. Copy them from this page: right-click a file name → *Copy link*. They always point to the newest version, so they never need updating.
2. Run it:
   - **Windows:** double-click the `.exe`. The first time, if Windows warns, click **More info → Run anyway**.
   - **Mac:** unzip, drag **Kids Exam Studio.app** into **Applications** and double-click it. The first time, macOS says it *could not verify* the app: click **Done**, then go to **System Settings → Privacy & Security → Open Anyway**.

   A small **Kids Exam Studio** window opens with six buttons: **Start app**, **Stop app**, **Update app**, **User guide**, **Security check** and **Quit**. It looks and works the same on Windows and Mac.
3. Click **Start app**. The app opens in your browser. The first time, create the admin account (there is no built-in password).

Updates: the app tells you when a new version is out, and **Update app** installs it. Students and results are kept. Full instructions are in **[USER_GUIDE.md](USER_GUIDE.md)**, which is also inside the app (**User guide** button).

## Windows and Mac: equal support

Every part of this project works on **both Windows and macOS**:

| | Windows | Mac |
|---|---|---|
| Release file | `KidsExamStudio-windows-x64.exe` (one file) | `KidsExamStudio-macos-arm64.zip` / `-macos-x64.zip` (one app) |
| Built and self-tested by | `release.yml` on `windows-latest` | `release.yml` on `macos-15` (Apple chip) and `macos-15-intel` |
| Checked on every PR by | `check.yml` → **windows-x64** | `check.yml` → **macos-arm64** |
| Update app | renames the running `.exe`, swaps in the new one, restarts | swaps the `.app` bundle in its folder, restarts |
| User data folder | `%LOCALAPPDATA%\KidsExamStudio` | `~/Library/Application Support/KidsExamStudio` |
| First-launch warning (unsigned) | SmartScreen: **More info → Run anyway** | Gatekeeper: **Done**, then **System Settings → Privacy & Security → Open Anyway** |
| Test build on your own computer | [RELEASING § 3.2](docs/RELEASING.md#32-on-windows) | [RELEASING § 3.1](docs/RELEASING.md#31-on-a-mac) |

**Rule for every change:** design it for both systems, test it on both (the PR check builds both), and document both in USER_GUIDE.md and docs/RELEASING.md.

## For the maintainer

| Task | Where |
|---|---|
| One-time setup of this repo on GitHub | [docs/RELEASING.md § 1](docs/RELEASING.md#1-one-time-setup) |
| Make a new release | [docs/RELEASING.md § 2](docs/RELEASING.md#2-make-a-release) |
| Test a build on your own Mac or Windows PC first | [docs/RELEASING.md § 3](docs/RELEASING.md#3-test-a-build-on-your-computer-before-releasing) |
| What the security gate checks | [docs/SECURITY_GATE.md](docs/SECURITY_GATE.md) |
| Fix a bad release / roll back | [docs/RELEASING.md § 5](docs/RELEASING.md#5-if-something-goes-wrong) |
| Version history | [CHANGELOG.md](CHANGELOG.md) and the [Releases page](../../releases) |

### How it works

```
kids-exam (source repo)
   │  release workflow checks out the chosen branch/tag
   ▼
build/stage.py          allow-list copy: only the app code, pages, questions and pictures
   ▼
security gates          kids-exam's own scanner + build/release_gate.py — any HIGH finding stops the release
   ▼
PyInstaller             Windows .exe (one file) + macOS .app (zipped) — Python and every module are inside
   ▼
self-test               each Windows and Mac build starts the server, runs admin setup, student sign-up and an exam page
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
| `.github/workflows/check.yml` | Pull-request check: gate, test build and self-test on **both** Windows and macOS. |
| `USER_GUIDE.md` | The only document that ships inside the app. |
| `ai-prompts/` | Prompt history of this repo. Never shipped. |

**Never shipped in a release:** ai-prompts, design documents, developer READMEs, scripts, `data/`, databases, keys, logs or any password. The packaging is an allow-list, and the gate fails the release if anything else gets in.
