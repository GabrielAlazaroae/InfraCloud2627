# 04 - CSV

`export_csv.py` schrijft de gefilterde gegevens naar `output/team_csv/sysinfo_<computernaam>.csv` (een rij per computer) en leest het bestand terug in.

## Keuzes

- **Scheidingsteken:** een puntkomma, omdat Excel met Belgische instellingen die verwacht.
- **Ontbrekende waarde:** een leeg vakje. De kolom blijft bestaan, zodat alle bestanden dezelfde structuur hebben.
- **Meerdere disks of interfaces:** telkens een (systeempartitie, primaire interface), zodat een computer een rij is.
- **Encoding:** `utf-8-sig` en `newline=""`, zodat Excel het bestand correct opent.
- Bij het inlezen is alles tekst: `16` komt terug als `"16"`.

```bash
python export_csv.py
```
