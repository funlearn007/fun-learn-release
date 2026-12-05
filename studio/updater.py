"""Update app: find the newest release on GitHub, download it, check its SHA-256, swap it in, restart.

* Only the public GitHub Releases API and release downloads of this app's own release repository are used
  (after a GitHub account rename: the same repository under its new owner, as the API reports it).
* No account, token or password is needed or sent.
* Every download is checked against SHA256SUMS.txt from the same release before it is used.
* The user's data folder is never touched (it lives outside the app).
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request

from appinfo import APP_ID, ASSET_PREFIX, FROZEN, OS, build_info, version_tuple

API = "https://api.github.com/repos/{repo}/releases/latest"
TAG_API = "https://api.github.com/repos/{repo}/releases/tags/{tag}"
MAX_DOWNLOAD = 400 * 1024 * 1024


def platform_asset():
    """Release file name for this computer."""
    import platform as _p
    arch = "arm64" if _p.machine().lower() in ("arm64", "aarch64") else "x64"
    if OS == "Windows":
        return f"{ASSET_PREFIX}-windows-{arch}.exe"
    if OS == "macOS":
        return f"{ASSET_PREFIX}-macos-{arch}.zip"
    return f"{ASSET_PREFIX}-linux-{arch}"


def platform_tag():
    """e.g. windows-x64, macos-arm64, linux-x64"""
    return platform_asset()[len(ASSET_PREFIX) + 1:].split(".")[0]


def _get(url, timeout=20):
    info = build_info()
    req = urllib.request.Request(url, headers={"User-Agent": f"{APP_ID}/{info['version']}",
                                               "Accept": "application/vnd.github+json"})
    return urllib.request.urlopen(req, timeout=timeout)  # security-ok: fixed https GitHub URL


def _repo():
    repo = build_info().get("release_repo", "")
    if not repo or repo.count("/") != 1:
        raise RuntimeError("This copy was not built by the release workflow, so it doesn't know where updates come from.")
    return repo


def release(tag=None):
    url = TAG_API.format(repo=_repo(), tag=tag) if tag else API.format(repo=_repo())
    with _get(url) as r:
        return json.load(r)


# a release page address as GitHub's API reports it: https://github.com/<owner>/<repo>/releases/tag/<tag>
RELEASE_PAGE = re.compile(r"https://github\.com/([A-Za-z0-9-]{1,39})/([A-Za-z0-9._-]{1,100})/releases/tag/[^/?#]+")


def _download_prefixes(rel):
    """Where this app may download from: its own release repository — and, when the GitHub account was renamed, the SAME
    repository under its new owner name. GitHub's API (reached over https, following GitHub's own redirect for the
    renamed account) reports the new owner in the release's html_url. The repository name must not change, and every
    download is still checked against the release's SHA-256 checksums."""
    repo = _repo()
    out = [f"https://github.com/{repo}/releases/download/"]
    m = RELEASE_PAGE.fullmatch(str(rel.get("html_url", "")))
    if m and m.group(2).lower() == repo.split("/")[1].lower():
        out.append(f"https://github.com/{m.group(1)}/{m.group(2)}/releases/download/")
    return tuple(out)


def _asset_url(rel, name):
    for a in rel.get("assets", []):
        if a.get("name") == name:
            url = a.get("browser_download_url", "")
            if not url.startswith(_download_prefixes(rel)):
                raise RuntimeError("Unexpected download address — update stopped.")
            return url, int(a.get("size") or 0)
    return None, 0


def sums(rel):
    url, _ = _asset_url(rel, "SHA256SUMS.txt")
    if not url:
        raise RuntimeError("The release has no SHA256SUMS.txt — update stopped.")
    with _get(url, timeout=60) as r:
        text = r.read(1024 * 1024).decode("utf-8", "replace")
    out = {}
    for line in text.splitlines():
        parts = line.strip().split()
        if len(parts) == 2 and len(parts[0]) == 64:
            out[parts[1].lstrip("*")] = parts[0].lower()
    return out


def check(out=print):
    """Returns (newer_version or None, release json)."""
    current = build_info()["version"]
    rel = release()
    latest = rel.get("tag_name", "")
    if version_tuple(latest) > version_tuple(current):
        return latest, rel
    return None, rel


