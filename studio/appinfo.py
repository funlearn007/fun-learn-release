"""Where things are, for the packaged app and for a run from source.

Packaged (PyInstaller):  everything the app needs is inside the bundle (sys._MEIPASS).
From source (testing):   python studio/kids_exam_studio.py --source <folder made by build/stage.py>

The user's own data (database, secret key, settings, log) never lives inside the app, so an update
can replace the app without touching it:
    Windows : %LOCALAPPDATA%\\KidsExamStudio
    macOS   : ~/Library/Application Support/KidsExamStudio
    Linux   : ~/.local/share/KidsExamStudio
"""
import json, os, platform, sys

APP_NAME = "Kids Exam Studio"
APP_ID = "KidsExamStudio"      # data-folder name: never change it, or users lose their data on update
ASSET_PREFIX = "FunLearn"      # download file names: FunLearn-windows-x64.exe, FunLearn-macos-arm64.zip …
FROZEN = bool(getattr(sys, "frozen", False))
OS = {"Darwin": "macOS", "Windows": "Windows"}.get(platform.system(), "Linux")


def bundle_dir():
    if FROZEN:
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    src = os.environ.get("KIDS_EXAM_SOURCE")
    if src:
        return os.path.abspath(src)
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(here, "build", "stage")


def data_dir():
    if os.environ.get("KIDS_EXAM_DATA"):
        return os.environ["KIDS_EXAM_DATA"]
    if OS == "Windows":
        base = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
    elif OS == "macOS":
        base = os.path.join(os.path.expanduser("~"), "Library", "Application Support")
    else:
        base = os.environ.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, APP_ID)


def build_info():
    """Version, release repository and source commit, written by build/stage.py (never typed into the repo)."""
    info = {"version": "0.0.0-dev", "release_repo": "", "source_commit": "", "built": "", "platform": ""}
    try:
        with open(os.path.join(bundle_dir(), "build_info.json"), encoding="utf-8") as f:
            info.update(json.load(f))
    except (OSError, ValueError):
        pass
    return info


DEFAULT_SETTINGS = {"port": 5050, "check_for_updates": True}


def settings():
    """Default settings ship with the app; the user's copy lives in the data folder."""
    s = dict(DEFAULT_SETTINGS)
    for path in (os.path.join(bundle_dir(), "default_settings.json"), os.path.join(data_dir(), "settings.json")):
        try:
            with open(path, encoding="utf-8") as f:
                s.update({k: v for k, v in json.load(f).items() if k in DEFAULT_SETTINGS})
        except (OSError, ValueError):
            pass
    try:
        s["port"] = int(s["port"])
        if not 1024 <= s["port"] <= 65000:
            raise ValueError
    except (TypeError, ValueError):
        s["port"] = DEFAULT_SETTINGS["port"]
    return s


def version_tuple(v):
    parts = []
    for p in str(v).lstrip("vV").split("-")[0].split("."):
        digits = "".join(ch for ch in p if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])
