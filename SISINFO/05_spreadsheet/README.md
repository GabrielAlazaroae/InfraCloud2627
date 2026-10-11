# 05 - Spreadsheet

`export_xlsx.py` schrijft dezelfde gegevens naar `output/sysinfo_<computernaam>.xlsx` met `openpyxl`, met een vette en vastgezette koprij en aangepaste kolombreedte.

| | CSV | XLSX |
| --- | --- | --- |
| Wat | platte tekst | ingepakt bestand met opmaak |
| Datatypes | alles is tekst | getallen blijven getallen |
| Opmaak, formules, werkbladen | nee | ja |

CSV is geschikt voor verwerking door scripts en voor Git; een spreadsheet voor wie het resultaat leest.

```bash
python export_xlsx.py
```