def _download(url, dest, expected_sha, out):
    h = hashlib.sha256()
    got = 0
    last = 0
    with _get(url, timeout=120) as r, open(dest, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        while True:
            chunk = r.read(1024 * 256)
            if not chunk:
                break
            got += len(chunk)
            if got > MAX_DOWNLOAD:
                raise RuntimeError("Download is larger than expected — update stopped.")
            h.update(chunk)
            f.write(chunk)
            if total and time.monotonic() - last > 1:
                last = time.monotonic()
                out(f"   … {got * 100 // total}%  ({got // (1024 * 1024)} MB)")
    if h.hexdigest() != expected_sha:
        os.remove(dest)
        raise RuntimeError("The download doesn't match its SHA-256 checksum — it was deleted and nothing was changed.")
    out("✔ Download checked (SHA-256 matches the release).")


def _independent_env():
    env = dict(os.environ)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"   # start the new copy as its own program
    return env


def install(rel, out, before_swap):
    """Download + verify + swap. before_swap() stops the server and frees the single-instance lock.
    Returns the command that starts the new version (the caller quits right after starting it)."""
    if not FROZEN:
        raise RuntimeError("Update app only works in the packaged app (this is a run from source).")
    name = platform_asset()
    url, size = _asset_url(rel, name)
    if not url:
        raise RuntimeError(f"The newest release has no file for this computer ({name}).")
    expected = sums(rel).get(name)
    if not expected:
        raise RuntimeError("The release has no checksum for this computer's file — update stopped.")
    out(f"Downloading {name} ({size // (1024 * 1024)} MB) …")

    if OS == "macOS":
        bundle = os.path.abspath(os.path.join(os.path.dirname(sys.executable), "..", ".."))
        if not bundle.endswith(".app"):
            raise RuntimeError("Couldn't find the app bundle.")
        if "AppTranslocation" in bundle:
            raise RuntimeError("macOS is running the app from a temporary copy. Move Fun Learn Studio into your "
                               "Applications folder (drag it there), open it from there, then run Update app again.")
        parent = os.path.dirname(bundle)
        if not os.access(parent, os.W_OK):
            raise RuntimeError(f"No permission to replace the app in {parent}.")
        work = tempfile.mkdtemp(prefix=".fls-update-", dir=parent)
        try:
            zpath = os.path.join(work, name)
            _download(url, zpath, expected, out)
            subprocess.run(["/usr/bin/ditto", "-x", "-k", zpath, work], check=True, capture_output=True)
            new_app = next((os.path.join(work, d) for d in os.listdir(work) if d.endswith(".app")), None)
            if not new_app:
                raise RuntimeError("The download didn't contain the app.")
            subprocess.run(["/usr/bin/xattr", "-dr", "com.apple.quarantine", new_app], capture_output=True)
            before_swap()
            old = os.path.join(parent, f".{APP_ID}.old")      # hidden, no .app suffix: macOS won't list it
            shutil.rmtree(old, ignore_errors=True)
            target = bundle
            if os.path.basename(bundle) == "Kids Exam Studio.app":   # the old name: the update brings the new one
                renamed = os.path.join(parent, os.path.basename(new_app))
                if not os.path.exists(renamed):
                    target = renamed
            os.rename(bundle, old)
            os.rename(new_app, target)
            bundle = target
        finally:
            shutil.rmtree(work, ignore_errors=True)
        return ["/usr/bin/open", "-n", bundle, "--args", "--updated", old]

    exe = os.path.abspath(sys.executable)
    folder = os.path.dirname(exe)
    if not os.access(folder, os.W_OK):
        raise RuntimeError(f"No permission to replace the app in {folder}. Move it to your Desktop or Documents.")
    base, ext = os.path.splitext(exe)
    new, old = base + ".new" + ext, base + ".old" + ext
    _download(url, new, expected, out)
    if OS != "Windows":
        os.chmod(new, 0o755)  # security-ok: a program file must be executable (normal for apps)
    before_swap()
    try:
        if os.path.exists(old):
            os.remove(old)
    except OSError:
        old = base + f".old{int(time.time())}" + ext
    os.rename(exe, old)        # a running program can be renamed (not deleted) on Windows
    os.rename(new, exe)
    return [exe, "--updated", old]


def relaunch(cmd):
    kw = {"env": _independent_env(), "close_fds": True, "stdin": subprocess.DEVNULL,
          "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if OS == "Windows":
        kw["creationflags"] = 0x00000008 | 0x00000200 | 0x08000000   # DETACHED | NEW_PROCESS_GROUP | NO_WINDOW
    else:
        kw["start_new_session"] = True
    subprocess.Popen(cmd, **kw)  # security-ok: fixed argument list (this app's own path), no shell


def _app_folder():
    if OS == "macOS":
        return os.path.dirname(os.path.abspath(os.path.join(os.path.dirname(sys.executable), "..", "..")))
    return os.path.dirname(os.path.abspath(sys.executable))


def cleanup_old(path):
    """Called by the new version: remove the previous copy left behind by the swap.
    Only ever deletes a '.old' item sitting next to this app (never anything else)."""
    if not path:
        return
    path = os.path.abspath(path)
    if ".old" not in os.path.basename(path) or os.path.dirname(path) != _app_folder():
        return
    for _ in range(20):
        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
            elif os.path.exists(path):
                os.remove(path)
            return
        except OSError:
            time.sleep(0.5)
