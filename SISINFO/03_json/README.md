# 03 - JSON

`export_json.py` bewaart de gefilterde gegevens met `json.dump` in `output/sysinfo_<computernaam>.json`, leest het bestand terug in met `json.load` en controleert dat het resultaat gelijk is aan het origineel.

**Dict tegenover JSON:** een dict is een datastructuur in het geheugen van een draaiend Python-programma. JSON is tekst in een afgesproken formaat, dat je kan bewaren of versturen en dat elke programmeertaal kan lezen. JSON schrijft `true`/`false`/`null` waar Python `True`/`False`/`None` gebruikt.

```bash
python export_json.py
```
