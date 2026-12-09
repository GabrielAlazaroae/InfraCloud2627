#!/usr/bin/env bash
# Deploy vanaf de LABVM of Mac naar de server.
#   ./deploy.sh                    git clone/pull van REPO_URL op de server
#   ./deploy.sh --from-local       rsync van de lokale repo (geen GitHub nodig)
#   ./deploy.sh --offline <map>    + map met debs/ en wheels/ naar de server kopieren
# Authenticatie: ssh-key of interactief wachtwoord (optioneel SSHPASS + sshpass).
set -euo pipefail
cd "$(dirname "$0")"
[ -f config.env ] || { echo "FOUT: kopieer config.env.example naar config.env en vul in."; exit 1; }
source config.env
SSH_PORT="${SSH_PORT:-22}"

FROM_LOCAL=0; OFFLINE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --from-local) FROM_LOCAL=1 ;;
    --offline) OFFLINE="${2:?--offline heeft een map nodig}"; shift ;;
    *) echo "Onbekende optie: $1"; exit 1 ;;
  esac
  shift
done

PRE=""
[ -n "${SSHPASS:-}" ] && command -v sshpass >/dev/null && PRE="sshpass -e"
SSH_OPTS="-o StrictHostKeyChecking=accept-new"
TARGET="$SSH_USER@$SERVER_HOST"
run() { $PRE ssh -tt $SSH_OPTS -p "$SSH_PORT" "$TARGET" "$@"; }

REMOTE=/opt/flask-apps/repo          # hier komt de git-clone van de hele GitHub-repo
APP_ROOT=$REMOTE/FLASK_DEPLOY        # submap van deze opdracht in de repo (bevat apps/ en scripts/)

echo "[1/4] Map $REMOTE voorbereiden"
run "sudo mkdir -p /opt/flask-apps && sudo chown \$(whoami): /opt/flask-apps"

echo "[2/4] Code op de server zetten"
if [ "$FROM_LOCAL" = 1 ]; then
  # zonder Internet: rsync met ssh (rsync moet op beide kanten bestaan)
  run "command -v rsync >/dev/null || sudo apt-get install -y rsync" || true
  run "mkdir -p $APP_ROOT"   # rsync maakt enkel de laatste map aan, niet de tussenliggende
  $PRE rsync -az --delete --exclude .git --exclude venv --exclude '__pycache__' --exclude '*.db' \
    --exclude config.env -e "ssh $SSH_OPTS -p $SSH_PORT" ../ "$TARGET:$APP_ROOT/"
else
  run "command -v git >/dev/null || sudo apt-get install -y git"
  run "if [ -d $REMOTE/.git ]; then git -C $REMOTE pull; else git clone '$REPO_URL' $REMOTE; fi"
fi

OFFLINE_ENV=""
if [ -n "$OFFLINE" ]; then
  echo "[3/4] Offline map kopieren"
  $PRE scp -r $SSH_OPTS -P "$SSH_PORT" "$OFFLINE" "$TARGET:/tmp/flask-offline"
  OFFLINE_ENV="OFFLINE_DIR=/tmp/flask-offline"
else
  echo "[3/4] Geen offline map"
fi

echo "[4/4] prepare.sh uitvoeren op de server"
run "sudo $OFFLINE_ENV bash $APP_ROOT/scripts/prepare.sh"
echo "Klaar. Test met: ./test.sh $SERVER_HOST"
