# export_csv.py ; bewaart de gefilterde gegevens als CSV (een rij per computer)
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "02_filteren"))

from filter_sysinfo import KOLOMMEN, OUTPUT_DIR, collect_filtered_info  # noqa: E402

CSV_MAP = os.path.join(OUTPUT_DIR, "team_csv")
SCHEIDINGSTEKEN = ";"  # Excel met Belgische instellingen verwacht een puntkomma


def schrijf_csv(pad, rijen):
    # Schrijft een lijst van dicts naar een CSV-bestand met de afgesproken kolommen.
    with open(pad, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=KOLOMMEN, delimiter=SCHEIDINGSTEKEN,
                                restval="", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rijen)


def lees_csv(pad):
    # Leest een CSV-bestand en geeft een lijst van dicts terug (een dict per rij).
    with open(pad, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=SCHEIDINGSTEKEN))


def main():
    gefilterd = collect_filtered_info()
    os.makedirs(CSV_MAP, exist_ok=True)
    csv_bestand = os.path.join(CSV_MAP, f"sysinfo_{gefilterd['computernaam']}.csv")
    schrijf_csv(csv_bestand, [gefilterd])
    print("Bewaard als", csv_bestand)
    print(lees_csv(csv_bestand))


if __name__ == "__main__":
    main()
