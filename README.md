# Fun Learn Studio — Releases

This repository turns the **fun-learn** app into **one program file for Windows, one for Mac and one for Chromebooks / Linux** that anyone can download and run. Nobody needs to install Python or set anything up (Chromebook and Linux: one Terminal line the first time). It also keeps the **version history**: every version is a GitHub Release with its files, checksums and security report.

## For users

1. Download the file for your computer:

   | Computer | Download (always the newest version) |
   |---|---|
   | **Windows** 10 / 11 | [FunLearn-windows-x64.exe](../../releases/latest/download/FunLearn-windows-x64.exe) |
   | **Mac with Apple chip** (M1, M2, M3 …) | [FunLearn-macos-arm64.zip](../../releases/latest/download/FunLearn-macos-arm64.zip) |
   | **Mac with Intel chip** | [FunLearn-macos-x64.zip](../../releases/latest/download/FunLearn-macos-x64.zip) |
   | **Chromebook / Linux PC**, Intel or AMD (`uname -m` → `x86_64`) | [FunLearn-linux-x64](../../releases/latest/download/FunLearn-linux-x64) |
   | **Chromebook / Linux PC**, ARM (`uname -m` → `aarch64`) | [FunLearn-linux-arm64](../../releases/latest/download/FunLearn-linux-arm64) |

   All versions, with their checksums and security reports, are on the [Releases page](../../releases).

   **Sharing the app?** Send people these download links. Copy them from this page: right-click a file name → *Copy link*. They always point to the newest version, so they never need updating.
2. Run it:
   - **Windows:** double-click the `.exe`. The first time, if Windows warns, click **More info → Run anyway**.
   - **Mac:** unzip, drag **Fun Learn Studio.app** into **Applications** and double-click it. The first time, macOS says it *could not verify* the app: click **Done**, then go to **System Settings → Privacy & Security → Open Anyway**.
   - **Chromebook:** turn on Linux (**Settings → About ChromeOS → Developers → Linux development environment → Set up**), drag the file from **Downloads** to **Linux files** in the Files app, then in the **Terminal** app: `chmod +x FunLearn-linux-x64 && ./FunLearn-linux-x64`. From then on it's in the Launcher under **Linux apps**, and it opens in Chrome.
   - **Linux PC:** the same Terminal line; then it's in your applications menu.

   A small **Fun Learn Studio** window opens with six buttons: **Start app**, **Stop app**, **Update app**, **User guide**, **Security check** and **Quit**. It looks and works the same on Windows, Mac and Chromebook / Linux.
3. Click **Start app**. The app opens in your browser. The first time, create the admin account (there is no built-in password).

Updates: the app tells you when a new version is out, and **Update app** installs it. Students and results are kept. Full instructions are in **[USER_GUIDE.md](USER_GUIDE.md)**, which is also inside the app (**User guide** button).

## Windows, Mac and Chromebook / Linux: equal support

Every part of this project works on **Windows, macOS and Linux** (Linux includes Chromebooks with Linux turned on):

| | Windows | Mac | Chromebook / Linux |
|---|---|---|---|
| Release file | `FunLearn-windows-x64.exe` (one file) | `FunLearn-macos-arm64.zip` / `-macos-x64.zip` (one app) | `FunLearn-linux-x64` / `-linux-arm64` (one file) |
| Built and self-tested by | `release.yml` on `windows-latest` | `release.yml` on `macos-15` (Apple chip) and `macos-15-intel` | `release.yml` on `ubuntu-22.04` and `ubuntu-22.04-arm` with a portable Python, so it runs on glibc 2.28+ (every Chromebook Linux, Debian 10+, Ubuntu 20.04+); checked by `build/check_glibc.py` and a self-test inside Debian 10 |
| Checked on every PR by | `check.yml` → **windows-x64** | `check.yml` → **macos-arm64** | `check.yml` → **linux-x64**, **linux-arm64** (self-test also opens a Tk window on a virtual display) |
| Update app | renames the running `.exe`, swaps in the new one, restarts | swaps the `.app` bundle in its folder, restarts | renames the running file, swaps in the new one, restarts |
| User data folder | `%LOCALAPPDATA%\FunLearnStudio` | `~/Library/Application Support/FunLearnStudio` | `~/.local/share/FunLearnStudio` |
| First launch | SmartScreen: **More info → Run anyway** | Gatekeeper: **Done**, then **System Settings → Privacy & Security → Open Anyway** | Terminal: `chmod +x` and start once; the app then adds itself to the launcher (`~/.local/share/applications`) |
| Test build on your own computer | [RELEASING § 3.2](docs/RELEASING.md#32-on-windows) | [RELEASING § 3.1](docs/RELEASING.md#31-on-a-mac) | [RELEASING § 3.3](docs/RELEASING.md#33-on-linux-or-a-chromebook) |

**Rule for every change:** design it for all three systems, test it on all (the PR check builds Windows, Mac and Linux), and document all in USER_GUIDE.md and docs/RELEASING.md.

## For the maintainer

| Task | Where |
|---|---|
| One-time setup of this repo on GitHub | [docs/RELEASING.md § 1](docs/RELEASING.md#1-one-time-setup) |
| Make a new release | [docs/RELEASING.md § 2](docs/RELEASING.md#2-make-a-release) |
| Test a build on your own Mac, Windows PC or Linux / Chromebook first | [docs/RELEASING.md § 3](docs/RELEASING.md#3-test-a-build-on-your-computer-before-releasing) |
| What the security gate checks | [docs/SECURITY_GATE.md](docs/SECURITY_GATE.md) |
| Fix a bad release / roll back | [docs/RELEASING.md § 5](docs/RELEASING.md#5-if-something-goes-wrong) |
| Version history | [CHANGELOG.md](CHANGELOG.md) and the [Releases page](../../releases) |

### How it works

```
fun-learn (source repo)
   │  release workflow checks out the chosen branch/tag
   ▼
build/stage.py          allow-list copy: only the app code, pages, questions and pictures
   ▼
security gates          fun-learn's own scanner + build/release_gate.py — any HIGH finding stops the release
   ▼
PyInstaller             Windows .exe + macOS .app (zipped) + Linux file (x64, arm64) — Python and every module are inside
   ▼
self-test               each Windows, Mac and Linux build starts the server, runs admin setup, student sign-up and an exam page
   ▼
GitHub Release vX.Y.Z   apps + SHA256SUMS.txt + security-report.md
   ▲
Update app (in the Studio) reads the latest release, checks SHA-256, swaps itself, restarts
```

### What's in this repo

| Path | What it is |
|---|---|
| `studio/` | The Studio window and launcher. The web app runs inside it, so no terminal windows open. Also has the updater and the module security check. |
| `build/stage.py` | Copies only allow-listed files from fun-learn. |
| `build/release_gate.py` | Security assessment before release. |
| `build/fun_learn_studio.spec` | PyInstaller build recipe. |
| `build/make_icon.py`, `build/release_notes.py` | App icon and release-page text. |
| `.github/workflows/release.yml` | Builds and publishes a release. |
| `.github/workflows/check.yml` | Pull-request check: gate, test build and self-test on Windows, macOS **and** Linux. |
| `USER_GUIDE.md` | The only document that ships inside the app. |
| `ai-prompts/` | Prompt history of this repo. Never shipped. |

**Never shipped in a release:** ai-prompts, design documents, developer READMEs, scripts, `data/`, databases, keys, logs or any password. The packaging is an allow-list, and the gate fails the release if anything else gets in.
