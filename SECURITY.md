# Security policy

## Supported versions

Only the **newest release** on the [Releases page](../../releases) gets security fixes. **Update app** in the Studio
installs it (version 1.3.1 or older: download the newest version once — see the user guide, section 7).

| Version | Supported |
|---|---|
| 1.4.x (newest) | ✅ |
| 1.3.1 and older | ❌ — download the newest version |

## Reporting a vulnerability

**Please don't report security problems in public GitHub issues.**

Report them privately through GitHub instead:

1. Open the **Security** tab of this repository.
2. Click **Report a vulnerability** (under *Advisories*).
3. Fill in the private form. Only the maintainers can see it.

### What to include

- What the problem is and what someone could do with it.
- Steps to reproduce it (a screenshot or a small example helps).
- The version you use: shown in the Studio window, and in **Security check**.

### What happens next

- We confirm that we received the report and keep you informed while we work on a fix.
- The fix comes as a new release; **Update app** installs it.
- Please give us reasonable time to publish the fix before you tell others about the problem.

Every release passes an automatic security check before it is published (secrets, personal data, default logins,
SQL injection, unsafe code, web settings, content scripts, known module vulnerabilities); its report is attached to
the release as `security-report.md`. How it works: [docs/SECURITY_GATE.md](docs/SECURITY_GATE.md).
