#!/bin/bash
# Prep-script: draait OP de Linux-server. Maakt folders, venvs en installeert de dependencies.
# Gebruik: ./prep_flask_apps.sh   (OFFLINE_DIR=<map met debs/ en wheels/> als er geen Internet is)
set -e  # stop zodra een commando faalt

BASE="$HOME/flask_apps"
REPO_DIR="${REPO_DIR:-$BASE/repo/FLASK_DEPLOY}"   # map met apps/
OFFLINE_DIR="${OFFLINE_DIR:-$REPO_DIR/offline}"   # debs/ en wheels/ zitten in de repo; enkel gebruikt zonder Internet
APPS="flask_app flask_app_login"

echo "1. Internet controleren..."
if curl -sI -m 5 https://pypi.org >/dev/null; then
  ONLINE=1; echo "   Internet OK"
elif [ -d "$OFFLINE_DIR/debs" ] && [ -d "$OFFLINE_DIR/wheels" ]; then
  ONLINE=0; echo "   Geen Internet, offline map $OFFLINE_DIR wordt gebruikt"
else
  echo "FOUT: geen Internet en geen OFFLINE_DIR met debs/ en wheels/"; exit 1
fi

echo "2. Linux-pakketten (git, python3, pip, venv)..."
if dpkg -s git python3-venv python3-pip >/dev/null 2>&1; then
  echo "   al geinstalleerd"
elif [ "$ONLINE" = 1 ]; then
  sudo apt update
  sudo apt install -y git python3 python3-pip python3-venv
else
  sudo dpkg -i --force-depends "$OFFLINE_DIR"/debs/*.deb
fi

echo "3. Folders en venv per applicatie (buiten de repository)..."
mkdir -p "$BASE"
for app in $APPS; do
  python3 -m venv "$BASE/.${app}_venv"
  if [ "$ONLINE" = 1 ]; then
    "$BASE/.${app}_venv/bin/python" -m pip install -r "$REPO_DIR/apps/$app/requirements.txt"
  else
    "$BASE/.${app}_venv/bin/python" -m pip install --no-index --find-links "$OFFLINE_DIR/wheels" \
      -r "$REPO_DIR/apps/$app/requirements.txt"
  fi
done
echo "Prep klaar."
