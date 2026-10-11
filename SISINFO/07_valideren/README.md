# 07 - Valideren

`validate_team_csv.py` controleert automatisch `output/team_sysinfo.csv`:

- zijn de verplichte velden ingevuld
- heeft het MAC-adres de juiste vorm (reguliere expressie)
- zijn de IP-adressen geldig en is het link-local adres echt link-local (`ipaddress`)
- zijn de getallen plausibel
- komt elke computernaam en elk serienummer maar een keer voor
- komt de eigen computer overeen met een nieuwe meting

## Manueel controleren op Windows

| Gegeven | Waar |
| --- | --- |
| computernaam, processor, RAM | Instellingen > Systeem > Info |
| IP- en MAC-adres | `ipconfig /all` |
| opslag | Verkenner > Deze pc |

## Verwachte verschillen

- RAM is iets lager dan op de doos staat: een deel is gereserveerd voor hardware.
- Opslag is lager dan verkocht: fabrikanten rekenen met 1 GB = 1 000 000 000 bytes, wij met 1024^3, en alleen de systeempartitie telt.
- IPv4 verschilt per netwerk (DHCP); IPv6 verandert door tijdelijke privacy-adressen; elk adapter heeft een eigen MAC-adres.

```bash
python validate_team_csv.py
```
