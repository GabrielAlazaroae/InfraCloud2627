#!/bin/bash
# Draait op de LABVM (of Mac): voert deploy_flask_apps.sh uit op de CML Linux-server via SSH.
#   ./deploy_from_labvm.sh                  met Internet op de server
#   ./deploy_from_labvm.sh --offline <map>  kopieert eerst een map met debs/ en wheels/ naar de server
set -e
cd "$(dirname "$0")"
source config.env                      # REPO_URL, SERVER_HOST, SSH_PORT, SSH_USER
SSH_PORT="${SSH_PORT:-22}"
PRE=""; [ -n "${SSHPASS:-}" ] && command -v sshpass >/dev/null && PRE="sshpass -e"
SSH_OPTS="-o StrictHostKeyChecking=accept-new"
TARGET="$SSH_USER@$SERVER_HOST"
GITHUB_IP="$(python3 -c "import socket;print(socket.gethostbyname('github.com'))" 2>/dev/null || true)"
ENVVARS="REPO_URL='$REPO_URL' GITHUB_IP='$GITHUB_IP'"

if [ "${1:-}" = "--offline" ]; then
  echo "Offline map kopieren naar de server..."
  $PRE ssh $SSH_OPTS -p "$SSH_PORT" "$TARGET" "rm -rf ~/flask-offline"
  $PRE scp -r $SSH_OPTS -P "$SSH_PORT" "${2:?geef een map op}" "$TARGET:flask-offline"
  ENVVARS="$ENVVARS OFFLINE_DIR=\$HOME/flask-offline"
fi

echo "Deployment starten op $TARGET..."
$PRE ssh $SSH_OPTS -p "$SSH_PORT" "$TARGET" "$ENVVARS bash -s" < deploy_flask_apps.sh
echo "Klaar. Test met: ./test.sh $SERVER_HOST"
