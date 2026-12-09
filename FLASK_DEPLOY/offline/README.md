# Offline bundle (CML sandbox zonder internet)

Het CML-sandbox-netwerk heeft geen internettoegang (de gateway `10.10.20.254` laat niets door).
Daarom installeren we de afhankelijkheden offline op `ubuntu-te`:

- `debs/`: `python3.12-venv`, `python3-pip-whl`, `python3-setuptools-whl` (Ubuntu 24.04 noble, universe)
- `wheels/`: Python-wheels voor Linux x86_64 / cp312 van beide apps (`pip download` op de Mac)

## Op ubuntu-te

```bash
# 1. systeempakketten (venv + pip-wheels)
cd ~/portfolio/offline_bundle/debs
sudo dpkg -i --force-depends *.deb

# 2. per app: venv + offline installatie
cd ~/portfolio/opdracht1_venv_flask_microweb
python3 -m venv venv && source venv/bin/activate
pip install --no-index --find-links ~/portfolio/offline_bundle/wheels -r requirements.txt
```

`--no-index` verbiedt pip om het internet te gebruiken; `--find-links` wijst naar de lokale wheels.
