# Prompt Lovable — Estratek Deployer (Estratek Cloud)

## Project Variables (edit here)
- **LOCAL_ROOT**: `/Users/oariasz/dev/Flask`
- **SSH_HOST**: `etk-web`
- **SSH_USER**: `bitnami`
- **SSH_IP**: `3.216.52.106`
- **REMOTE_APP_BASE**: `/opt/bitnami/estratekdata/app`
- **REMOTE_API_BASE**: `/opt/bitnami/estratekdata/api`
- **REMOTE_BIN**: `/usr/local/bin`
- **DEPLOY_SCRIPT**: `deploy_app.sh`
- **CLEAN_SCRIPT**: `clean_app.sh`
- **PRIMARY_SITES**: `estratekdata.com, omararias.com`  // never break these
- **ALLOWED_GOOGLE_USER**: `omarariasus@gmail.com`

## GitHub Variables
- **GITHUB_OWNER**: `oariasz`
- **REPO_NAME**: `deployer`
- **DEFAULT_BRANCH**: `main`

---

## Goal
Build a **modern and professional web app** called **Estratek Deployer** to automate deployments and cleanups of APIs and applications in **AWS Lightsail Bitnami (etk-web)**, accessible publicly at:

https://app.estratekdata.com/deployer


The web app should:
1. Allow the user to select a local project on their Mac and `rsync` it to the server.
2. Connect to the server via SSH.
3. Execute `sudo ${DEPLOY_SCRIPT}` or `sudo ${CLEAN_SCRIPT}` depending on the selected action.
4. Log each attempt and result in a **log database**.
5. Show status/progress with a visual UI (VSCode-like, dark/light theme).
6. **Publish all code professionally on GitHub** (`deployer`), with a thorough `README.md` and an Apache-2.0 `LICENSE.txt`.

---

## Special Requirements
- **UI language**: Spanish (all user-facing text, labels, tooltips, and messages must be in Spanish).
- **Code and comments**: Written entirely in English (variable names, function names, inline comments, and documentation in code).
- **Branding**: Use Estratek logo, with two provided versions — one for dark backgrounds, one for light backgrounds. Automatically select the correct version based on the theme.

---

## Golden Rules (non-negotiable)
- Never affect the availability of `https://estratekdata.com` or `https://omararias.com`.
- Validate Apache syntax before any restart (`sudo apachectl -t`) and always back up `.conf` files before modifying them.
- Immediate rollback if validation fails.
- Keep costs minimal (use local SQLite for logging).

---

## Web App Requirements
- **Technology**: Frontend in React/Next.js with Tailwind CSS, backend in Node/Express to handle SSH and rsync operations.
- **UI/UX**:
  - Modern look, dark/light theme, VSCode style.
  - Google OAuth restricted to `ALLOWED_GOOGLE_USER`.
  - Wizard-like flow: select directory → auto-detect project → configure parameters → execute.
  - Live log panel with status icons.
  - Browsable deployment history from UI (SQLite backend).
- **Functions**:
  - Deploy (rsync + run `${DEPLOY_SCRIPT}`).
  - Clean (run `${CLEAN_SCRIPT}` with optional `--purge`).
  - Dry-run (simulate commands without executing them).
- **Security**:
  - Backend at `app.estratekdata.com/deployer` must be protected with Google OAuth and validate the email before allowing any action.
  - No secrets stored in plain text.

---

## GitHub Publication
1. Initialize `deployer` repo with branch `main`.
2. Include a complete `.gitignore`, `env.example`, and clean project structure.
3. **Comprehensive README.md**:
   - Overview, key features, architecture diagram.
   - Requirements, installation, configuration, usage.
   - Example rsync/ssh/deploy/clean commands.
   - SQLite DB schema.
   - Best practices and troubleshooting.
4. Official Apache-2.0 `LICENSE.txt`.
5. GitHub Actions CI (lint, build, basic tests).
6. SemVer versioning + changelog.
7. First push to `git@github.com:oariasz/deployer.git`.

---

## Acceptance Criteria
- Web app running at `https://app.estratekdata.com/deployer`.
- UI fully in Spanish, with Estratek logo adapted to theme (dark/light).
- Google login validating allowed email.
- Deploy/Clean actions working with DB logging.
- History viewable and filterable from UI.
- GitHub repo with full docs and Apache-2.0 license.
- Code entirely in English, with clean and well-documented structure.
