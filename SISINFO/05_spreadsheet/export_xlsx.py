# export_xlsx.py ; bewaart de gefilterde gegevens als Excel-bestand (.xlsx) met openpyxl
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Font

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "02_filteren"))

from filter_sysinfo import KOLOMMEN, OUTPUT_DIR, collect_filtered_info  # noqa: E402


def schrijf_xlsx(pad, rijen, bladnaam="sysinfo"):
    wb = Workbook()
    ws = wb.active
    ws.title = bladnaam

    ws.append(KOLOMMEN)  # rij 1: de kolomnamen
    for rij in rijen:
        ws.append([rij.get(kolom) for kolom in KOLOMMEN])

    for cel in ws[1]:  # koprij vet
        cel.font = Font(bold=True)
    ws.freeze_panes = "A2"  # koprij blijft staan bij het scrollen
    for kolom in ws.columns:  # kolombreedte aanpassen aan de inhoud
        breedte = max(len(str(cel.value)) if cel.value is not None else 0 for cel in kolom)
        ws.column_dimensions[kolom[0].column_letter].width = breedte + 2

    wb.save(pad)


def main():
    gefilterd = collect_filtered_info()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    xlsx_bestand = os.path.join(OUTPUT_DIR, f"sysinfo_{gefilterd['computernaam']}.xlsx")
    schrijf_xlsx(xlsx_bestand, [gefilterd])
    print("Bewaard als", xlsx_bestand)


if __name__ == "__main__":
    main()
