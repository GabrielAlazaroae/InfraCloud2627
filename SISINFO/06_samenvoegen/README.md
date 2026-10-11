# 06 - Samenvoegen

`merge_team_csv.py` voegt alle `sysinfo_*.csv`-bestanden in `output/team_csv/` samen tot `output/team_sysinfo.csv`.

## Afspraken met het team

1. Iedereen gebruikt dezelfde scripts, kolommen, eenheden en hetzelfde scheidingsteken.
2. Iedereen levert een bestand `sysinfo_<computernaam>.csv` af in een gedeelde map.

## Werking

- `glob` zoekt alle bestanden die passen op `sysinfo_*.csv`.
- Een ontbrekende kolom of waarde wordt een leeg vakje; een afwijkende kolom wordt gemeld.
- Een nieuwe computer toevoegen: zet het bestand in de map en voer het script opnieuw uit.
- Dubbels worden herkend op serienummer (computernaam als reserve); alleen de laatst ingelezen versie telt.
- Het resultaat staat bewust buiten `team_csv/`, zodat het niet zelf als invoer wordt ingelezen.

```bash
python merge_team_csv.py
```
