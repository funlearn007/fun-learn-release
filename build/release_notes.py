#!/usr/bin/env python3
"""Release notes for the GitHub release page:  python build/release_notes.py 1.2.0 <source commit>
Takes the "## 1.2.0" section of CHANGELOG.md (if there is one) and adds download instructions."""
import os, re, sys

# Windows consoles default to an old character set (cp1252): print ✔ / ✘ / 🛡 as UTF-8, never crash on them
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def changelog_section(version):
    try:
        with open(os.path.join(REPO, "CHANGELOG.md"), encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return ""
    m = re.search(rf"^##\s*\[?v?{re.escape(version)}\]?[^\n]*\n(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else ""


def main():
    version, commit = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "")
    changes = changelog_section(version) or "_No changelog entry for this version._"
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    base = f"https://github.com/{repo}/releases/latest/download/" if repo.count("/") == 1 else ""

    def dl(name):
        return f"[`{name}`]({base}{name})" if base else f"`{name}`"
    print(f"""## What's new

{changes}

## Download (one file — nothing to install)

| Computer | File |
|---|---|
| Windows 10 / 11 | {dl("FunLearn-windows-x64.exe")} |
| Mac with Apple chip (M1, M2, M3 …) | {dl("FunLearn-macos-arm64.zip")} |
| Mac with Intel chip | {dl("FunLearn-macos-x64.zip")} |
| Chromebook or Linux PC — Intel / AMD (`uname -m` says `x86_64`) | {dl("FunLearn-linux-x64")} |
| Chromebook or Linux PC — ARM (`uname -m` says `aarch64`) | {dl("FunLearn-linux-arm64")} |

These links always download the newest version, so they are the ones to share.

**Already have Fun Learn Studio?** Open it and click **3 Update app**. Your students and results are kept.
(Version **1.3.1 or older** can't update itself to this version, because the release address changed: download it once
from the links above — your students and results are kept. From 1.4.0 on, **Update app** works again.)

**First time?** Windows: double-click the `.exe` (if Windows warns, click *More info → Run anyway*).
Mac: unzip, drag the app into **Applications** and open it. If macOS says it *could not verify* the app, click **Done**,
then **System Settings → Privacy & Security → Open Anyway** (only the first time).
Chromebook: turn on Linux (**Settings → About ChromeOS → Developers → Linux development environment → Set up**), move the file into
**Linux files**, then in the **Terminal** app run `chmod +x FunLearn-linux-x64 && ./FunLearn-linux-x64` (use the file
name you downloaded). After that it is in the launcher under **Linux apps**. Linux PC: the same Terminal line.
The **User guide** button in the app explains everything else.

## Checks

- Passed the release security gate (secrets, personal data, default logins, SQL injection, unsafe code,
  web settings, content scripts, module advisories). See `security-report.md`.
- Every file is listed in `SHA256SUMS.txt`. Update app checks downloads against it automatically.
- Built from app source commit `{commit[:12]}`.
""")


if __name__ == "__main__":
    main()
