# Releasing Fun Learn Studio

Everything needed to set up this repository and publish versions of the app.

**Every release is for both Windows and Mac.** The workflow builds, tests and publishes both together. If either one fails, nothing is published. Every change to this repo is checked on both before it can be merged.

- [1. One-time setup](#1-one-time-setup)
- [2. Make a release](#2-make-a-release)
- [3. Test a build on your computer before releasing](#3-test-a-build-on-your-computer-before-releasing) (Mac or Windows)
- [4. Versions and history](#4-versions-and-history)
- [5. If something goes wrong](#5-if-something-goes-wrong)
- [6. Optional: code signing](#6-optional-code-signing-fewer-warnings-for-users)
- [7. Changing this repo](#7-changing-this-repo)

---

## 1. One-time setup

### 1.1 Create the repository on GitHub

Use the **same GitHub account as fun-learn**. Run this from the folder that holds this repo, after `gh auth switch` to that account if you use more than one:

    gh repo create fun-learn-release --public --source . --remote origin
    git push -u origin main

The repository must be **public**. Users then download releases and **Update app** works without any login. Only the release machinery lives here. The app source can stay private (see 1.3).

> Note: anything inside a released app (code, pages, questions) can be unpacked by someone determined. Don't put anything in fun-learn that must stay secret.

### 1.2 Repository settings (GitHub → Settings)

**a) Actions:** nothing to change. Leave **Settings → Actions → General → Workflow permissions** on the default (*Read*). The release job asks for write access itself, only to create the release.

**b) Pull requests:** in **Settings → General → Pull Requests**, tick **Allow merge commits** and **Allow squash merging**. This matches fun-learn: every commit stays trackable.

**c) Protect `main` with a ruleset:** go to **Settings → Branches → Add branch ruleset**. On some accounts it's **Settings → Rules → Rulesets → New ruleset → New branch ruleset**.

| Field | Set to |
|---|---|
| **Ruleset Name** | any name, e.g. `firstrule` |
| **Enforcement status** | **Active** |
| **Bypass list** | **Add bypass → Repository admin**, then set it to **For pull requests only** (the ⋯ menu next to it). The admin can still merge a PR in an emergency, but **nobody can change `main` directly** — not by `git push`, and not with the website's *Add file* / *Edit* / *Create security policy* buttons. With **Always allow**, those website edits go straight onto `main` without a PR. |
| **Target branches** | **Add target → Include by pattern → `main`** (or **Include default branch**) |
| **Branch rules** (tick these) | ☑ **Restrict deletions** |
| | ☑ **Require a pull request before merging**. Required approvals can stay **0** when you work alone. |
| | ☑ **Require status checks to pass**, then **Add checks**: type `windows-x64` and pick **windows-x64 (GitHub Actions)**, then type `macos-arm64` and pick **macos-arm64 (GitHub Actions)** |
| | ☑ **Block force pushes** |

Click **Create**. From then on, nothing can be merged into `main` unless the Windows **and** Mac test builds pass.

> The checks only appear in the **Add checks** search after they have run once. Open a PR first, or run **Actions → Check → Run workflow**.

> Something already went onto `main` without a PR? Bring it under the rules: make a branch, review or fix the change
> there, and merge it through a PR (with its `ai-prompts` file if an assistant helped), so the history shows why.

**d) Protect release tags (optional, recommended):** go to **Settings → Rules → Rulesets → New ruleset → New tag ruleset**. Settings: Name `release-tags`, **Active**, bypass **Repository admin**, target **Include by pattern → `v*`**, and tick **Restrict deletions** and **Restrict updates**. This stops anyone from deleting or moving a published version's tag, so the version history stays intact.

### 1.3 Let the workflow read fun-learn

**If fun-learn is public**, there is nothing to do.

**If fun-learn is private**, give the workflow a read-only token:

1. GitHub → your avatar → **Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**.
   - **Repository access:** *Only select repositories* → **fun-learn**.
   - **Permissions:** *Contents → Read-only*. Nothing else.
   - **Expiration:** up to 1 year. Put a reminder in your calendar.
2. In **fun-learn-release → Settings → Secrets and variables → Actions → New repository secret**:
   - Name: `SOURCE_REPO_TOKEN`
   - Value: the token.

The token is stored only in GitHub's encrypted secrets. It is never written into a file, log or release.

### 1.4 Optional repository variables

**Settings → Secrets and variables → Actions → Variables**:

| Variable | Default when not set | Use |
|---|---|---|
| `SOURCE_REPO` | `<this account>/fun-learn` | Set it if the source repo has another name. |
| `SOURCE_REF` | `main` | Branch built by tag pushes and PR checks. |

---

**e) Private vulnerability reporting:** in **Settings → Code security** (on some accounts **Settings → Advanced Security**),
turn on **Private vulnerability reporting**. `SECURITY.md` tells people to use it (**Security → Report a vulnerability**),
so reports never appear in public issues.

## 2. Make a release

### 2.1 Before you start

1. All the fun-learn changes you want are **merged into fun-learn `main`**.
2. Add the release notes to **`CHANGELOG.md`** in this repo, on a branch and merged through a PR, **before** you start
   the release (2.2). The release page takes its **What's new** text from `CHANGELOG.md` on `main` at the moment the
   release runs. If the entry isn't merged yet, the page says *"No changelog entry for this version"*.

   The commands are the same in **Terminal (Mac)** and **PowerShell (Windows)**. Run them in this repo's folder.

   **a) Make a branch from the latest `main`.** `git status` must show nothing to commit; if it does, commit or finish
   that work first.

       git status
       git switch main
       git pull
       git switch -c release-1.4.0

   **b) Add the new version at the top of `CHANGELOG.md`** (newest first). Use exactly this heading form — `## `,
   the version, ` — `, the date:

       ## 1.4.0 — 2026-12-05

       - Flag Challenge: 40 new "flag by description" questions
       - Fix: read-aloud voice choice is remembered

   If an AI assistant helped, also save its prompts in `ai-prompts/NN_<branch>_AI_Prompts.md` (see section 7).

   **c) Commit with a description and push the branch.** The commit message says what changed, why, and how it was
   checked:

       git add CHANGELOG.md
       git commit -m "Release notes for 1.4.0" -m "What: CHANGELOG entry for 1.4.0. Why: the release page shows it as What's new. How tested: read it on the PR's Files changed tab."
       git push -u origin release-1.4.0

   **d) Open the pull request.** On the website click **Compare & pull request** (or **Pull requests → New pull
   request**, base `main`), write what changed, why and how it was tested, and click **Create pull request**. Or:

       gh pr create --base main --title "Release notes for 1.4.0" --body "What: CHANGELOG entry for 1.4.0. Why: release page notes. How tested: checked the text."

   **e) Merge it when the checks pass.** Wait until **windows-x64** and **macos-arm64** are green on the PR, then click
   **Merge pull request → Confirm merge** (and **Delete branch**). Or:

       gh pr merge --merge --delete-branch

   **f) Update your copy of `main`:**

       git switch main
       git pull

   Now start the release (2.2). The version you type there must be the one in the new heading.

