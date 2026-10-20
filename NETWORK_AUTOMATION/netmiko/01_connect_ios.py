"""Opdracht 1: verbinden met de router en show ssh uitvoeren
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
output = connection.send_command("show ssh")
print(output)
connection.disconnect()
