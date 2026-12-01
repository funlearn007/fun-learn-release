#!/usr/bin/env python3
"""Release security gate — runs before anything is packaged. A HIGH finding stops the release.

    python build/release_gate.py [--online] [--report security-report.md] [--strict]

What it checks (in build/stage/ = exactly what goes into the app, plus studio/ = the launcher):

  PKG   package contents   only allowed file types; no databases, keys, .env, logs, prompts, docs, scripts
  SEC   secrets            tokens, private keys, API keys, passwords in code/config, passwords inside URLs
  PII   personal data      e-mail addresses, home-folder paths, GitHub account names
  CRED  default logins     hard-coded passwords given to the app (e.g. a built-in admin password)
  SQL   SQL injection      execute() with an f-string / % / + / .format() query (use ? placeholders)
  CODE  unsafe code        eval/exec, pickle, unsafe yaml.load, shell=True, os.system, debug=True, verify=False,
                           render_template_string, server listening on all addresses
  WEB   web settings       CSRF + security headers wired in, HttpOnly session cookie, SameSite
  XSS   content            <script>, javascript: links, event handlers, <iframe>/<object> in questions,
                           materials and SVG pictures (they are shown as trusted HTML)
  DEP   modules            secure minimum versions; with --online also pip-audit (PyPI/OSV advisories)
  BAN   Bandit             (when installed) HIGH-severity Bandit findings

Accept a reviewed finding with a comment  security-ok: <reason>  on that line (or the line above).
Output never contains secret values — only the rule, file and line.
Exit code: 0 = no HIGH findings, 1 = HIGH findings (release stops), 2 = gate error.
"""
import argparse, ast, json, os, re, shutil, subprocess, sys
from importlib import metadata

# Windows consoles default to an old character set (cp1252): print ✔ / ✘ / 🛡 as UTF-8, never crash on them
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
STAGE = os.path.join(HERE, "stage")
# the web app's package: fun_learn (kids_exam in app source from before the rename)
PKG = "fun_learn" if os.path.isdir(os.path.join(STAGE, "fun_learn")) else "kids_exam"
STUDIO = os.path.join(REPO, "studio")

ALLOWED_EXT = {".py", ".html", ".css", ".js", ".yaml", ".yml", ".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".json",
               ".mp3", ".ogg", ".wav"}   # sounds: optional World Flag Tour recordings
ALLOWED_TOP = {"fun_learn", "kids_exam", "content", "USER_GUIDE.md", "default_settings.json", "build_info.json",
               "secure_minimums.json", "manifest.json"}
FORBIDDEN_NAMES = re.compile(r"(?i)(^|/)(ai[-_]?prompts?|docs|scripts|security|data|\.git|\.github|\.venv|\.idea|"
                             r"tests?|node_modules)(/|$)|\.(db|sqlite3?|pem|key|p12|pfx|log|pid|env|tgz|zip|bak)$|"
                             r"(^|/)(secret_key|\.env.*|id_rsa.*|credentials.*|commit-.*\.txt|pr-.*\.md|SOURCES\.md|"
                             r"README\.md|CLAUDE\.md)$")