### 2.2 Start the release

**Option A: from the GitHub website (easiest)**

1. **fun-learn-release → Actions → Release → Run workflow**.
2. **Version:** `1.2.0`. It must be newer than the latest release.
3. **fun-learn branch, tag or commit:** leave `main`, or enter a tag such as `v1.2.0` if you tag fun-learn too.
4. Click **Run workflow**.

**Option B: by pushing a tag** (builds `SOURCE_REF`, default `main`)

    git switch main && git pull
    git tag v1.2.0
    git push origin v1.2.0

### 2.3 What happens (about 10–20 minutes)

| Step | Job | Stops the release when… |
|---|---|---|
| Version check | Security gate | the version isn't `X.Y.Z`, already exists, or isn't newer than the latest |
| fun-learn's own scanner (`security/scan.py`) | Security gate | it reports any HIGH finding |
| `build/stage.py` (allow-list copy) | Security gate | the source isn't a fun-learn checkout |
| `build/release_gate.py --online` | Security gate | any HIGH finding (see [SECURITY_GATE.md](SECURITY_GATE.md)) |
| PyInstaller build on Windows, Mac (Apple chip), Mac (Intel) | Build | the build fails, or Tk is missing |
| Self-test of every build | Build | the server doesn't start, or admin setup, sign-up, pages, pictures or integrity fail |
| GitHub Release `v1.2.0` | Publish | — |

The finished release has:

- `FunLearn-windows-x64.exe`
- `FunLearn-macos-arm64.zip`
- `FunLearn-macos-x64.zip`
- `SHA256SUMS.txt`: checksums of the apps, plus each build's file manifest. **Update app** and **Security check** use it.
- `security-report.md`: the gate's report. It contains rule names and file lines only, never secret values.

