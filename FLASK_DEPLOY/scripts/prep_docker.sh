#!/bin/bash
# Prep-script voor Docker: draait OP de Linux-server.
# Maakt folders, installeert Docker (indien nodig), start de Docker-service en test of Docker werkt.
set -e

BASE="$HOME/flask_apps"

# CML-sandbox zonder DNS: ontbrekende namen met een vast IP in /etc/hosts zetten
add_host() { grep -qw "$2" /etc/hosts || echo "$1 $2" | sudo tee -a /etc/hosts >/dev/null; }

echo "1. Folders maken..."
mkdir -p "$BASE"

echo "2. Namen voor apt en Docker Hub (enkel nodig als DNS geblokkeerd is)..."
if timeout 5 getent hosts example.com >/dev/null; then
  echo "   DNS werkt, niets nodig"
else
  echo "   DNS werkt niet: vaste IP-adressen in /etc/hosts"
  add_host 91.189.91.83 archive.ubuntu.com
  add_host 91.189.91.83 security.ubuntu.com
  add_host 3.214.189.82 registry-1.docker.io
  add_host 172.64.144.78 auth.docker.io
  add_host 104.16.101.215 production.cloudflare.docker.com
  add_host 13.224.230.77 production.cloudfront.docker.com
  add_host 151.101.2.132 deb.debian.org
  add_host 151.101.66.132 security.debian.org
  add_host 151.101.128.223 pypi.org
  add_host 151.101.192.223 files.pythonhosted.org
fi

echo "3. Docker installeren indien nodig..."
if command -v docker >/dev/null; then
  echo "   Docker is al geinstalleerd: $(docker --version)"
else
  sudo apt-get update -qq || true        # waarschuwingen over andere bronnen negeren
  sudo apt-get install -f -y              # kapotte pakketten repareren (bv. venv uit de offline map)
  sudo apt-get install -y docker.io
fi

echo "4. Docker-service activeren en starten..."
sudo systemctl enable --now docker
# gebruiker in de docker-groep: daarna werkt "docker ps" zonder sudo (na opnieuw inloggen)
sudo usermod -aG docker "$USER"

echo "5. Werking van Docker controleren..."
sudo docker info >/dev/null && echo "   docker info OK"
sudo docker run --rm hello-world | grep "Hello from Docker"
echo "Prep Docker klaar."
