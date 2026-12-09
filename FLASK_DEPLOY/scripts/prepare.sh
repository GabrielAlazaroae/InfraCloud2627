#!/usr/bin/env bash
# Voorbereidingsscript: draait OP de Ubuntu-server, als gewone gebruiker met sudo.
#   sudo OFFLINE_DIR=/pad/naar/map APP_USER=student ./prepare.sh
# Veilig om opnieuw te draaien (idempotent).
set -euo pipefail

BASE=/opt/flask-apps
ENV_FILE=/etc/flask-apps.env
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"   # map met apps/ en scripts/
APP_USER="${APP_USER:-${SUDO_USER:-$(whoami)}}"                # gebruiker die de apps draait
OFFLINE_DIR="${OFFLINE_DIR:-}"
# namen van de twee apps (map in apps/ = naam van de service)
APPS="flask_app flask_app_login"

[ "$(id -u)" -eq 0 ] || { echo "FOUT: draai dit script met sudo."; exit 1; }

echo "[1/6] Internet controleren"
if curl -sI -m 5 https://pypi.org >/dev/null; then
  ONLINE=1; echo "    Internet OK"
elif [ -d "$OFFLINE_DIR/debs" ] && [ -d "$OFFLINE_DIR/wheels" ]; then
  ONLINE=0; echo "    Geen Internet: offline map $OFFLINE_DIR wordt gebruikt"
else
  echo "FOUT: geen Internet en geen geldige OFFLINE_DIR (map met debs/ en wheels/)."
  echo "      Gebruik: deploy.sh --offline <map>"
  exit 1
fi

echo "[2/6] Pakketten python3-venv en python3-pip"
if dpkg -s python3-venv python3-pip >/dev/null 2>&1; then
  echo "    al geinstalleerd, overgeslagen"
elif [ "$ONLINE" = 1 ]; then
  apt-get update -qq
  apt-get install -y python3-venv python3-pip
else
  dpkg -i --force-depends "$OFFLINE_DIR"/debs/*.deb
fi

echo "[3/6] Venv per app + pip install + seed"
mkdir -p "$BASE"
for app in $APPS; do
  mkdir -p "$BASE/$app"
  [ -x "$BASE/$app/venv/bin/python" ] || python3 -m venv "$BASE/$app/venv"
  if [ "$ONLINE" = 1 ]; then
    "$BASE/$app/venv/bin/pip" install -q -r "$REPO_DIR/apps/$app/requirements.txt"
  else
    "$BASE/$app/venv/bin/pip" install -q --no-index --find-links "$OFFLINE_DIR/wheels" \
      -r "$REPO_DIR/apps/$app/requirements.txt"
  fi
done
chown -R "$APP_USER": "$BASE" "$REPO_DIR/apps"
# seed.py maakt login.db aan met demo-gebruikers (bestaande worden overgeslagen)
(cd "$REPO_DIR/apps/flask_app_login" && sudo -u "$APP_USER" "$BASE/flask_app_login/venv/bin/python" seed.py)

echo "[4/6] Geheime sleutel in $ENV_FILE"
if [ -f "$ENV_FILE" ]; then
  echo "    bestaat al, niet overschreven"
else
  echo "FLASK_SECRET_KEY=$(openssl rand -hex 32)" > "$ENV_FILE"
  chmod 600 "$ENV_FILE"
fi

echo "[5/6] systemd-units installeren en starten"
for app in $APPS; do
  # app 2 draait standaard met HTTPS (ad-hoc certificaat); zet USE_TLS=0 in /etc/flask-apps.env voor HTTP
  cat > "/etc/systemd/system/$app.service" <<UNIT
[Unit]
Description=Flask app $app
After=network.target

[Service]
User=$APP_USER
EnvironmentFile=$ENV_FILE
WorkingDirectory=$REPO_DIR/apps/$app
ExecStart=$BASE/$app/venv/bin/python $app.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
UNIT
done
systemctl daemon-reload
for app in $APPS; do
  systemctl enable --now "$app.service"
  systemctl restart "$app.service"   # pikt ook nieuwe code op bij een herhaalde run
done

echo "[6/6] Firewall (alleen als UFW actief is)"
if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
  for p in 22 5050 5555; do ufw allow "$p"/tcp; done
else
  echo "    UFW niet actief, overgeslagen"
fi

echo "Klaar. Controle: systemctl status flask_app flask_app_login"
