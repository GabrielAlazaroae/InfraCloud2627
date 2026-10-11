# show_structure.py ; toont de structuur (de sleutels) van de dict die collect_sysinfo.py teruggeeft
from collect_sysinfo import collect_system_info

info = collect_system_info()

print("Bovenste laag :", list(info.keys()))
print("cpu           :", list(info["cpu"].keys()))
print("memory        :", list(info["memory"].keys()))
print("storage       :", list(info["storage"].keys()))
print("network       :", list(info["network"].keys()))
print("interfaces    :", list(info["network"]["interfaces"].keys()))
