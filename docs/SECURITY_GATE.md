# Release security gate

Every release passes three checks before anything is published. **Any HIGH finding stops the release.**

1. **fun-learn's own scanner** (`security/scan.py` in the source repo). It runs with fresh advisory data and covers the whole source repo, including docs, scripts and git hygiene.
2. **`build/release_gate.py`** checks exactly what goes into the app (`build/stage/`) plus the Studio launcher (`studio/`).
3. **The self-test** of each finished build (`--selftest`). It starts the server, then runs admin setup, student sign-up, the dashboard, exam pages, pictures and integrity, all in a throwaway data folder.

## What `release_gate.py` checks

| Rule | Severity | What it catches |
|---|---|---|
| `PKG-*` | HIGH | Any file that isn't on the allow-list: databases, keys, `.env`, logs, ai-prompts, docs, scripts, `data/`, `SOURCES.md`, developer READMEs, symlinks, unexpected types |
| `SEC-*` | HIGH | GitHub, AWS, Slack, Google and AI-service tokens, private keys, JWTs, passwords in URLs, stored password hashes, hard-coded `password = "…"` style values |
| `PII-*` | HIGH | E-mail addresses (except noreply/example), home-folder paths with a user name, GitHub account names |
| `CRED-DEFAULT` | HIGH | A built-in admin user or a hard-coded password hashed into the app. The app must ask for the admin password on first run. |
| `SQL-INJ` | HIGH | `execute()` / `executemany()` / `executescript()` whose SQL is built with an f-string, `%`, `+` or `.format()`. Use `?` placeholders. |
| `CODE-*` | HIGH | `eval`/`exec`, pickle, unsafe `yaml.load`, `shell=True`, `os.system`, `debug=True`, `verify=False`, a server listening on all addresses |
| `CODE-SSTI`, `XSS-MARKUP` | MEDIUM | `render_template_string`, `Markup()` around formatted text |
| `WEB-*` | HIGH | CSRF check, CSP and anti-framing headers, host check, HttpOnly + SameSite session cookie, per-install random session key, no hard-coded `SECRET_KEY` |
| `XSS-CONTENT` | HIGH / MEDIUM | `<script>`, `javascript:`, `<iframe>`/`<object>`/`<embed>` (HIGH), or event handlers and external links (MEDIUM) in question YAML, materials or SVG pictures. These are shown as trusted HTML. |
| `DEP-*` | HIGH | Bundled modules below the secure minimums in fun-learn's `scripts/requirements.txt`, and (with `--online`) any known vulnerability from pip-audit (PyPI/OSV) |
| `BAN-*` | HIGH / MEDIUM | Bandit static analysis. HIGH stops the release. |

## Accepting a finding after review

If a finding is a false alarm, add a comment on that line, or the line above:

    db.execute(f"PRAGMA table_info({table})")  # security-ok: table names come from a constant list

This is the same convention as fun-learn's scanner. The report counts these lines as *accepted after review*.

## What the report contains

`security-report.md` is attached to every release. It lists rule, file:line and a short message. It **never** contains secret values, e-mail addresses or account names: those are reported as "(hidden)".

## In the app: Security check

Users can run the **Security check** button at any time. It checks:

1. **Integrity:** every app file matches the build manifest.
2. **Official copy:** the manifest matches the one published in `SHA256SUMS.txt` for that version. Needs internet.
3. **Modules:** bundled module versions are at or above the secure minimums.
4. **Advisories:** asks OSV.dev about those exact versions. Only names and versions are sent.
5. **Settings:** the app listens on 127.0.0.1 only, the debugger is off, the data folder and key are private, and an admin exists.
