# merge_team_csv.py ; voegt de CSV-bestanden van alle computers samen tot een bestand
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "02_filteren"))
sys.path.insert(0, os.path.join(HERE, "..", "04_csv"))

from export_csv import CSV_MAP, lees_csv, schrijf_csv  # noqa: E402
from filter_sysinfo import KOLOMMEN, OUTPUT_DIR  # noqa: E402

TEAM_CSV = os.path.join(OUTPUT_DIR, "team_sysinfo.csv")  # bewust buiten team_csv/


def voeg_samen(map_met_csv):
    per_computer = {}
    for pad in sorted(glob.glob(os.path.join(map_met_csv, "sysinfo_*.csv"))):
        rijen = lees_csv(pad)
        print(f"Ingelezen: {pad} ({len(rijen)} rij(en))")
        for rij in rijen:
            ontbreekt = [k for k in KOLOMMEN if k not in rij]
            if ontbreekt:
                print("   let op, ontbrekende kolommen:", ontbreekt)
            # Elke rij in de afgesproken structuur gieten; wat ontbreekt wordt leeg.
            nette_rij = {k: (rij.get(k) or "") for k in KOLOMMEN}
            # Dubbels herkennen op serienummer; computernaam als reserve.
            sleutel = nette_rij["serienummer"] or nette_rij["computernaam"] or pad
            per_computer[sleutel] = nette_rij
    return list(per_computer.values())


def main():
    team = voeg_samen(CSV_MAP)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    schrijf_csv(TEAM_CSV, team)
    print(f"\n{len(team)} computer(s) samengevoegd in {TEAM_CSV}")


if __name__ == "__main__":
    main()
