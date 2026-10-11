# 01 - Basisscript

- `collect_sysinfo.py`: het basisscript van de docent, ongewijzigd. Leest CPU, geheugen, opslag en netwerkkaarten uit met `psutil` en geeft alles terug in een grote dict, die als JSON wordt afgedrukt.
- `show_structure.py`: toont de sleutels van die dict (`.keys()`), zodat je weet waar elk gegeven zit. Bijvoorbeeld de computernaam in `info["network"]["hostname"]` en de fysieke cores in `info["cpu"]["physical_cores"]`.

Uitvoeren:

```bash
python collect_sysinfo.py
python show_structure.py
```

Het computermodel en het serienummer zitten niet in deze dict; die worden in `02_filteren` aangevuld.
