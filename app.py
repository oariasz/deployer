import os
import shlex
import subprocess
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv

# Load .env
load_dotenv()

app = Flask(__name__)
app.secret_key = "change-me-in-prod"  # not used yet for auth, just for flash

# Defaults from .env
DEF = {
    "LOCAL_ROOT": os.getenv("LOCAL_ROOT", "/Users/oariasz/dev/Flask"),
    "SSH_HOST": os.getenv("SSH_HOST", "etk-web"),
    "SSH_USER": os.getenv("SSH_USER", "bitnami"),
    "SSH_IP": os.getenv("SSH_IP", "3.216.52.106"),
    "REMOTE_APP_BASE": os.getenv("REMOTE_APP_BASE", "/opt/bitnami/estratekdata/app"),
    "REMOTE_API_BASE": os.getenv("REMOTE_API_BASE", "/opt/bitnami/estratekdata/api"),
    "REMOTE_BIN": os.getenv("REMOTE_BIN", "/usr/local/bin"),
    "DEPLOY_SCRIPT": os.getenv("DEPLOY_SCRIPT", "deploy_app.sh"),
    "CLEAN_SCRIPT": os.getenv("CLEAN_SCRIPT", "clean_app.sh"),
    "RSYNC_EXCLUDES": os.getenv("RSYNC_EXCLUDES", ".git,node_modules,venv,__pycache__,.DS_Store,*.log"),
}

def run_cmd(cmd: str, where: str = "local"):
    """Run a shell command and capture stdout/stderr, printing context prefix."""
    print(f"[{where}] $ {cmd}")  # <-- visible in your Flask console
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, shell=True, text=True)
    out_lines = []
    for line in proc.stdout:  # type: ignore
        print(f"[{where}] {line.rstrip()}")  # <-- stream output with prefix
        out_lines.append(line.rstrip())
    proc.wait()
    code = proc.returncode
    return code, "\n".join(out_lines)

def build_rsync_command(local_dir: str, remote_dir: str) -> str:
    """Construct rsync command compatible with system openrsync (protocol 29)."""
    excludes = DEF["RSYNC_EXCLUDES"].split(",")
    exclude_flags = " ".join([f"--exclude '{e}'" for e in excludes if e])

    # Flags clásicos: -a (archive), -z (compress), --delete (mirror), --progress (compatible)
    return (
        f"rsync -az --delete --progress {exclude_flags} "
        f"'{local_dir.rstrip('/')}/' "
        f"{DEF['SSH_USER']}@{DEF['SSH_IP']}:'{remote_dir.rstrip('/')}/'"
    )

def b(name: str, default: str) -> str:
    return request.form.get(name, default).strip()

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", DEF=DEF)

@app.route("/simulate", methods=["POST"])
def simulate():
    """Dry-run: print commands without executing them."""
    # Inputs
    local_dir = b("local_dir", DEF["LOCAL_ROOT"])
    target = b("target", "api")  # api|app
    module = b("module", "")     # Flask module (no .py)
    requirements = b("requirements", "requirements.txt")
    workers = b("workers", "auto")

    slug = Path(local_dir).name
    remote_base = DEF["REMOTE_API_BASE"] if target == "api" else DEF["REMOTE_APP_BASE"]
    remote_dir = f"{remote_base}/{slug}"

    rsync_cmd = build_rsync_command(local_dir, remote_dir)
    if target == "api":
        deploy_cmd = (
            f"ssh {DEF['SSH_USER']}@{DEF['SSH_IP']} "
            f"\"sudo {DEF['REMOTE_BIN']}/{DEF['DEPLOY_SCRIPT']} {remote_dir} {module or slug} {requirements} {workers} {target}\""
        )
    else:
        # For apps we still pass module as slug by default; server script ignores parts if not needed.
        deploy_cmd = (
            f"ssh {DEF['SSH_USER']}@{DEF['SSH_IP']} "
            f"\"sudo {DEF['REMOTE_BIN']}/{DEF['DEPLOY_SCRIPT']} {remote_dir} {module or slug} {requirements} {workers} {target}\""
        )

    url = f"https://{('api' if target=='api' else 'app')}.estratekdata.com/{slug}"

    preview = "\n".join([
        "# Dry-run (no execution)",
        f"- Local dir: {local_dir}",
        f"- Remote dir: {remote_dir}",
        f"- Target: {target}",
        "",
        rsync_cmd,
        deploy_cmd,
        "",
        f"Expected URL: {url}",
    ])
    flash("Simulación generada. Revisa los comandos.", "info")
    return render_template("index.html", DEF=DEF, output=preview)

