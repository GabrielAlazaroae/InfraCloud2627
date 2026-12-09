#!/bin/bash
# Docker-deployment: draait OP de Linux-server. Eén bestand is genoeg:
# kloont de GitHub-repo, doet de Docker-prep, bouwt de images en start de containers.
set -e

REPO_URL="${REPO_URL:-https://github.com/GabrielAlazaroae/InfraCloud2627.git}"
BASE="$HOME/flask_apps"
REPO="$BASE/repo"
APPDIR="$REPO/FLASK_DEPLOY/apps"
cd "$HOME"
mkdir -p "$BASE"

# CML-sandbox zonder DNS: GitHub via vast IP
grep -qw github.com /etc/hosts || timeout 5 getent hosts example.com >/dev/null || echo "140.82.121.3 github.com" | sudo tee -a /etc/hosts >/dev/null

echo "Laatste versie downloaden uit GitHub..."
if [ -d "$REPO/.git" ]; then
  git -C "$REPO" fetch -q origin && git -C "$REPO" reset -q --hard origin/main
else
  rm -rf "$REPO"; git clone "$REPO_URL" "$REPO"
fi

echo "Prep-script uitvoeren..."
bash "$REPO/FLASK_DEPLOY/scripts/prep_docker.sh"

echo "Oude versies stoppen (venv-apps en containers)..."
for f in "$BASE"/*.pid; do [ -f "$f" ] && kill "$(cat "$f")" 2>/dev/null || true; done
sudo docker rm -f flask-app flask-app-login flask-app-login-2 2>/dev/null || true

[ -f "$BASE/secret.key" ] || openssl rand -hex 32 > "$BASE/secret.key"

echo "Docker-images bouwen..."
# --network host: de build gebruikt de /etc/hosts van de server (sandbox zonder DNS)
sudo docker build --network host -t flask-app-image "$APPDIR/flask_app"
sudo docker build --network host -t flask-app-login-image "$APPDIR/flask_app_login"

echo "Containers starten met port mapping..."
sudo docker run -d --name flask-app -p 5050:5050 flask-app-image
mkdir -p "$HOME/persistent_data"
sudo docker run -d --name flask-app-login -p 5555:5555 -v "$HOME/persistent_data":/data \
    -e FLASK_SECRET_KEY="$(cat "$BASE/secret.key")" flask-app-login-image
# 2e container van dezelfde image, zelfde database via dezelfde map
sudo docker run -d --name flask-app-login-2 -p 5556:5555 -v "$HOME/persistent_data":/data \
    -e FLASK_SECRET_KEY="$(cat "$BASE/secret.key")" flask-app-login-image

echo "Deployment Docker klaar."
sleep 2
sudo docker ps --filter "name=flask-app"
