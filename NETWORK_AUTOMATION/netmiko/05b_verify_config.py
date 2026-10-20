"""Opdracht 5B: controleren in de running-config
Bron: voorbeelden van de leerkracht (PythonExperiments/netmiko), aangepast voor de virtuele CSR1000V (poort 2222 via VPN).
"""
from netmiko import ConnectHandler

device = {
    "device_type": "cisco_ios",
    "host": "10.66.66.1",
    "port": 2222,
    "username": "cisco",
    "password": "cisco123!",
    "secret": "cisco123!",
}

connection = ConnectHandler(**device)
connection.enable()
running = connection.send_command("show running-config")
connection.disconnect()

checks = {
    "service password-encryption": "service password-encryption" in running,
    "banner motd": "Unauthorized access is prohibited" in running,
}

for name, ok in checks.items():
    print(f"{'OK' if ok else 'ONTBREEKT'}  {name}")

print()
for line in running.splitlines():
    if "service password-encryption" in line or "banner motd" in line:
        print(line)
