# Geautomatiseerde deployment van Flask-applicaties

## Doel
Twee Flask-apps vanuit GitHub uitrollen op een Ubuntu 24.04 server in een CML-netwerk, met een Python-venv en `nohup` (dus geen Docker; dat komt in de namiddag).

## Omgeving (CML-lab van de les)
Lab: `ThousandEyes_Splunk_CML_Direct_Access_123_PHASE1.yaml` (importeren in CML Free of CML Sandbox).
- Extern: `ext-conn-0` (System Bridge) -> `unmanaged-switch-0` -> `router-1` Ethernet0/0 (`10.10.20.0/24`)
- Intern: `router-1` Ethernet0/1 (`10.123.0.1/24`) -> `SW2` -> servers (`10.123.0.0/24`)
- **Doelserver: `ubuntu-te` = `10.123.0.254`** (Ubuntu 24.04, gebruiker `cisco`). In het lab is er geen NAT en geen default route
  ingesteld: dat is stap 4 (`network/router-config.txt`).
- Zit je in de Sandbox en is `10.10.20.1` de echte gateway niet (ARP `Incomplete`), gebruik dan een ander buitenadres voor
  `router-1` (hier `10.10.20.150`) en zoek de echte gateway via ARP. Zie `network/README.md`.

Let op: deze opdracht staat in de submap `FLASK_DEPLOY/` van de GitHub-repo (naast `SISINFO/` en `NETWORK_AUTOMATION/`).
Op de server staat de hele repo in `~/flask_apps/repo`; de venvs staan ernaast (`~/flask_apps/.<app>_venv`), buiten de repository.

## Structuur
```
apps/flask_app/          app 1: microweb (poort 5050)
apps/flask_app_login/    app 2: login (HTTPS, poort 5555; USE_TLS=0 voor HTTP)
scripts/prep_flask_apps.sh    draait OP de server: pakketten, folders, venv per app, pip install
scripts/deploy_flask_apps.sh  draait OP de server: oude versie stoppen, git clone, prep, seed, nohup start (PID + log)
scripts/deploy_from_labvm.sh  draait op LABVM/Mac: voert deploy_flask_apps.sh uit op de server via SSH
scripts/test.sh          end-to-end tests met curl
scripts/config.env.example  kopieer naar config.env (staat in .gitignore)
network/                 router-config.txt + uitleg NAT/topologie
```

## De 6 stappen
| Stap | Wat | Bestand |
|---|---|---|
| 1 | Voorbereiding LABVM (ssh, git, evt. sshpass/rsync) | hieronder |
| 2 | GitHub-repo voorbereiden | `apps/`, `.gitignore` |
| 3 | Preparation script | `scripts/prep_flask_apps.sh` |
| 4 | Netwerkinfrastructuur | `network/` |
| 5 | Deployment automatiseren | `scripts/deploy_from_labvm.sh` |
| 6 | End-to-end testing | `scripts/test.sh` |

## Stap voor stap
```bash
# 1. LABVM: controleer tools en maak (optioneel) een ssh-key
ssh -V; git --version; ssh-keygen -t ed25519; ssh-copy-id -p 2222 cisco@10.10.20.150

# 2. Repo naar GitHub (eigen account)
git add . && git commit -m "Flask deploy" && git remote add origin <URL> && git push -u origin main

# 4. Router configureren: network/router-config.txt (zie network/README.md)

# 5. Deploy
cp scripts/config.env.example scripts/config.env   # vul REPO_URL, SERVER_HOST, SSH_PORT, SSH_USER in
./scripts/deploy_from_labvm.sh

# 6. Testen (extern: 8050 -> app 1, 5555 -> app 2)
./scripts/test.sh 10.10.20.150
```
`prep_flask_apps.sh` en `deploy_flask_apps.sh` kun je ook rechtstreeks op de server draaien. Opnieuw draaien is veilig (de oude versie wordt eerst gestopt).

De geheime sleutel voor de sessies staat in `~/flask_apps/secret.key` op de server (`openssl rand -hex 32`); er staan geen wachtwoorden in de repo. Voor ssh gebruik je een key of typ je het wachtwoord; `SSHPASS` (met `sshpass`) werkt ook als je die zelf in je shell zet.

## Zonder Internet (sandbox)
GitHub is dan niet bereikbaar, dus `git clone` faalt. Twee opties:
- `./scripts/deploy_from_labvm.sh --offline <map>`: kopieert ook een map met `debs/*.deb` en `wheels/*.whl`. `prep_flask_apps.sh` installeert de debs met `dpkg -i --force-depends` en pip met `--no-index --find-links`.

De mappen maak je vooraf op een machine met Internet (bv. `pip download -r requirements.txt -d wheels/` en `apt-get download python3-venv python3-pip ...`).

## Tests
`./scripts/test.sh <host> [poort_app1=8050] [poort_app2=5555]`; voor een HTTP-app 2 (lokaal): `TLS=0 ./scripts/test.sh 127.0.0.1 5050 5555`.

## Bewijs/screenshots
- [ ] CML-topologie met alle nodes aan
- [ ] `show running-config` / `show ip nat translations` op router-1
- [ ] Uitvoer `deploy_from_labvm.sh` (alle stappen)
- [ ] `ss -lntp | grep -E '5050|5555'` en `cat ~/flask_apps/*.pid` (beide apps draaien)
- [ ] Browser: app 1 via `http://10.10.20.150:8050`
- [ ] Browser: app 2 via `https://10.10.20.150:5555`
- [ ] Uitvoer `test.sh` met alle PASS
- [ ] Link naar de GitHub-repo
