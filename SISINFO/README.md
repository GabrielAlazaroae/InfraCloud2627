# SISINFO - System Information Scripting

Leest hardware- en netwerkinformatie van een computer uit, exporteert die naar JSON, CSV en XLSX, voegt de bestanden van het hele team samen en valideert het resultaat.

- Vereist: `pip install psutil openpyxl`
- Voer de taken in volgorde uit (01 tot 07). De scripts werken vanuit elke map.
- Alle gegenereerde bestanden komen in `output/` (genegeerd door Git: bevat serienummers en MAC-adressen).

| Map | Taak |
| --- | --- |
| `01_basisscript` | Het basisscript van de docent uitvoeren en de structuur van de gegevens bekijken |
| `02_filteren` | De twaalf gevraagde gegevens (plus serienummer) uit de grote dict filteren |
| `03_json` | Bewaren als JSON en terug inlezen |
| `04_csv` | Bewaren als CSV |
| `05_spreadsheet` | Bewaren als Excel-bestand (.xlsx) |
| `06_samenvoegen` | De CSV-bestanden van alle computers samenvoegen |
| `07_valideren` | De gegevens controleren, automatisch en manueel |
