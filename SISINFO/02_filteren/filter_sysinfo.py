# filter_sysinfo.py ; maakt uit de grote dict een kleine, platte dict met de gevraagde gegevens
import os
import socket
import sys

import psutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "01_basisscript"))

from collect_sysinfo import collect_system_info  # noqa: E402
from primary_interface import find_primary_interface  # noqa: E402
from system_details import get_system_details  # noqa: E402

# Map voor alle gegenereerde bestanden (staat in .gitignore)
OUTPUT_DIR = os.path.abspath(os.path.join(HERE, "..", "output"))

# De afspraak in code: namen en volgorde van de kolommen (voor het hele team gelijk).
KOLOMMEN = [
    "computernaam", "computermodel", "serienummer", "processor", "cpu_cores", "cpu_max_mhz",
    "ram_gb", "fs_type", "opslag_gb", "mac", "ipv4", "ipv6", "ipv6_linklocal",
]


def to_gb(aantal_bytes):
    return round(aantal_bytes / 1024**3, 1)


def get_system_partition(info):
    # De systeempartitie: C:\ op Windows, / op Linux en macOS (reserve: de grootste partitie).
    storage = info["storage"]
    if os.name == "nt":
        gezocht = os.environ.get("SystemDrive", "C:") + "\\"
    else:
        gezocht = "/"
    if gezocht in storage:
        return storage[gezocht]
    if storage:
        return max(storage.values(), key=lambda p: p["total"])
    return None


def filter_system_info(info):
    result = dict.fromkeys(KOLOMMEN)  # alles op None; wat we vinden vullen we in

    result["computernaam"] = info["network"]["hostname"]
    result["computermodel"] = info["system"]["model"]
    result["serienummer"] = info["system"]["serial"]
    result["processor"] = info["system"]["cpu_name"]
    result["cpu_cores"] = info["cpu"]["physical_cores"]

    freq = info["cpu"]["cpu_freq"]
    if freq and freq["max"]:
        result["cpu_max_mhz"] = round(freq["max"])

    result["ram_gb"] = to_gb(info["memory"]["total"])

    partitie = get_system_partition(info)
    if partitie:
        result["fs_type"] = partitie["fstype"]
        result["opslag_gb"] = to_gb(partitie["total"])

    naam = find_primary_interface(info)
    if naam:
        for a in info["network"]["interfaces"][naam]["addrs"]:
            adres = a["address"].split("%")[0]  # Linux plakt soms "%eth0" achter een IPv6-adres
            if a["family"] == psutil.AF_LINK and result["mac"] is None:
                result["mac"] = adres.upper().replace("-", ":")
            elif a["family"] == socket.AF_INET and result["ipv4"] is None:
                result["ipv4"] = adres
            elif a["family"] == socket.AF_INET6:
                if adres.lower().startswith("fe80"):
                    if result["ipv6_linklocal"] is None:
                        result["ipv6_linklocal"] = adres
                elif result["ipv6"] is None:
                    result["ipv6"] = adres
    return result


def collect_filtered_info():
    # Alles in een keer: verzamelen, aanvullen en filteren.
    info = collect_system_info()
    info["system"] = get_system_details(info)
    return filter_system_info(info)


if __name__ == "__main__":
    for sleutel, waarde in collect_filtered_info().items():
        print(f"{sleutel:15} {waarde}")
