"""Opdracht 3B: interfaces, CDP-buren en routes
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

for cmd in ["show ip interface brief", "show cdp neighbors", "show ip route"]:
    print("=" * 20, cmd, "=" * 20)
    print(connection.send_command(cmd))

connection.disconnect()