@app.route("/deploy", methods=["POST"])
def deploy():
    """Run rsync + deploy via SSH on etk-web."""
    local_dir = b("local_dir", DEF["LOCAL_ROOT"])
    target = b("target", "api")  # api|app
    module = b("module", "")
    requirements = b("requirements", "requirements.txt")
    workers = b("workers", "auto")

    # Safety note for critical sites — display warning only (scripts handle backups/validation)
    if target not in ("api", "app"):
        flash("TARGET inválido. Usa 'api' o 'app'.", "error")
        return redirect(url_for("index"))

    slug = Path(local_dir).name
    remote_base = DEF["REMOTE_API_BASE"] if target == "api" else DEF["REMOTE_APP_BASE"]
    remote_dir = f"{remote_base}/{slug}"
    url = f"https://{('api' if target=='api' else 'app')}.estratekdata.com/{slug}"

    rsync_cmd = build_rsync_command(local_dir, remote_dir)
    deploy_cmd = (
        f"ssh {DEF['SSH_USER']}@{DEF['SSH_IP']} "
        f"\"sudo {DEF['REMOTE_BIN']}/{DEF['DEPLOY_SCRIPT']} {remote_dir} {module or slug} {requirements} {workers} {target}\""
    )

    lines = []
    lines.append(f"== {datetime.now().isoformat(timespec='seconds')} — DEPLOY {slug} ==")
    lines.append(f"$ {rsync_cmd}")
    code1, out1 = run_cmd(rsync_cmd, where="local")
    lines.append(out1 or "(no output)")
    if code1 != 0:
        lines.append(f"✖ rsync failed with code {code1}")
        flash("Fallo en rsync. Revisa el panel de logs.", "error")
        return render_template("index.html", DEF=DEF, output="\n".join(lines))

    lines.append(f"$ {deploy_cmd}")
    code2, out2 = run_cmd(deploy_cmd, where="remote")
    lines.append(out2 or "(no output)")

    if code2 == 0:
        lines.append(f"✔ Deployment success → {url}")
        flash("Deployment completado con éxito.", "success")
    else:
        lines.append(f"✖ Deploy script failed with code {code2}")
        flash("Fallo ejecutando el script de deployment. Revisa el panel.", "error")

    return render_template("index.html", DEF=DEF, output="\n".join(lines))

@app.route("/clean", methods=["POST"])
def clean():
    """Run clean_app.sh on etk-web; optional purge."""
    local_dir = b("local_dir", DEF["LOCAL_ROOT"])
    target = b("target", "app")  # default app
    purge = " --purge" if request.form.get("purge") == "on" else ""
    slug = Path(local_dir).name
    remote_base = DEF["REMOTE_API_BASE"] if target == "api" else DEF["REMOTE_APP_BASE"]
    remote_dir = f"{remote_base}/{slug}"

    clean_cmd = (
        f"ssh {DEF['SSH_USER']}@{DEF['SSH_IP']} "
        f"\"sudo {DEF['REMOTE_BIN']}/{DEF['CLEAN_SCRIPT']} {remote_dir} {target}{purge}\""
    )
    lines = []
    lines.append(f"== {datetime.now().isoformat(timespec='seconds')} — CLEAN {slug} ==")
    lines.append(f"$ {clean_cmd}")

    code, out = run_cmd(clean_cmd, where="remote")
    lines.append(out or "(no output)")
    if code == 0:
        flash("Limpieza completada correctamente.", "success")
    else:
        flash("Fallo ejecutando clean_app.sh.", "error")
    return render_template("index.html", DEF=DEF, output="\n".join(lines))

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5088"))
    app.run(host="127.0.0.1", port=port, debug=True)
