# Changelog

Each release on the Releases page uses the matching section below as its **What's new** text. Newest first.

## 1.4.2 — 2026-12-05

- **Faster pages:** the Maths Olympiad and Flag Challenge pages open much faster (they were slow on Chromebooks and
  other slower computers), and so does the page you return to after **Discard**.
- **Discard** in a practice works with one click; clicking twice no longer shows *Not Found*.

## 1.4.1 — 2026-12-05

- **Chromebook / Linux fix:** 1.4.0 didn't start on Chromebooks and Linux PCs with an older Linux (error *version
  `GLIBC_2.35' not found*). The Linux files are now built so they run on every Chromebook Linux and on Linux PCs with
  Debian 10 / Ubuntu 20.04 or newer. Every Linux build is now also tested inside an old Linux (Debian 10).
- On Linux the Studio window uses a simpler font. Windows and Mac are unchanged.
- Chromebook / Linux users of 1.4.0: download 1.4.1 once (1.4.0 doesn't start there). Your students and results are kept.

## 1.4.0 — 2026-12-05

- **New release address:** the GitHub account behind the Releases page was renamed. The download links, **Update app**
  and **Security check** use the new address.
- **Version 1.3.1 or older?** Those versions can't update themselves to 1.4.0, because they only accept downloads from
  the old address. **Download 1.4.0 once** from the links below and open it — your students and results are kept (they
  live in the data folder, not in the app). From 1.4.0 on, **Update app** works again, and it keeps working if the
  account is ever renamed again.
- **New: Chromebook and Linux.** Two new downloads, `FunLearn-linux-x64` (Intel / AMD) and `FunLearn-linux-arm64`
  (ARM), for Chromebooks with Linux turned on and for Linux PCs. Start it once from the Terminal; after that it is in
  the launcher (Chromebook: **Linux apps**). It opens in Chrome, and **Update app** and **Security check** work as on
  Windows and Mac. USER_GUIDE § 1 has the steps.
- The learning content is the same as 1.3.1 (Maths Olympiad, Maths Quest with its progress page, Flag Challenge, Beaver).
- `SECURITY.md`: how to report a security problem privately.

## 1.3.1 — 2026-12-05

- **📈 Maths Quest progress** — a new page (also on the dashboard and for the admin, per student) that shows which
  practice sets to work on, based on the quest's wrong tries, games lost and time taken, with a button that starts the
  topic practice or the best practice paper; and which villains were easy and which were tough.
- **📚 Practise next** on the Maths Quest game-over card: the topics to practise, with buttons to start right away.
- (This entry was added after the release: the 1.3.1 release page went out without its notes.)

## 1.3.0 — 2026-12-04

- **🧮 Maths Olympiad — a new learning category** for Grades 2 to 8, in **English + हिंदी**, in four levels like the big
  contests (Math Kangaroo, SOF IMO, CEMC Gauss, MOEMS, AMC 8, UKMT): **Level 1** Grades 2–3, **Level 2** Grades 4–5,
  **Level 3** Grades 6–7, **Level 4** Grade 8. Harder levels give more points per question.
  - **1120 original questions** in 112 papers of 10: many practice papers and **4 timed exam papers per level**, plus
    **Practice by topic** (everyday maths, numbers, patterns, shapes, logic, measuring, counting, data).
  - Every question has a worked solution, a hint for each wrong choice and **🌍 Maths in real life** — lifts, traffic
    lights, pizza, buses, shopping, recipes, trips … — many with pictures, some animated.
  - A reading page about the world's maths olympiads and how to solve olympiad problems.
- **🚀 Maths Quest — a new game** in the Maths Olympiad. Pick a level and run with Hopper along a road of stations
  through the city, a village, the beach, the mountains and space. The road moves on after every station.
  - Every station is a building with its own animation and a **new real-life maths puzzle made on the spot**.
  - A **villain** blocks every station — 👹 Grumbo the Ogre, 🤖 Robo-Rex, 👻 Boo the Ghost, 🐉 Dizzy the Dragon and more.
    Press **🧩 Solve the puzzle**: a wrong answer and the villain punches, laughs, dances or uses his special attack
    (🐉 fire, 🤖 laser, 👻 BOO! …); the right answer and Hopper knocks him out — POW! K.O.! — and enters the station.
  - Villains get bigger and attack more at higher levels. Hopper and the villains talk in English + हिंदी, with
    cartoon sounds. 3 tries ❤️ per puzzle; your best level is shown on the Maths Olympiad page.
- **🌍 World Flag - Pie Chart Tour:** lots of new funny commentary from Hopper.
- User guide: the new category and games.

## 1.2.0 — 2026-12-01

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
  `FunLearn-macos-x64.zip`. Version 1.0.0 can't update itself to 1.2.0: download it once (your data is kept).

## 1.0.0 — first release

- The app as one program file for Windows and Mac. Nothing to install.
- Learning categories: Beaver Computing Challenge (Grade 5–6) and Flag Challenge, each with Practice and Exams.
- Studio window with Start app, Stop app, Update app, User guide, Security check and Quit. Everything runs inside the window, with no terminal windows.
- Update app: downloads the newest release, checks it with SHA-256 and restarts into it. Students and results are kept.
- No built-in admin password: the admin account is created on first start.
