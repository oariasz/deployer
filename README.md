# Estratek Deployer
A small **Flask** web app that runs on your **Mac** and helps you deploy or clean apps/APIs hosted on **AWS Lightsail (Bitnami) — etk-web**.  
It performs a local **`rsync`** of your project to the server and then executes remote scripts via **SSH**:
- `deploy_app.sh` → publish/update your API or app behind Apache (with Gunicorn for Python)
- `clean_app.sh` → stop processes, remove ProxyPass block, and optionally purge the project dir

> UI language: **Spanish**.  
> Code & comments: **English**.  
> Branding: Estratek logo (light/dark) used depending on theme.

---

## Features

- Local → Remote **rsync** with safe exclude patterns (compatible with **openrsync protocol 29** on macOS).
- **SSH** execution of server-side scripts (`deploy_app.sh`, `clean_app.sh`) with full command output.
- **Dry‑run** mode to preview the exact commands that will run.
- Simple, modern UI using **Tailwind** (CDN).
- Informative console logs showing the **command** and **where it runs** (`[local]` vs `[remote]`).
- No auth yet (can be added later with Google OAuth restricted to a single email).

---

## Architecture

- **Flask** app serves the UI and triggers shell commands on your **Mac**.
- **rsync** mirrors your local folder to remote target:
  - APIs → `/opt/bitnami/estratekdata/api/<slug>`
  - Apps → `/opt/bitnami/estratekdata/app/<slug>`
- **SSH** runs server scripts that:
  - create/validate Python venv and dependencies
  - launch/restart Gunicorn on a free port
  - update Apache vhost with ProxyPass, **validate syntax (`apachectl -t`)** and rollback on errors

> Critical safety rule (from your ops playbook): never break `estratekdata.com` or `omararias.com`.  
> The server scripts already do **backup + syntax check + rollback**.

---

## Prerequisites

- macOS with Python 3.10+ (recommended 3.11)
- Your SSH key can access **etk-web** as `bitnami`
- System rsync: **openrsync** (protocol 29) — OK.
- Server has the scripts in place:
  - `/usr/local/bin/deploy_app.sh`
  - `/usr/local/bin/clean_app.sh`

---

## Project layout

```
/Users/oariasz/dev/Apps/deployer/
├─ .venv/
├─ app.py
├─ requirements.txt
├─ .env
├─ templates/
│ ├─ base.html
│ └─ index.html
└─ static/
└─ img/
├─ estratek-light.png # colored for light background
└─ estratek-dark.png # white for dark background
```


---

## Setup

```bash
# (local) create and activate virtualenv
cd /Users/oariasz/dev/Apps/deployer
python3 -m venv .venv
source .venv/bin/activate

# install deps
pip install -r requirements.txt

.env example:
# Where your local projects live by default
LOCAL_ROOT=/Users/oariasz/dev/Apps/deployer

# Server connection
SSH_HOST=etk-web
SSH_USER=bitnami
SSH_IP=3.216.52.106

# Remote bases
REMOTE_APP_BASE=/opt/bitnami/estratekdata/app
REMOTE_API_BASE=/opt/bitnami/estratekdata/api
REMOTE_BIN=/usr/local/bin

# Scripts on server
DEPLOY_SCRIPT=deploy_app.sh
CLEAN_SCRIPT=clean_app.sh

# Exclusions for rsync
RSYNC_EXCLUDES=.git,node_modules,venv,__pycache__,.DS_Store,*.log

# Flask dev
FLASK_ENV=development
FLASK_DEBUG=1
PORT=5088
```

# Run locally
## (local) run the Flask dev server
source .venv/bin/activate
python app.py
## App will be available at http://127.0.0.1:5088

# Using the app
## Simular (Dry‑run)

* Paste a local project path (e.g., /Users/oariasz/dev/Flask/bcv_hoy or any other)
* Choose Target: api or app
* (Optional) Set module (Flask) / workers / requirements file
* Click Simular → It prints the exact commands that would run.

## Desplegar (Deploy)

* Performs:

    * [local] rsync from your Mac to ${REMOTE_BASE}/${slug}
    * [remote] sudo deploy_app.sh <REMOTE_DIR> <module> <requirements> <workers> <target>

* On success it prints the final URL.

## Limpiar (Clean)

* Performs:

    * [remote] sudo clean_app.sh <REMOTE_DIR> <target> [--purge]

# Commands executed (examples)
```bash
Copiar
Editar
# [local] rsync (compatible flags)
rsync -az --delete --progress \
  --exclude '.git' --exclude 'node_modules' --exclude 'venv' \
  --exclude '__pycache__' --exclude '.DS_Store' --exclude '*.log' \
  '<LOCAL_DIR>/' bitnami@3.216.52.106:'<REMOTE_DIR>/'

# [remote] deploy
ssh bitnami@3.216.52.106 \
  "sudo /usr/local/bin/deploy_app.sh <REMOTE_DIR> <module_flask> requirements.txt auto <api|app>"

# [remote] clean
ssh bitnami@3.216.52.106 \
  "sudo /usr/local/bin/clean_app.sh <REMOTE_DIR> <api|app> [--purge]"
```
The Flask app prints each command and whether it runs [local] or [remote].

# Local testing checklist
## SSH quick check
```
# [local] verify SSH without password prompt
ssh -o BatchMode=yes bitnami@3.216.52.106 'echo [remote] SSH OK'
```

## Dry‑run in the UI
* Enter a local folder and click Simular.
* Confirm the generated commands look correct (paths, target).

## Deploy a harmless test project
* Use a small sample project; verify the final URL printed by the script.
* Check Apache logs on server if needed.

# Clean
* Run Limpiar (optionally with --purge) to validate rollback path.
Safety: the server scripts run apachectl -t before restarting Apache and roll back on syntax errors.

# Troubleshooting
* Permission denied (SSH): ensure your public key is in server’s ~/.ssh/authorized_keys for user bitnami.
* rsync unknown option: we use only legacy‑compatible flags (--progress instead of --info=progress2).
* Module name wrong: for Flask APIs, set module (without .py) so gunicorn can launch <module>:app.
