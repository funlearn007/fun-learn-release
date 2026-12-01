"""Module security check — run from the Studio window ("Security check").

1. Integrity      every app file (code, pages, questions, pictures) matches the manifest made at build time
2. Official copy  (online) the manifest matches the one published with this version's GitHub release
3. Modules        bundled Python modules are at or above the secure minimum versions
4. Advisories     (online) OSV.dev: any vulnerability published for these exact module versions since the build
5. Settings       app only reachable from this computer, debugger off, private data folder, admin account set up

Nothing personal is sent anywhere: online checks send only module names + versions (OSV.dev) and
download public release files (GitHub). No passwords, data or file contents leave the computer.
"""
import hashlib, json, os, sqlite3, urllib.request
from importlib import metadata

from appinfo import APP_ID, OS, bundle_dir, build_info, data_dir, version_tuple

OSV_URL = "https://api.osv.dev/v1/querybatch"


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def integrity(out):
    base = bundle_dir()
    mpath = os.path.join(base, "manifest.json")
    try:
        with open(mpath, encoding="utf-8") as f:
            manifest = json.load(f)["files"]
    except (OSError, ValueError, KeyError):
        out("✘ Integrity: manifest.json is missing — this copy wasn't made by the release build.")
        return 1, None
    bad, missing = [], []
    for rel, digest in manifest.items():
        p = os.path.join(base, *rel.split("/"))
        if not os.path.exists(p):
            missing.append(rel)
        elif _sha(p) != digest:
            bad.append(rel)
    if bad or missing:
        out(f"✘ Integrity: {len(bad)} changed and {len(missing)} missing app file(s), e.g. {(bad + missing)[0]}")
        out("  Download the app again from the official release page.")
        return 1, _sha(mpath)
    out(f"✔ Integrity: all {len(manifest)} app files match the build manifest.")
    return 0, _sha(mpath)


def official(manifest_sha, out):
    import updater
    info = build_info()
    if not info.get("release_repo") or not manifest_sha:
        out("ℹ Official copy: not checked (development copy).")
        return 0
    try:
        rel = updater.release("v" + info["version"].lstrip("v"))
        sums = updater.sums(rel)
    except Exception as e:
        out(f"ℹ Official copy: couldn't reach GitHub ({type(e).__name__}) — skipped (works offline otherwise).")
        return 0
    want = sums.get(f"manifest-{updater.platform_tag()}.json")
    if not want:
        out("! Official copy: this release lists no manifest checksum for this computer.")
        return 0
    if want == manifest_sha:
        out(f"✔ Official copy: matches the published release v{info['version'].lstrip('v')}.")
        return 0
    out("✘ Official copy: this app does NOT match the published release — download it again from the release page.")
    return 1


def _bundled_minimums():
    try:
        with open(os.path.join(bundle_dir(), "secure_minimums.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


MODULES = ["Flask", "Werkzeug", "Jinja2", "MarkupSafe", "itsdangerous", "click", "blinker", "PyYAML"]


def installed_modules():
    found = {}
    for m in MODULES:
        try:
            found[m] = metadata.version(m)
        except metadata.PackageNotFoundError:
            pass
    return found


def modules(out):
    mins = _bundled_minimums()
    found = installed_modules()
    rc = 0
    for name, ver in found.items():
        need = mins.get(name.lower())
        if need and version_tuple(ver) < version_tuple(need):
            out(f"✘ Module {name} {ver} is older than the secure minimum {need}.")
            rc = 1
    if rc == 0:
        out("✔ Modules: " + ", ".join(f"{k} {v}" for k, v in found.items()))
    return rc, found


def advisories(found, out):
    if not found:
        return 0
    body = json.dumps({"queries": [{"package": {"name": n, "ecosystem": "PyPI"}, "version": v}
                                   for n, v in found.items()]}).encode()
    try:
        req = urllib.request.Request(OSV_URL, data=body, method="POST",
                                     headers={"Content-Type": "application/json", "User-Agent": APP_ID})
        with urllib.request.urlopen(req, timeout=20) as r:  # security-ok: fixed https URL (OSV.dev)
            results = json.load(r).get("results", [])
    except Exception as e:
        out(f"ℹ Advisories: couldn't reach OSV.dev ({type(e).__name__}) — skipped.")
        return 0
    hits = []
    for (name, ver), res in zip(found.items(), results):
        for v in res.get("vulns") or []:
            hits.append(f"{name} {ver}: {v.get('id', '?')}")
    if hits:
        out(f"! Advisories: {len(hits)} published issue(s) for the bundled modules:")
        for h in hits[:12]:
            out("    " + h)
        out("  A newer release usually fixes these — use  Update app.")
        return 1
    out("✔ Advisories: OSV.dev lists no known vulnerabilities for these module versions.")
    return 0


def settings_check(server_state, out):
    rc = 0
    host = server_state.get("host")
    if host and host not in ("127.0.0.1", "localhost", "::1"):
        out(f"✘ Network: the app is listening on {host} — other devices can reach it.")
        rc = 1
    else:
        out("✔ Network: the app only answers on this computer (127.0.0.1).")
    if server_state.get("debug"):
        out("✘ Debugger is on.")
        rc = 1
    else:
        out("✔ Debugger is off.")
    d = data_dir()
    if OS != "Windows" and os.path.isdir(d):
        mode = os.stat(d).st_mode & 0o777
        if mode & 0o077:
            out(f"! Data folder can be read by other users of this computer (mode {oct(mode)}).")
        else:
            out("✔ Data folder is private to you.")
        key = os.path.join(d, "secret_key")
        if os.path.exists(key) and os.stat(key).st_mode & 0o077:
            out("! The session key file can be read by other users of this computer.")
    db = os.path.join(d, "fun_learn.db")
    if not os.path.exists(db):
        db = os.path.join(d, "kids_exam.db")   # renamed to fun_learn.db when the app next starts
    if os.path.exists(db):
        try:
            con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            admins = con.execute("SELECT COUNT(*) FROM users WHERE role='admin'").fetchone()[0]
            con.close()
            out("✔ Admin account is set up." if admins else
                "! No admin account yet — start the app and create it now (first page in the browser).")
        except sqlite3.Error:
            out("ℹ Couldn't read the database (is it in use?) — admin check skipped.")
    else:
        out("ℹ No database yet — it is created the first time you start the app.")
    return rc


def run(server_state, out):
    info = build_info()
    out(f"Fun Learn Studio v{info['version'].lstrip('v')}  ·  {OS}")
    rc, msha = integrity(out)
    rc |= official(msha, out)
    r2, found = modules(out)
    rc |= r2
    rc |= advisories(found, out)
    rc |= settings_check(server_state, out)
    out("")
    out("✔ Security check passed." if rc == 0 else "! Security check found something to look at (see above).")
    return rc
