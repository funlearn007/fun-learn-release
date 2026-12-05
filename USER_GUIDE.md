# Fun Learn Studio — User guide

Fun Learn Studio is a practice and exam app for children. It works on **Windows**, **Mac**, **Chromebooks** and **Linux** PCs, runs on your own computer and opens in your web browser. Nothing is sent to the internet. Students, results and settings stay on this computer.

## 1. Get the app (one file, nothing to install)

Click the file for your computer to download it:

| Computer | Download (always the newest version) |
|---|---|
| **Windows** 10 / 11 | [FunLearn-windows-x64.exe](../../releases/latest/download/FunLearn-windows-x64.exe) |
| **Mac with Apple chip** (M1, M2, M3 …) | [FunLearn-macos-arm64.zip](../../releases/latest/download/FunLearn-macos-arm64.zip) |
| **Mac with Intel chip** | [FunLearn-macos-x64.zip](../../releases/latest/download/FunLearn-macos-x64.zip) |
| **Chromebook** or **Linux PC** with Intel / AMD chip | [FunLearn-linux-x64](../../releases/latest/download/FunLearn-linux-x64) |
| **Chromebook** or **Linux PC** with ARM chip | [FunLearn-linux-arm64](../../releases/latest/download/FunLearn-linux-arm64) |

All versions, with their checksums and security reports, are on the [Releases page](../../releases).

Not sure which Mac you have? Click the Apple menu → **About This Mac**. It says *Chip: Apple M…* or *Processor: Intel*.

Not sure which Chromebook you have? See *Chromebook* below: one Terminal command tells you.

You don't need Python or any setup. (Only a Chromebook or Linux PC needs one Terminal line, the first time.)

### Windows

1. Move `FunLearn-windows-x64.exe` to a folder you keep, for example **Documents** or the **Desktop**.
2. Double-click it.
3. The first time, Windows may show **"Windows protected your PC"**. This happens because the app is new and not from a big company. Click **More info → Run anyway**.

### Mac

1. Double-click the downloaded `.zip`. You get **Fun Learn Studio.app**.
2. Drag **Fun Learn Studio.app** into your **Applications** folder. This step is needed for **Update app** to work.
3. Double-click it. The first time, macOS says **"Apple could not verify 'Fun Learn Studio' is free of malware…"**. This is normal: the app isn't registered with Apple, which costs money every year. Click **Done**, not *Move to Trash*.
4. Open **System Settings → Privacy & Security** and scroll down to **Security**. Next to *"Fun Learn Studio" was blocked…*, click **Open Anyway**. Confirm with your password or Touch ID, then click **Open Anyway** again.
5. That's it. From now on it opens with a normal double-click, even after **Update app**.

   *Prefer Terminal?* After step 2, this one line does the same thing:

        xattr -dr com.apple.quarantine "/Applications/Fun Learn Studio.app"

### Chromebook

The app runs in the Chromebook's **Linux** part and opens in **Chrome**. Setting up Linux is a one-time step.

1. **Turn on Linux:** click the time (bottom right) → **Settings** → **About ChromeOS** → **Developers** →
   **Linux development environment** → **Set up**, and follow the steps (it takes a few minutes). A **Terminal** window
   opens at the end. *School or work Chromebook?* Its administrator may have turned Linux off; then this option is
   missing or greyed out.
