#!/bin/bash
# Deployment-script: draait OP de Linux-server (direct of vanuit de LABVM via deploy_from_labvm.sh).
# Eén bestand is genoeg: het kloont zelf de GitHub-repo, doet de prep en start beide apps.
set -e

REPO_URL="${REPO_URL:-https://github.com/GabrielAlazaroae/InfraCloud2627.git}"
BASE="$HOME/flask_apps"
REPO="$BASE/repo"
APPS="flask_app flask_app_login"
export OFFLINE_DIR="${OFFLINE_DIR:-}"   # leeg = prep gebruikt offline/ uit de repo

cd "$HOME"      # nooit in een map blijven staan die we aanpassen
mkdir -p "$BASE"

echo "Oude versie stoppen..."
for app in $APPS; do
  [ -f "$BASE/$app.pid" ] && kill "$(cat "$BASE/$app.pid")" 2>/dev/null || true
done

# sandbox zonder DNS: github.com toevoegen aan /etc/hosts (IP kan overschreven worden met GITHUB_IP=...)
GITHUB_IP="${GITHUB_IP:-140.82.121.3}"
if ! getent hosts github.com >/dev/null; then
  echo "DNS lost github.com niet op: hosts-regel toevoegen ($GITHUB_IP)"
  echo "$GITHUB_IP github.com" | sudo tee -a /etc/hosts >/dev/null
fi

echo "Laatste versie downloaden uit GitHub..."
if [ -d "$REPO/.git" ]; then
  # repo bestaat al (bv. voor de eerste keer zelf gekloond): bijwerken naar de laatste versie
  git -C "$REPO" fetch -q origin
  git -C "$REPO" reset -q --hard origin/main
else
  rm -rf "$REPO"
  git clone "$REPO_URL" "$REPO"
fi

echo "Prep-script uitvoeren..."
bash "$REPO/FLASK_DEPLOY/scripts/prep_flask_apps.sh"

# geheime sleutel voor de sessies van app 2 (blijft bewaard tussen deployments)
[ -f "$BASE/secret.key" ] || openssl rand -hex 32 > "$BASE/secret.key"
export FLASK_SECRET_KEY="$(cat "$BASE/secret.key")"

echo "Database van app 2 vullen (seed)..."
(cd "$REPO/FLASK_DEPLOY/apps/flask_app_login" && "$BASE/.flask_app_login_venv/bin/python" seed.py)

echo "Applicaties starten..."
for app in $APPS; do
  cd "$REPO/FLASK_DEPLOY/apps/$app"
  nohup "$BASE/.${app}_venv/bin/python" "$app.py" > "$BASE/$app.log" 2>&1 < /dev/null &
  echo $! > "$BASE/$app.pid"
done
sleep 2
echo "Deployment klaar."
for app in $APPS; do echo "  $app: PID $(cat "$BASE/$app.pid"), log $BASE/$app.log"; done
