# 02 - Informatie filteren

Maakt uit de grote dict een kleine, platte dict met de gevraagde gegevens (kolommen: zie `KOLOMMEN` in `filter_sysinfo.py`).

- `system_details.py`: gegevens die niet in het basisscript zitten, per besturingssysteem opgevraagd: computermodel, processornaam en serienummer (PowerShell op Windows, `/sys` en `/proc` op Linux, `sysctl` en `ioreg` op macOS).
- `primary_interface.py`: zoekt de primaire netwerkinterface.
- `filter_sysinfo.py`: voegt alles samen tot de gefilterde dict.

## Keuzes

- **Ontbrekende gegevens:** een gegeven dat niet gevonden wordt, wordt `None` in plaats van dat het script crasht.
- **Opslag:** de systeempartitie (`C:\` op Windows, `/` op Linux en macOS). Elke computer heeft er precies een, dus de gegevens zijn vergelijkbaar.
- **Primaire interface:** de interface waarlangs het internetverkeer loopt. Reserve: de interface die aan staat, een bruikbaar IPv4-adres heeft en het meeste verkeer ontving. Met een actieve VPN kiest het script de VPN-adapter.
- **Eenheden:** RAM en opslag in GB (bytes / 1024^3), frequentie in MHz, MAC-adres in hoofdletters met dubbele punten.
- **Serienummer:** opvulwaarden zoals "Default string" tellen als ontbrekend.

```bash
python filter_sysinfo.py
```
