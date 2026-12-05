#!/usr/bin/env python3
"""Copy ONLY what the packaged app needs from a fun-learn checkout into build/stage/.

    python build/stage.py --source ../fun-learn --version 1.2.0 [--release-repo OWNER/NAME] [--platform macos-arm64]

Allow-list, not a deny-list: anything not listed below is left out, so new developer files in the
source repo (prompts, design notes, scripts, data, logs …) can never slip into a release by accident.

    fun_learn/**/*.py, templates/**/*.html, static/**/*.{css,js}   the web app
    content/catalog.yaml, content/<exam>/{exam.yaml, questions/*.yaml, materials/*.html, images/*.{svg,png,jpg,…}}
    content/<exam>/tour/*.yaml, content/<exam>/quest/*.yaml, sounds/*.mp3 …          games (World Flag Tour, Maths Quest)
    USER_GUIDE.md, default_settings.json                         from this release repo
    build_info.json, secure_minimums.json, manifest.json          generated here

The release repo name is passed in by the workflow (GITHUB_REPOSITORY), never written into repo files.
"""
import argparse, datetime, fnmatch, hashlib, json, os, re, shutil, subprocess, sys

# Windows consoles default to an old character set (cp1252): print ✔ / ✘ / 🛡 as UTF-8, never crash on them
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
STAGE = os.path.join(HERE, "stage")

ALLOW = [  # (glob relative to the source repo, ...) — "**" = any depth
    "{pkg}/*.py",                 # {pkg} = fun_learn, the web app
    "{pkg}/templates/**/*.html",
    "{pkg}/static/**/*.css",
    "{pkg}/static/**/*.js",
    "content/catalog.yaml",
    "content/*/exam.yaml",
    "content/*/questions/*.yaml",
    "content/*/materials/**/*.html",
    "content/*/tour.json",              # 🌍 World Flag Tour data (made by the app's build_tour.py)
    "content/*/tour/*.yaml",            # its editable files: facts, national animals, commentary, settings, credits
    "content/*/quest/*.yaml",           # 🚀 Maths Quest: settings (levels, tries, villains) and commentary
    "content/*/sounds/*.mp3",           # real animal / bird recordings for the tour (get_animal_media.py)
    "content/*/sounds/*.m4a",
    "content/*/sounds/*.ogg",
    "content/*/sounds/*.wav",
    "content/*/images/**/*.svg",
    "content/*/images/**/*.png",
    "content/*/images/**/*.jpg",
    "content/*/images/**/*.jpeg",
    "content/*/images/**/*.gif",
    "content/*/images/**/*.webp",
]
FROM_RELEASE_REPO = {"USER_GUIDE.md": "USER_GUIDE.md", "default_settings.json": "studio/default_settings.json"}
NEVER = ["*.db", "*.sqlite*", "secret_key", "*.pem", "*.key", "*.p12", ".env*", "*.log", "*.pid"]


def _match(rel, pattern):
    """Glob where * stays inside one folder and **/ means any number of folders."""
    rx = re.escape(pattern).replace(r"\*\*/", "(?:[^/]+/)*").replace(r"\*", "[^/]*")
    return re.fullmatch(rx, rel) is not None


def tracked_files(src):
    """Only files committed to git (a stray local file is never released)."""
    try:
        out = subprocess.run(["git", "-C", src, "ls-files", "-z"], capture_output=True, check=True).stdout
        return [p for p in out.decode("utf-8").split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        if os.environ.get("STAGE_ALLOW_NO_GIT") != "1":
            sys.exit("✘ The source folder is not a git checkout (set STAGE_ALLOW_NO_GIT=1 only for local tests).")
        files = []
        for d, dirs, names in os.walk(src):
            dirs[:] = [x for x in dirs if x not in (".git", ".venv", "data", "__pycache__", ".idea")]
            for n in names:
                files.append(os.path.relpath(os.path.join(d, n), src).replace(os.sep, "/"))
        return files


def secure_minimums(src):
    """scripts/requirements.txt lines like  Flask>=3.1.3  → {"flask": "3.1.3"} (checked by Security check)."""
    mins = {}
    try:
        with open(os.path.join(src, "scripts", "requirements.txt"), encoding="utf-8") as f:
            for line in f:
                m = re.match(r"\s*([A-Za-z0-9_.-]+)\s*>=\s*([0-9][0-9A-Za-z.]*)", line)
                if m:
                    mins[m.group(1).lower()] = m.group(2)
    except OSError:
        pass
    return mins


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, help="fun-learn checkout")
    ap.add_argument("--version", required=True, help="e.g. 1.2.0")
    ap.add_argument("--release-repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    ap.add_argument("--platform", default="")
    a = ap.parse_args()
    if not re.fullmatch(r"\d+\.\d+\.\d+", a.version.lstrip("v")):
        sys.exit("✘ Version must look like 1.2.0")
    src = os.path.abspath(a.source)
    pkg = "fun_learn" if os.path.isfile(os.path.join(src, "fun_learn", "__init__.py")) else None
    if not pkg:
        sys.exit(f"✘ {src} doesn't look like a fun-learn checkout (no fun_learn/__init__.py).")
    allow = [p.replace("{pkg}", pkg) for p in ALLOW]

    shutil.rmtree(STAGE, ignore_errors=True)
    os.makedirs(STAGE)
    copied = []
    for rel in sorted(tracked_files(src)):
        if any(fnmatch.fnmatch(rel.rsplit("/", 1)[-1], n) for n in NEVER):
            continue
        if not any(_match(rel, p) for p in allow):
            continue
        dst = os.path.join(STAGE, *rel.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(src, *rel.split("/")), dst)
        copied.append(rel)
    for dst_rel, src_rel in FROM_RELEASE_REPO.items():
        shutil.copyfile(os.path.join(REPO, *src_rel.split("/")), os.path.join(STAGE, dst_rel))
        copied.append(dst_rel)

    try:
        commit = subprocess.run(["git", "-C", src, "rev-parse", "HEAD"], capture_output=True, text=True,
                                check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit = ""
    info = {"version": a.version.lstrip("v"), "release_repo": a.release_repo, "source_commit": commit,
            "built": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "platform": a.platform}
    with open(os.path.join(STAGE, "build_info.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)
    with open(os.path.join(STAGE, "secure_minimums.json"), "w", encoding="utf-8") as f:
        json.dump(secure_minimums(src), f, indent=2)

    files = {}
    for d, _, names in os.walk(STAGE):
        for n in names:
            p = os.path.join(d, n)
            files[os.path.relpath(p, STAGE).replace(os.sep, "/")] = sha256(p)
    with open(os.path.join(STAGE, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"version": info["version"], "files": dict(sorted(files.items()))}, f, indent=1)

    exams = sorted({r.split("/")[1] for r in copied if r.startswith("content/") and r.count("/") >= 2})
    print(f"✔ Staged {len(copied)} files into build/stage  (exams: {', '.join(exams)})")
    print(f"  version {info['version']}  ·  source commit {commit[:12] or '?'}")
    print(f"  manifest sha256 {sha256(os.path.join(STAGE, 'manifest.json'))}")


if __name__ == "__main__":
    main()