SECRET_PATTERNS = [
    ("SEC-GH", "GitHub token", r"\b(?:gh[pousr]_[A-Za-z0-9]{30,255}|github_pat_[A-Za-z0-9_]{40,255})\b"),
    ("SEC-AWS", "AWS access key", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("SEC-KEY", "private key", r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----"),
    ("SEC-SLACK", "Slack token", r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b"),
    ("SEC-GOOGLE", "Google API key", r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("SEC-AI", "AI service API key", r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{24,}\b"),
    ("SEC-JWT", "JSON web token", r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    ("SEC-URLCRED", "password inside a URL", r"\b[a-z][a-z0-9+.-]*://[^/\s:@'\"]+:[^/\s@'\"]+@[^\s'\"]+"),
    ("SEC-HASH", "stored password hash", r"\b(?:pbkdf2:sha256:\d+|scrypt:\d+:\d+:\d+)\$[A-Za-z0-9]+\$[0-9a-f]{32,}"),
]
GENERIC_SECRET = re.compile(r"""(?i)\b([A-Za-z0-9_]*?(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|"""
                            r"""client[_-]?secret))\b\s*[:=]\s*["']([^"'\s{}<>$%]{6,})["']""")
PLACEHOLDER = re.compile(r"(?i)^(x+|\*+|changeme|example|your[-_]?\w*|placeholder|password|secret|token|none|null|"
                         r"dummy|test\w*|<.*>)$")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
EMAIL_OK = re.compile(r"(?i)(noreply|no-reply)@|@(example\.(com|org|net)|users\.noreply\.github\.com)$")
HOME_PATH = re.compile(r"(?:/Users/|/home/|[A-Za-z]:\\\\?Users\\\\?)([A-Za-z0-9._-]{2,})")
HOME_OK = {"runner", "runneradmin", "shared", "public", "default", "name", "you", "username", "user", "me"}
XSS_HIGH = re.compile(r"(?i)<\s*script\b|javascript\s*:|<\s*(iframe|object|embed|base|meta\s+http-equiv)\b")
XSS_MED = re.compile(r"""(?i)\son[a-z]+\s*=\s*["']|(?:xlink:)?href\s*=\s*["']\s*(?:https?:)?//""")

TEXT_EXT = {".py", ".html", ".css", ".js", ".yaml", ".yml", ".svg", ".json", ".md", ".txt"}
SEV = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "INFO": 3}


class Gate:
    def __init__(self, owners):
        self.findings = []      # (sev, rule, where, message)
        self.suppressed = 0
        self.owners = [o.lower() for o in owners if o and len(o) >= 3]
        self.checked = {}

    def add(self, sev, rule, where, msg, lines=None, lineno=None):
        if lines is not None and lineno is not None:
            here = lines[lineno - 1] if 0 < lineno <= len(lines) else ""
            above = lines[lineno - 2] if lineno > 1 else ""
            if "security-ok" in here or "security-ok" in above:
                self.suppressed += 1
                return
        self.findings.append((sev, rule, where, msg))

    def count(self, what, n=1):
        self.checked[what] = self.checked.get(what, 0) + n


def walk(base):
    for d, dirs, names in os.walk(base):
        dirs[:] = sorted(x for x in dirs if x != "__pycache__")
        for n in sorted(names):
            p = os.path.join(d, n)
            yield p, os.path.relpath(p, base).replace(os.sep, "/")


def read_text(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except (UnicodeDecodeError, OSError):
        return None


# ---------------------------------------------------------------------------------------------- PKG
def check_package(g):
    if not os.path.isdir(STAGE):
        g.add("HIGH", "PKG-0", "build/stage", "nothing staged — run build/stage.py first")
        return
    for p, rel in walk(STAGE):
        g.count("files in package")
        top = rel.split("/", 1)[0]
        if top not in ALLOWED_TOP:
            g.add("HIGH", "PKG-TOP", rel, "unexpected top-level item in the package")
        if FORBIDDEN_NAMES.search(rel) and rel != "USER_GUIDE.md":
            g.add("HIGH", "PKG-NAME", rel, "file/folder that must never be released")
        ext = os.path.splitext(rel)[1].lower()
        if ext not in ALLOWED_EXT and rel != "USER_GUIDE.md":
            g.add("HIGH", "PKG-EXT", rel, f"file type {ext or '(none)'} is not on the allow-list")
        if os.path.islink(p):
            g.add("HIGH", "PKG-LINK", rel, "symbolic link in the package")
        if os.path.getsize(p) > 15 * 1024 * 1024:
            g.add("MEDIUM", "PKG-SIZE", rel, "very large file")


# ---------------------------------------------------------------------------------------------- SEC / PII
def check_text(g, base, label):
    for p, rel in walk(base):
        if os.path.splitext(p)[1].lower() not in TEXT_EXT:
            continue
        txt = read_text(p)
        if txt is None:
            continue
        where_base = f"{label}/{rel}"
        lines = txt.splitlines()
        g.count("text files scanned for secrets")
        for i, line in enumerate(lines, 1):
            where = f"{where_base}:{i}"
            for rule, name, rx in SECRET_PATTERNS:
                if re.search(rx, line):
                    g.add("HIGH", rule, where, f"{name} (value hidden)", lines, i)
            for m in GENERIC_SECRET.finditer(line):
                if not PLACEHOLDER.match(m.group(2)):
                    g.add("HIGH", "SEC-ASSIGN", where, f"hard-coded value for '{m.group(1)}' (value hidden)", lines, i)
            for m in EMAIL.finditer(line):
                if not EMAIL_OK.search(m.group(0)):
                    g.add("HIGH", "PII-EMAIL", where, "e-mail address (hidden)", lines, i)
            for m in HOME_PATH.finditer(line):
                if m.group(1).lower() not in HOME_OK:
                    g.add("HIGH", "PII-HOME", where, "home-folder path with a user name (hidden)", lines, i)
            if rel != "build_info.json":   # build_info carries the public release address used by Update app
                low = line.lower()
                for o in g.owners:
                    if re.search(r"(?<![a-z0-9])" + re.escape(o) + r"(?![a-z0-9])", low):
                        g.add("HIGH", "PII-ACCOUNT", where, "GitHub account name (hidden)", lines, i)


# ---------------------------------------------------------------------------------------------- SQL / CODE / CRED
EXEC_NAMES = {"execute", "executemany", "executescript"}


def _is_dynamic_str(node):
    if isinstance(node, ast.JoinedStr):
        return any(isinstance(v, ast.FormattedValue) for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return not (isinstance(node.left, ast.Constant) and isinstance(node.right, ast.Constant))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format":
        return True
    return False


def _kw(call, name):
    return next((k.value for k in call.keywords if k.arg == name), None)


def _const_true(node):
    return isinstance(node, ast.Constant) and node.value is True


def check_python(g, base, label, launcher=False):
    for p, rel in walk(base):
        if not p.endswith(".py"):
            continue
        src = read_text(p) or ""
        lines = src.splitlines()
        where = f"{label}/{rel}"
        try:
            tree = ast.parse(src)
        except SyntaxError as e:
            g.add("HIGH", "CODE-SYNTAX", f"{where}:{e.lineno}", "file does not compile")
            continue
        g.count("Python files analysed")
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
            owner = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else ""
            ln = node.lineno
            at = f"{where}:{ln}"
            if name in EXEC_NAMES and node.args:
                g.count("SQL calls checked")
                if _is_dynamic_str(node.args[0]):
                    g.add("HIGH", "SQL-INJ", at, f"{name}() builds its SQL from variables — use ? placeholders", lines, ln)
            if name in ("eval", "exec", "compile") and isinstance(f, ast.Name):
                g.add("HIGH", "CODE-EVAL", at, f"{name}() runs text as code", lines, ln)
            if owner in ("pickle", "marshal", "shelve", "dill") and name in ("load", "loads", "open"):
                g.add("HIGH", "CODE-PICKLE", at, f"{owner}.{name}() can run code from data", lines, ln)
            if owner == "yaml" and name in ("unsafe_load", "full_load", "load_all", "unsafe_load_all"):
                g.add("HIGH", "CODE-YAML", at, f"yaml.{name}() — use yaml.safe_load", lines, ln)
            if owner == "yaml" and name == "load":
                loader = _kw(node, "Loader") or (node.args[1] if len(node.args) > 1 else None)
                lname = getattr(loader, "attr", getattr(loader, "id", ""))
                if lname not in ("SafeLoader", "CSafeLoader"):
                    g.add("HIGH", "CODE-YAML", at, "yaml.load() without SafeLoader — use yaml.safe_load", lines, ln)
            if _const_true(_kw(node, "shell")):
                g.add("HIGH", "CODE-SHELL", at, "subprocess with shell=True", lines, ln)
            if owner == "os" and name in ("system", "popen", "execl", "execlp", "spawnl"):
                g.add("HIGH", "CODE-SHELL", at, f"os.{name}()", lines, ln)
            if _const_true(_kw(node, "debug")):
                g.add("HIGH", "CODE-DEBUG", at, "debug=True (the debugger can run any code)", lines, ln)
            v = _kw(node, "verify")
            if isinstance(v, ast.Constant) and v.value is False:
                g.add("HIGH", "CODE-TLS", at, "verify=False switches off HTTPS checks", lines, ln)
            if name == "_create_unverified_context":
                g.add("HIGH", "CODE-TLS", at, "unverified HTTPS context", lines, ln)
            if name == "render_template_string":
                g.add("MEDIUM", "CODE-SSTI", at, "render_template_string (template injection risk)", lines, ln)
            if name == "Markup" and node.args and _is_dynamic_str(node.args[0]):
                g.add("MEDIUM", "XSS-MARKUP", at, "Markup() around a formatted string", lines, ln)
            if name == "generate_password_hash" and node.args and isinstance(node.args[0], ast.Constant):
                g.add("HIGH", "CRED-DEFAULT", at, "hard-coded password is hashed into the app", lines, ln)
            if name in ("run", "make_server", "bind") and launcher:
                hosts = [a for a in node.args if isinstance(a, ast.Constant) and a.value in ("0.0.0.0", "::", "")]
                hk = _kw(node, "host")
                if hosts or (isinstance(hk, ast.Constant) and hk.value in ("0.0.0.0", "::")):
                    g.add("HIGH", "CODE-BIND", at, "server listens on every network address", lines, ln)
            if name == "urlopen" and node.args and not isinstance(node.args[0], ast.Constant):
                g.add("LOW", "CODE-URL", at, "urlopen with a computed address — check where it comes from", lines, ln)
        for i, line in enumerate(lines, 1):
            if re.search(r"""(?i)INSERT\s+INTO\s+users\b.*['"]admin['"]""", line) and "?" not in line:
                g.add("HIGH", "CRED-DEFAULT", f"{where}:{i}", "built-in admin user", lines, i)
        if launcher:
            for i, line in enumerate(lines, 1):
                if re.search(r"""HOST\s*=\s*["']0\.0\.0\.0["']""", line):
                    g.add("HIGH", "CODE-BIND", f"{where}:{i}", "launcher listens on every network address", lines, i)


# ---------------------------------------------------------------------------------------------- WEB
def check_web(g):
    init = read_text(os.path.join(STAGE, PKG, "__init__.py")) or ""
    sec = read_text(os.path.join(STAGE, PKG, "security.py")) or ""
    req = [("SESSION_COOKIE_HTTPONLY=True", init, "WEB-COOKIE", "session cookie is not HttpOnly"),
           ("SESSION_COOKIE_SAMESITE", init, "WEB-COOKIE", "session cookie has no SameSite setting"),
           ("security.init_app(app)", init, "WEB-WIRE", "security module (CSRF, headers, host check) not wired in"),
           ("def check_csrf", sec, "WEB-CSRF", "no CSRF check"),
           ("Content-Security-Policy", sec, "WEB-HDR", "no Content-Security-Policy header"),
           ("X-Frame-Options", sec, "WEB-HDR", "no anti-framing header"),
           ("def check_host", sec, "WEB-HOST", "no host check (DNS rebinding)"),
           ("secrets.token_hex", init, "WEB-KEY", "session key is not generated per installation")]
    for needle, text, rule, msg in req:
        g.count("web settings checked")
        if needle not in text:
            g.add("HIGH", rule, PKG, msg)
    if re.search(r"SECRET_KEY\s*=\s*['\"]", init):
        g.add("HIGH", "WEB-KEY", f"{PKG}/__init__.py", "hard-coded SECRET_KEY")


# ---------------------------------------------------------------------------------------------- XSS (content)
def check_content(g):
    base = os.path.join(STAGE, "content")
    for p, rel in walk(base):
        ext = os.path.splitext(p)[1].lower()
        if ext not in (".yaml", ".yml", ".html", ".svg"):
            continue
        txt = read_text(p)
        if txt is None:
            continue
        g.count("content files checked for script injection")
        lines = txt.splitlines()
        for i, line in enumerate(lines, 1):
            where = f"content/{rel}:{i}"
            if XSS_HIGH.search(line):
                g.add("HIGH", "XSS-CONTENT", where, "script, javascript: link or embedded frame in content", lines, i)
            elif XSS_MED.search(line):
                g.add("MEDIUM", "XSS-CONTENT", where, "event handler or external link in content", lines, i)


# ---------------------------------------------------------------------------------------------- DEP
MODULES = ["Flask", "Werkzeug", "Jinja2", "MarkupSafe", "itsdangerous", "click", "blinker", "PyYAML"]


def vtuple(v):
    out = []
    for part in str(v).split(".")[:3]:
        d = "".join(c for c in part if c.isdigit())
        out.append(int(d) if d else 0)
    return tuple(out + [0] * (3 - len(out)))


def check_deps(g, online, report_dir):
    try:
        with open(os.path.join(STAGE, "secure_minimums.json"), encoding="utf-8") as f:
            mins = json.load(f)
    except (OSError, ValueError):
        mins = {}
    found = {}
    for m in MODULES:
        try:
            found[m] = metadata.version(m)
        except metadata.PackageNotFoundError:
            if m in ("Flask", "Werkzeug", "Jinja2", "PyYAML"):
                g.add("HIGH", "DEP-MISSING", m, "module needed by the app is not installed in the build environment")
    for m, v in found.items():
        g.count("modules checked")
        need = mins.get(m.lower())
        if need and vtuple(v) < vtuple(need):
            g.add("HIGH", "DEP-MIN", f"{m} {v}", f"older than the secure minimum {need}")
    if online:
        exe = shutil.which("pip-audit")
        if not exe:
            g.add("HIGH", "DEP-AUDIT", "pip-audit", "--online was given but pip-audit is not installed")
            return
        req = os.path.join(report_dir, "app-modules.txt")
        with open(req, "w", encoding="utf-8") as f:
            f.write("".join(f"{m}=={v}\n" for m, v in found.items()))
        r = subprocess.run([exe, "-r", req, "--no-deps", "--disable-pip", "-f", "json"], capture_output=True, text=True)
        try:
            data = json.loads(r.stdout or "{}")
            deps = data.get("dependencies", data if isinstance(data, list) else [])
        except ValueError:
            g.add("HIGH", "DEP-AUDIT", "pip-audit", "could not read pip-audit output")
            return
        for d in deps:
            for vuln in d.get("vulns", []):
                g.add("HIGH", "DEP-VULN", f"{d.get('name')} {d.get('version')}",
                      f"{vuln.get('id')} — fixed in {', '.join(vuln.get('fix_versions') or ['?'])}")
        g.count("modules audited online", len(deps))


# ---------------------------------------------------------------------------------------------- Bandit
def check_bandit(g):
    exe = shutil.which("bandit")
    if not exe:
        g.add("INFO", "BAN-SKIP", "bandit", "Bandit not installed — skipped (the release workflow installs it)")
        return
    targets = [os.path.join(STAGE, PKG), STUDIO]
    r = subprocess.run([exe, "-q", "-r", *targets, "-f", "json", "--severity-level", "medium"],
                       capture_output=True, text=True)
    try:
        res = json.loads(r.stdout or "{}").get("results", [])
    except ValueError:
        g.add("HIGH", "BAN-ERR", "bandit", "could not read Bandit output")
        return
    g.count("Bandit findings reviewed", len(res))
    for x in res:
        path = os.path.relpath(x["filename"], REPO if x["filename"].startswith(STUDIO) else STAGE).replace(os.sep, "/")
        lines = (read_text(x["filename"]) or "").splitlines()
        sev = "HIGH" if x["issue_severity"] == "HIGH" else "MEDIUM"
        g.add(sev, f"BAN-{x['test_id']}", f"{path}:{x['line_number']}", x["issue_text"][:120], lines, x["line_number"])


# ---------------------------------------------------------------------------------------------- report
def report(g, path):
    g.findings.sort(key=lambda f: (SEV[f[0]], f[1], f[2]))
    counts = {s: sum(1 for f in g.findings if f[0] == s) for s in SEV}
    print("\n🛡  Release security gate")
    for k, v in g.checked.items():
        print(f"   · {v} {k}")
    for sev, rule, where, msg in g.findings:
        icon = {"HIGH": "✘", "MEDIUM": "!", "LOW": "·", "INFO": "ℹ"}[sev]
        print(f"   {icon} {sev:<6} {rule:<14} {where}  —  {msg}")
    print(f"\n   HIGH {counts['HIGH']} · MEDIUM {counts['MEDIUM']} · LOW {counts['LOW']} · "
          f"accepted after review (security-ok) {g.suppressed}")
    ok = counts["HIGH"] == 0
    print("   ✔ PASSED — no HIGH findings." if ok else "   ✘ FAILED — fix the HIGH findings above; nothing was released.")
    if path:
        with open(path, "w", encoding="utf-8") as f:
            f.write("# Security assessment\n\n")
            try:
                with open(os.path.join(STAGE, "build_info.json"), encoding="utf-8") as bf:
                    bi = json.load(bf)
                f.write(f"Version **{bi.get('version')}** · source commit `{bi.get('source_commit', '')[:12]}` · "
                        f"{bi.get('built')}\n\n")
            except (OSError, ValueError):
                pass
            f.write(f"**Result: {'PASSED' if ok else 'FAILED'}** — HIGH {counts['HIGH']} · MEDIUM {counts['MEDIUM']}"
                    f" · LOW {counts['LOW']} · accepted after review {g.suppressed}\n\n## What was checked\n\n")
            for k, v in g.checked.items():
                f.write(f"- {v} {k}\n")
            f.write("\nChecks: package allow-list, secrets, personal data, default logins, SQL injection, unsafe "
                    "code, web security settings, script injection in content, module versions and advisories, "
                    "Bandit.\n\n## Findings\n\n")
            if g.findings:
                f.write("| Severity | Rule | Where | Finding |\n|---|---|---|---|\n")
                for sev, rule, where, msg in g.findings:
                    f.write(f"| {sev} | {rule} | `{where}` | {msg} |\n")
            else:
                f.write("None.\n")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--online", action="store_true", help="also run pip-audit (needs internet)")
    ap.add_argument("--report", help="write a markdown report (no secret values in it)")
    ap.add_argument("--strict", action="store_true", help="MEDIUM findings also stop the release")
    ap.add_argument("--owner", action="append", default=[], help="GitHub account name(s) that must not appear")
    a = ap.parse_args()
    owners = a.owner + [os.environ.get("GITHUB_REPOSITORY_OWNER", ""), os.environ.get("SOURCE_OWNER", "")]
    owners += [x.split("/")[0] for x in (os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("SOURCE_REPO", "")) if "/" in x]
    g = Gate(owners)
    try:
        check_package(g)
        check_text(g, STAGE, "package")
        check_text(g, STUDIO, "studio")
        check_python(g, os.path.join(STAGE, PKG), PKG)
        check_python(g, STUDIO, "studio", launcher=True)
        check_web(g)
        check_content(g)
        check_deps(g, a.online, os.path.dirname(os.path.abspath(a.report)) if a.report else HERE)
        check_bandit(g)
    except Exception as e:  # never print data, only the error type
        print(f"✘ gate error: {type(e).__name__}: {e}")
        return 2
    rc = report(g, a.report)
    if a.strict and any(f[0] == "MEDIUM" for f in g.findings):
        print("   ✘ --strict: MEDIUM findings stop the release too.")
        rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
