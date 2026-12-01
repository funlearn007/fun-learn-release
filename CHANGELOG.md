# Changelog

Each release on the Releases page uses the matching section below as its **What's new** text. Newest first.

## 1.1.0 — not released yet

- **Kids Exam Studio is now Fun Learn Studio.** New names for the window, the Mac app (**Fun Learn Studio.app**) and
  the data folder (`FunLearnStudio`). Nothing is lost: the first start moves the old `KidsExamStudio` folder there and
  renames the database to `fun_learn.db`. A Mac app updated from an older version gets the new name automatically.
- The 🌍 World Flag Tour now works in the downloaded app (its map data was missing from the package), including its
  editable files (facts, national birds / animals, commentary, settings) and the animal photos and calls.

## 1.0.1 — 2026-11-29

- New download file names: `FunLearn-windows-x64.exe`, `FunLearn-macos-arm64.zip`, `FunLearn-macos-x64.zip`. The same files are also attached under the old `KidsExamStudio-…` names so v1.0.0 can update itself.
- Fix: logging in no longer shows "Your page expired" at random. An out-of-date login page now refreshes itself, and each copy of the app keeps its own login.
- User guide: direct download links for Windows and Mac, and the current macOS steps for the first launch (**System Settings → Privacy & Security → Open Anyway**).

## 1.0.0 — first release

- Kids Exam Studio as one program file for Windows and Mac. Nothing to install.
- Learning categories: Beaver Computing Challenge (Grade 5–6) and Flag Challenge, each with Practice and Exams.
- Studio window with Start app, Stop app, Update app, User guide, Security check and Quit. Everything runs inside the window, with no terminal windows.
- Update app: downloads the newest release, checks it with SHA-256 and restarts into it. Students and results are kept.
- No built-in admin password: the admin account is created on first start.