2. **Which file?** In the Terminal, type `uname -m` and press Enter.
   `x86_64` → download **FunLearn-linux-x64**. `aarch64` → download **FunLearn-linux-arm64**.
   (`armv7l` means this Chromebook's Linux is too old for the app.)
3. **Move it into Linux:** open the **Files** app. Drag the downloaded file from **Downloads** onto **Linux files**
   (left side).
4. **Start it the first time:** in the Terminal, type this line and press Enter (use `arm64` instead of `x64` if that's
   the file you downloaded):

        chmod +x FunLearn-linux-x64 && ./FunLearn-linux-x64

   The **Fun Learn Studio** window opens. Keep the Terminal open while you use it this first time.
5. **From now on:** open the **Launcher** (the circle, bottom left). Fun Learn Studio is in the **Linux apps** folder.
   Right-click it → **Pin to shelf** to keep it handy. You don't need the Terminal any more.

**Start app** opens the app in Chrome at `http://localhost:5050`. The Chromebook passes this address to Linux by itself;
nothing else needs to be set up.

### Linux PC

The same file works on Linux PCs with a desktop that are from 2022 or newer (for example Ubuntu 22.04 or Debian 12 and
newer).
Use `uname -m` to pick the file as above. Keep the file in a folder of your own (for example your home folder), then in
a terminal:

    chmod +x FunLearn-linux-x64 && ./FunLearn-linux-x64

After the first start, **Fun Learn Studio** is in your applications menu.


## 2. The Studio window

The Studio window has six buttons. You can click one, or press its number on the keyboard.

- **1  Start app:** starts the app and opens it in your browser.
- **2  Stop app:** stops the app. The practice timer only counts time while the page is open, so stopping pauses it.
- **3  Update app:** checks for a newer version, downloads it, checks it, and restarts into it. Your students and results are kept.
- **4  User guide:** shows this guide.
- **5  Security check:** checks that the app is safe and complete (see section 6).
- **0  Quit:** stops the app and closes the window.

The top-right corner shows **● Running** with the address (for example `http://localhost:5050`). Click it to open the app in your browser again. Everything runs inside this one window. No other windows or terminals open.

## 3. First time: create the admin account

The app has **no built-in admin password**. The first time you click **Start app**, the browser shows **Welcome! Let's set up**:

1. Choose a login ID and a password (at least 8 characters). Keep them safe: this account can see every student's results and change settings.
2. Click **Create admin account**, then log in with it.

This can only be done on the computer that runs the app.

## 4. Students

- **Students sign up themselves:** on the login page, click **Create a student account**. They pick a name, an avatar, a login ID and a password.
- **The admin manages them:** the admin sees every student's results in **Admin → Overview**, resets forgotten passwords in **Admin → Users**, and gives work in **Admin → Assignments**.

## 5. Using the app

- The **Dashboard** shows the learning categories: **Beaver Computing Challenge**, **Flag Challenge** and **Maths Olympiad** (Levels 1–4, Grades 2 to 8). Each one has **Practice** and **Exams**.
- **Games:** the Flag Challenge has the **🌍 World Flag - Pie Chart Tour** and the Maths Olympiad has the **🚀 Maths Quest** (run along a road of stations and beat a villain at each one by solving real-life maths puzzles). Turn on **🔔 Sounds** in the game for the sounds.
- **Practice:** answer questions one at a time, with feedback and explanations.
- **Exams:** full papers with a score at the end, plus a review of every answer.
- **Read aloud:** questions and options can be read out in English, Hindi or both.
- **Results:** students see their own progress. The admin sees everyone's.

## 6. Security check

Click **5 Security check** whenever you like. It checks:

- **Integrity:** every app file (pages, questions, pictures) is exactly as it was built.
- **Official copy:** your app matches the one published on the Releases page. This needs internet; without internet it is skipped.
- **Modules:** the building blocks inside the app are recent, secure versions.
- **Advisories:** asks OSV.dev, a public security database, whether problems were found in those versions. Only the module names and versions are sent.
- **Settings:** the app only answers on this computer, the debugger is off, your data folder is private, and an admin account exists.

If something shows **✘**, download the app again from the Releases page, or click **Update app**.

## 7. Updates

When a new version is out, the Studio shows **★ Version … is available** when it starts. Click **3 Update app**:

1. It downloads the new version from the official Releases page.
2. It checks the download with SHA-256. If the check fails, nothing is changed.
3. It replaces the app and opens the new version.

Your students, results and settings are **not** touched by updates.

> **Version 1.3.1 or older?** These can't update themselves to 1.4.0 or newer, because the address of the Releases page
> changed. Download the new version once from the links in section 1 and open it — your students and results are kept,
> because they live in the data folder (section 8), not in the app. From 1.4.0 on, **Update app** works again.

## 8. Where your data is kept

Your data is kept outside the app, so updates and re-downloads don't affect it:

- **Windows:** `%LOCALAPPDATA%\FunLearnStudio`. Paste this into the File Explorer address bar.
- **Mac:** `~/Library/Application Support/FunLearnStudio`. In Finder, choose **Go → Go to Folder…** and paste it.
- **Chromebook / Linux:** `~/.local/share/FunLearnStudio`. On a Chromebook it is inside **Linux files**; in the Files
  app, click **⋮ → Show hidden files** to see the `.local` folder.
- Used an older version of the app? Its data is moved here automatically the first time the new version starts — all students and results are kept.

Important files:

- `fun_learn.db`: all accounts and results. **Back it up**: quit the Studio first, then copy this file somewhere safe.
- `settings.json` (optional): create it to change the port, for example `{"port": 5060}`, or to turn off the update check with `{"check_for_updates": false}`.
- `studio.log`: messages from the app, useful if something goes wrong.

To start completely fresh, quit the Studio and delete this folder. Everything will be lost, including the admin account.

## 9. Problems?

- **"Fun Learn Studio is already open":** look for its window. It may be behind other windows or minimised.
- **The browser page doesn't load:** click **Start app** again, or the address in the top-right corner.
- **Port busy:** the Studio picks the next free port by itself and shows the new address.
- **Forgot the admin password:** quit the Studio, back up `fun_learn.db`, then delete it. The next start asks you to create a new admin account. All accounts and results will be gone unless you restore the backup.
- **Update app says to move the app (Mac):** drag the app into **Applications**, open it from there, and try again.
- **Update app says "No permission to replace the app" (Windows):** move `FunLearn-windows-x64.exe` out of *Program Files* to your **Desktop** or **Documents**, open it from there, and try again.
- **Chromebook: "Permission denied" or "No such file" in the Terminal:** the file isn't in **Linux files** yet
  (step 3), or its name is different — type `ls` to see the exact name, for example `FunLearn-linux-x64 (1)`.
- **Chromebook: Fun Learn Studio isn't in the Launcher:** start it once from the Terminal (step 4). If it still doesn't
  appear, right-click the **Terminal** icon on the shelf → **Shut down Linux**, then open Terminal again.
- **Chromebook / Linux: Update app says "No permission to replace the app":** move the file into your home folder
  (**Linux files** on a Chromebook), start it from there, and try again.
- **Windows Defender or antivirus blocks the app:** this can happen with new apps. Download it again from the official Releases page, check it with **Security check**, and if needed tell your antivirus to allow it.
