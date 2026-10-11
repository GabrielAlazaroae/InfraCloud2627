# export_json.py ; bewaart de gefilterde gegevens als JSON en leest ze terug in
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "02_filteren"))

from filter_sysinfo import OUTPUT_DIR, collect_filtered_info  # noqa: E402


def main():
    gefilterd = collect_filtered_info()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    json_bestand = os.path.join(OUTPUT_DIR, f"sysinfo_{gefilterd['computernaam']}.json")

    # 1. dict -> JSON-bestand
    with open(json_bestand, "w", encoding="utf-8") as f:
        json.dump(gefilterd, f, indent=2)
    print("Bewaard als", json_bestand)

    # 2. JSON-bestand -> dict
    with open(json_bestand, "r", encoding="utf-8") as f:
        ingelezen = json.load(f)
    print("Type na inlezen:", type(ingelezen))

    # 3. Controleren of alles overeenkomt
    print("Volledig gelijk aan het origineel:", ingelezen == gefilterd)


if __name__ == "__main__":
    main()
