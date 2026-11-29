# AI prompts — branch `release-pipeline`

- **Branch:** `release-pipeline`
- **Path:** `ai-prompts/01_release-pipeline_AI_Prompts.md`
- **Session ID:** `session_01MBxjNBKVwG25MjxkfHP1nf`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*; GitHub account names are shown as `<github-account>`.


1. *(2026-11-29, ≈ 07:49 UTC)*
> Create a new repo for release of this application so that it can be shared and used by others.. users just need to download and automatic release can updated/download. repo maintain the version history.
>
> * User don't need to download/install/setup anything.
> * Just one application execution file and runs the application. 
> * Studio ( Start app, Stop app, Manage app etc.) should only have start app, stop app, update app, User guide,  module security check, quit. 
> * no unnecessary files/scripts to be copied in the release ( e.g. AI-prompts, design documents, read for developer ( only readme for user instructions to use the application).   No Admin password (only default configuration can be included), no other user id or password/token, key etc.
> * security assessment to be done ( check for common vulnerabilities (e.g. password/secret leakage, sql injection in code, etc. before releasing. 
> * while starting/stopping/managing app.. no other command prompt window to open.. all happens at backend. 
> * repo will have all instructions about creating and setting up releases.

2. *(2026-11-29, ≈ 07:52 UTC)*
> I don't see plus (+) icon.. try connecting again

3. *(2026-11-29, ≈ 08:00 UTC)*
> by mistake.. cotinue

## What was done

- **Studio** (`studio/`): one program with six buttons (Start, Stop, Update, User guide, Security check, Quit).
  The Flask app runs inside the same process (werkzeug server thread on 127.0.0.1), so no terminal or console
  windows open. Single-instance lock; user data kept outside the app (per-user app-data folder).
- **Update app** (`studio/updater.py`): latest GitHub release → download for this OS → SHA-256 check against
  `SHA256SUMS.txt` → swap → restart. Tampered downloads are deleted and nothing changes. Release repo name is
  injected at build time, never written into repo files.
- **Module security check** (`studio/selfcheck.py`): file integrity vs build manifest, official-copy check,
  module minimum versions, OSV.dev advisories, settings (localhost only, debugger off, private data, admin set up).
- **Allow-list packaging** (`build/stage.py`): only kids_exam code/templates/static and content (questions,
  materials, pictures) from files tracked in git; no prompts, docs, scripts, data, keys or passwords.
- **Release security gate** (`build/release_gate.py`): package contents, secrets, personal data, default logins,
  SQL injection, unsafe code, web settings, script injection in content, module versions + pip-audit, Bandit.
- **Workflows**: `release.yml` (gate → Windows/macOS builds → self-test → GitHub Release with checksums and
  security report), `check.yml` (PR check with a Linux test build).
- **Docs**: `README.md`, `USER_GUIDE.md` (the only doc inside the app), `docs/RELEASING.md`,
  `docs/SECURITY_GATE.md`, `CHANGELOG.md`.

## Follow-up

4. *(2026-11-29)*
> rename repo to fun-learn-release

- Local folder renamed to `fun-learn-release`; docs/RELEASING.md now uses that repository name
  (GitHub repo not created yet, so nothing to rename there).
