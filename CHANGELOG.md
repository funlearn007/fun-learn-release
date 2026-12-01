# Changelog

Each release on the Releases page uses the matching section below as its **What's new** text. Newest first.

## 1.1.0 — 2026-12-01

- **New name: Fun Learn Studio** — the window, the Mac app (**Fun Learn Studio.app**) and the data folder
  (`FunLearnStudio`). Nothing is lost: the first start moves your existing data there automatically, and a Mac app
  updated from an older version gets the new name by itself.
- **🌍 World Flag - Pie Chart Tour** — a new map game in the Flag Challenge: pick the whole world or a continent, a
  country blinks, Hopper flies there, and you find the pie chart of its flag. Every right answer is a level up and the
  country gets your 🚩 flag (green at the first try, yellow after a mistake).
  - Hopper the pilot talks in English and हिंदी (tips, streaks, level-ups) and waits until each sound has finished.
  - The national bird **or** animal of the country, with a real photo and its real call (3–5 seconds).
  - A souvenir after each right answer: one famous landmark, food, animal or person of the country.
  - 4 different celebration sounds and 4 "oops" sounds; fireworks every 5 levels.
  - 3 tries per country in the world tour, 2 in a continent tour. Countries on two continents (e.g. Russia) are in
    both continent tours.
  - How fast: the time per country and the wrong tries — fastest, slowest, average and median — on the end card and
    on the dashboard.
  - Facts, commentary, birds / animals and settings are plain text files that can be changed any time.
  - Streaks: every right answer counts (also one found after a wrong try), and each streak has its own line —
    "Three in a row!", "Ganguli's sixer!" for 6, "Thala for a reason!" for 7 … — with lots of new commentary from Hopper.
- Flag Challenge: "Practice questions by Continents", "Flags questions by pie charts" and "Flags questions by
  description" (new names).
- Fix: the top bar of practice and exam pages is back on one line.
- Logging in no longer shows "Your page expired" at random: an out-of-date login page refreshes itself, and each copy
  of the app keeps its own login.
- User guide: direct download links for Windows and Mac, and the current macOS steps for the first launch
  (**System Settings → Privacy & Security → Open Anyway**).
- Downloads use the new file names `FunLearn-windows-x64.exe`, `FunLearn-macos-arm64.zip` and
  `FunLearn-macos-x64.zip`. Version 1.0.0 can't update itself to 1.1.0: download it once (your data is kept).

## 1.0.0 — first release

- The app as one program file for Windows and Mac. Nothing to install.
- Learning categories: Beaver Computing Challenge (Grade 5–6) and Flag Challenge, each with Practice and Exams.
- Studio window with Start app, Stop app, Update app, User guide, Security check and Quit. Everything runs inside the window, with no terminal windows.
- Update app: downloads the newest release, checks it with SHA-256 and restarts into it. Students and results are kept.
- No built-in admin password: the admin account is created on first start.
