# Reflectie: deployment van twee Flask-applicaties

## 1. Verschil tussen een virtual environment en een container

- Een **virtual environment (venv)** isoleert alleen de Python-pakketten van een project. De Python-interpreter, de systeembibliotheken en het besturingssysteem zijn gedeeld met de rest van de server.
- Een **container** isoleert een volledige runtime: Python, bibliotheken, systeembestanden en de configuratie. Alles wat de app nodig heeft zit in het image.
- In deze opdracht draait `flask_app` in een venv op de host (Ubuntu 24.04). In de middag draait dezelfde app in een Docker-container. De container bevat zijn eigen Python-omgeving, dus hij is niet afhankelijk van wat er op de server geïnstalleerd is.
- Een venv is lichter en eenvoudiger, maar minder volledig geïsoleerd. Een container is zwaarder om op te zetten, maar draagt de hele omgeving mee.

## 2. Voordelen van Docker voor een reproduceerbare deployment

- Het image is een vaste, onveranderlijke build. Dezelfde image draait op elke server op dezelfde manier.
- De Dockerfile legt de installatiestappen vast, zodat niemand die stappen met de hand hoeft te herhalen.
- Er is geen conflict met andere Python-versies of systeembibliotheken op de server.
- Een nieuwe versie van de app wordt gedeployd door een nieuwe image te starten. Terugdraaien kan door de vorige image te starten.
- Voorbeeld uit deze setup: `flask_app` kan op de server van de lab-opdracht identiek draaien als op een andere machine, zonder dat `python3-venv` of pakketten handmatig geïnstalleerd hoeven te worden.

## 3. Benodigde software op de Linux-server

**Venv-aanpak (ochtend):**
- `python3` en `python3-venv` om de virtuele omgeving aan te maken.
- `git` om de code van GitHub te clonen.
- `systemd` om de Flask-apps als services te starten en automatisch te herstarten (Ubuntu 24.04 gebruikt dit standaard).
- `pip` binnen de venv om de Python-dependencies te installeren.

**Docker-aanpak (middag):**
- Docker Engine om containers en images te bouwen en te draaien.
- `git` om de repository met de Dockerfile en de code binnen te halen.
- Geen Python-installatie op de host nodig; die zit in de image.
- `systemd` kan de Docker-daemon beheren, maar is voor de containers zelf niet strikt nodig.

## 4. Netwerkpad van externe client tot Flask in een container

Voorbeeld voor `flask_app` op poort 5050, via externe poort 8050:

1. De externe client stuurt een verzoek naar `10.10.20.150:8050`, het adres van router-1 op Ethernet0/0.
2. Router-1 voert statische NAT (destination NAT) uit: 8050 wordt omgezet naar `10.123.0.254:5050`. De router past het doeladres en de poort aan.
3. Het pakket gaat via de interne switch naar de server op `10.123.0.254`.
4. Op de server ontvangt de Docker-host het pakket op poort 5050. Docker heeft die poort gepubliceerd met `-p 5050:5050` (`-p host:container`). Docker zet via iptables (DNAT) het verkeer door naar het IP van de container op poort 5050.
5. Flask in de container luistert op `0.0.0.0:5050` en verwerkt het verzoek.
6. Het antwoord gaat terug via dezelfde weg. De router herkent de NAT-sessie en past het bronadres weer aan naar `10.10.20.150:8050` voor de client.

Voor `flask_app_login` op HTTPS-poort 5555 is de NAT één-op-één (5555 naar 5555), dus de stappen zijn gelijk met poort 5555 in plaats van 5050.

## 5. Meest geschikte methode voor meerdere applicaties op meerdere servers

- Voor een klein aantal servers is handmatig deployen met een script en systemd (zoals in de ochtend) werkbaar, maar het schaalt slecht: elke server moet apart worden ingesteld en bijgehouden.
- **Ansible** automatiseert de configuratie van meerdere servers vanuit één inventory-bestand. Het is idempotent en geschikt voor het inrichten van servers en het uitrollen van services.
- **CI/CD** (bijvoorbeeld GitHub Actions) bouwt en test de code automatisch bij elke push en rolt de nieuwe versie uit. Dit voorkomt handmatige fouten bij het deployen.
- **Containers met orchestration** (bijvoorbeeld Docker Swarm of Kubernetes) zijn het meest geschikt voor veel applicaties op veel servers. De orchestrator verdeelt de containers over de servers, herstart ze bij fouten en beheert poorten en updates.
- **Keuze:** voor meerdere applicaties op verschillende servers combineer ik containers met CI/CD. Containers zorgen voor een reproduceerbare image, CI/CD voor geautomatiseerde uitrol, en een orchestrator wordt pas nodig als het aantal servers en applicaties verder groeit. Ansible is een goed alternatief als er geen containers gebruikt worden, of om de servers zelf in te richten.