### 2.4 After the release

- Try it on **both** systems. Download the Windows `.exe` on a Windows PC and the Mac `.zip` on a Mac. On each: **Start app**, log in, then **Security check**. **Official copy** should say it matches.
- When you can, check **Update app** on both too. Keep an older version on each computer, release a newer one, then click **Update app**.
- Users with an older version see **★ Version 1.2.0 is available** the next time they open the Studio.

---

## 3. Test a build on your computer before releasing

Optional, but quick. Each computer can only build its own kind of app: a Mac builds the Mac app, Windows builds the `.exe`. The release workflow always builds both. Run the commands in this repo's folder. They use their own `.venv-build` folder and change nothing in fun-learn.

### 3.1 On a Mac

    python3.14 -m venv .venv-build
    source .venv-build/bin/activate
    pip install -r ../fun-learn/scripts/requirements.txt -r build/requirements-build.txt

    python build/stage.py --source ../fun-learn --version 0.0.1 --platform macos-arm64
    python build/release_gate.py --online --report security-report.md
    python build/make_icon.py
    pyinstaller --noconfirm build/fun_learn_studio.spec
    "dist/Fun Learn Studio.app/Contents/MacOS/FunLearnStudio" --selftest selftest.txt; cat selftest.txt
    open "dist/Fun Learn Studio.app"

For an Intel Mac, use `--platform macos-x64`.

### 3.2 On Windows

Install Python 3.14 from python.org first (tick *Add python.exe to PATH*). Then in **PowerShell**:

    py -3.14 -m venv .venv-build
    .venv-build\Scripts\python -m pip install -r ..\fun-learn\scripts\requirements.txt -r build\requirements-build.txt

    .venv-build\Scripts\python build\stage.py --source ..\fun-learn --version 0.0.1 --platform windows-x64
    .venv-build\Scripts\python build\release_gate.py --online --report security-report.md
    .venv-build\Scripts\python build\make_icon.py
    .venv-build\Scripts\python -m PyInstaller --noconfirm build\fun_learn_studio.spec
    Start-Process dist\FunLearnStudio.exe -ArgumentList "--selftest","$PWD\selftest.txt" -Wait; Get-Content selftest.txt
    .\dist\FunLearnStudio.exe

`--selftest` writes its result to `selftest.txt`, because the Windows app has no console window.

### 3.3 Run from source (either system)

To run the Studio straight from source without building:

    python studio/fun_learn_studio.py --source build/stage

`build/stage/`, `build/work/`, `dist/`, `.venv-build/` and the reports are git-ignored.

A local test copy says **"not built by the release workflow"** when you click **Update app**. That's expected: only workflow builds know where updates come from.

---

## 4. Versions and history

- **Version numbers:** `MAJOR.MINOR.PATCH`.
  - **PATCH** (1.2.**1**): fixes or corrected questions.
  - **MINOR** (1.**3**.0): new questions, categories or features.
  - **MAJOR** (**2**.0.0): big changes, for example to the database.
- **History:** every release stays on the Releases page with its files, its source commit and its security report. `CHANGELOG.md` keeps the readable list. Tags `vX.Y.Z` mark the exact commit of this repo used for each release.
- **Which fun-learn code is in a release?** The release page says *Built from app source commit `abc123…`*. You can also open the app's **Security check**.
- **Download file names:** `FunLearn-windows-x64.exe`, `FunLearn-macos-arm64.zip` and `FunLearn-macos-x64.zip` (prefix `ASSET_PREFIX` in `studio/appinfo.py` and `release.yml`, which must match). From 1.2.0 no copies under older file names are attached (`LEGACY_PREFIX` is empty), so version 1.0.0 must be downloaded once by hand. The data folder is `FunLearnStudio`; an older version's folder (`LEGACY_ID` in `studio/appinfo.py`) is moved there on first start — never rename it again without the same kind of move.
- **GitHub account renamed:** the release workflow takes the account name from GitHub at build time
  (`GITHUB_REPOSITORY`), so a new release simply uses the new name. Apps **built before the rename** check that downloads
  come from the old address, so they can't update themselves to a release built after it: users download that release
  once by hand (data is kept). This happened at 1.4.0 (1.3.1 and older). From 1.4.0 on, **Update app** also accepts the
  same repository under a new owner when GitHub's API reports it (`studio/updater.py`), so a future rename doesn't break
  updates. Renaming the **repository** itself (not the account) would still break them.
