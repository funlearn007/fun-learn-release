# AI prompts — branch `release-1.4.0`

- **Branch:** `release-1.4.0`
- **Path:** `ai-prompts/14_release-1.4.0_AI_Prompts.md`
- **Session ID:** `session_01MBxjN9pSfVy5dptcffDiZy`

Prompts given to the AI assistant **Claude** (Anthropic, model *Claude Opus 5.5*, claude.ai with Claude Code tools) for the work on this branch.
Verbatim (typos included) unless marked *(condensed)*; GitHub account names are shown as `<old-account>` / `<new-account>`.


1. *(2026-12-05)*
> 1. github username is changed from `<old-account>` to `<new-account>` . do the required steps to update the userid correctly local and in release link..  new release 1.4.0 to be done.
>
> Github says:
>
> * We will not set up redirects for your old profile page.
> * We will not set up redirects for Pages sites.
> * We will create redirects for your repositories (web and git access).
> * Renaming may take a few minutes to complete
>
>   2. Manual Steps for release notes fun-learn-releasedocs/RELEASING.md - 2.1.2 needs update.   There are no steps to commit and create PR and merge after updating CHANGELOG.md file.  "Add an entry to `CHANGELOG.md` in this repo, using a branch and PR as always:"
> 3.  fun-learn-release/SECURITY.md is directly added to main.

## What was done

- Found: apps up to 1.3.1 accept downloads only from the old account's address, but GitHub's API now returns the new
  one, so their **Update app** stops ("Unexpected download address"). Checked live: the API redirect works, the address
  check fails.
- `studio/updater.py`: also accepts the same repository under a new owner when GitHub's API reports it in the release's
  `html_url` (repository name must match; SHA-256 checks unchanged), so a future account rename can't break updates.
- Release notes (`build/release_notes.py`), `USER_GUIDE.md` § 7 and `CHANGELOG.md` 1.4.0: users of 1.3.1 or older
  download 1.4.0 once (data is kept). `CHANGELOG.md` also gets the missing 1.3.1 entry (its release page had none).
- `docs/RELEASING.md`: 2.1 step 2 now has the full steps (branch, edit, commit, push, PR, checks, merge, pull) for Mac
  and Windows; ruleset bypass "For pull requests only" so the website can't put files straight onto `main`; how to bring
  such a change under a PR; private vulnerability reporting; account-rename notes (§ 4) and two new rows in § 5
  (missing release notes, account renamed).
- `SECURITY.md` (added directly on `main` from the website): brought under this PR — supported versions, private
  reporting steps, no unfinished e-mail placeholder.
- Local: both repositories' `origin` now point to the new account (SSH alias unchanged).

## How tested

- Updater: unit test of the address check (same owner and renamed owner allowed; other repository, other host and an
  owner not reported by GitHub stopped); live test with the old name built in: finds v1.3.1 through GitHub's redirect and
  downloads its SHA256SUMS.txt.
- `build/release_notes.py 1.4.0`: notes with the new download links; `1.3.1`: the new entry.
- `build/stage.py --version 1.4.0 --release-repo <new-account>/fun-learn-release` (fun-learn `main` cd266c3) and
  `build/release_gate.py --online` with pip-audit and Bandit: PASSED, 0 HIGH; fun-learn `security/scan.py`: 0 HIGH.
- The Windows and Mac builds and self-tests run in this PR's Check workflow and in the release.