- **User data and upgrades:** the database lives outside the app, in the data folder (see USER_GUIDE § 8). fun-learn adds new columns automatically (`MIGRATIONS` in `db.py`), so an update keeps all results. Never remove or rename database columns in fun-learn without a migration.

---

## 5. If something goes wrong

| Problem | What to do |
|---|---|
| **Gate failed** | Open the run, then **Security gate**, then read the failing step's log. The `security-report` artifact lists each finding. Fix it in fun-learn (branch → PR → merge), then run the release again with the same version. Nothing was published. |
| **Build or self-test failed on one platform** | Nothing was published, because publishing only runs when every build passes. The log shows `selftest.txt`. |
| **Only one system built** | Nothing was published. Releases are always for Windows **and** Mac. Fix the failing build (its log shows `selftest.txt`) and run the release again. |
| **Intel Mac runner unavailable** | GitHub retires old runners now and then. Remove the `macos-15-intel` line in `release.yml` (through a PR), and tell Intel Mac users to stay on their last version. |
| **A published release is broken** | Publish a fixed **newer** version (for example 1.2.1). Users then get it through **Update app**. Don't reuse a version number. If needed, edit the bad release on GitHub, tick **Set as a pre-release** and add a warning. **Update app** ignores pre-releases, so users won't be offered it. Avoid deleting releases: that breaks the history. |
| **The release page says "No changelog entry for this version"** | The `CHANGELOG.md` entry wasn't on `main` when the release ran (2.1 step 2). Merge it through a PR, then on GitHub open the release → **✏️ Edit** → replace that line with the entry's text → **Update release**. The files don't change. |
| **The GitHub account was renamed** | 1) In each local repo: `git remote set-url origin github-work:<new-name>/<repo>.git` (same on Mac and Windows). 2) In your git identity file (`~/.gitconfig-work`; Windows: `%USERPROFILE%\.gitconfig-work`), change the old name in `name` and in the `…+<old-name>@users.noreply.github.com` email. 3) `gh auth refresh` (or `gh auth login` again). 4) If the `SOURCE_REPO` variable (1.4) is set, change it. 5) Publish a new release and tell users of older versions to download it once (section 4). Old release pages keep their old links; GitHub redirects them as long as nobody takes the old name. |
| **Token expired** (private fun-learn) | The **Check out the app source** step fails. Make a new token (1.3) and update the `SOURCE_REPO_TOKEN` secret. |
| **Users see "Windows protected your PC", or on Mac "Apple could not verify … is free of malware"** | This is normal for apps that aren't signed and notarized. Windows: **More info → Run anyway**. Mac (macOS 15 and newer no longer allows right-click → Open): **Done**, then **System Settings → Privacy & Security → Open Anyway**. USER_GUIDE § 1 has the steps. To remove the warnings, see section 6. |

---

## 6. Optional: code signing (fewer warnings for users)

Without signing, Windows SmartScreen and macOS Gatekeeper show a warning on first launch. The app still works after the user clicks through once. To remove the warnings:

- **macOS:** join the Apple Developer Program (paid, yearly). Create a *Developer ID Application* certificate. Then add steps after **Build** to `codesign --deep --options runtime` the `.app` and `xcrun notarytool submit --wait` it. Store the certificate and Apple ID app password as repository **secrets**, never in files.
- **Windows:** buy an Authenticode code-signing certificate, or use a cloud signing service, and add a `signtool sign` step after **Build**. Store its credentials as secrets.

Updates keep working either way: they are checked with SHA-256 against the release, not with signatures.

---

## 7. Changing this repo

Same rules as fun-learn, plus one for this repo:

- **Windows and Mac, always:** design every change for both systems. Any OS-specific code needs both branches, like the updater does. Check the Windows and Mac results of the **Check** workflow, and update USER_GUIDE.md and this file for both.

- Always work on a branch, never on `main`: `git switch main && git pull && git switch -c <plain-name>`.
- Every change goes through a PR with a description: what changed, why, how it was tested, and the impact. The **Check** workflow must pass.
- Commit messages have a description, not just a title.
- Each branch saves its prompts in `ai-prompts/NN_<branch>_AI_Prompts.md` (see `ai-prompts/README.md`).
- No e-mail addresses, tokens, passwords or GitHub account names in any file. Repository and account names come from the workflow (`GITHUB_REPOSITORY`) at build time.
