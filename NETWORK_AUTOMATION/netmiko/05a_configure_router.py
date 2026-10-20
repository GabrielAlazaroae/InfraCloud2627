"""Opdracht 5A: wachtwoordversleuteling en banner instellen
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

config_commands = [
    "service password-encryption",
    "banner motd #Unauthorized access is prohibited#",
]

output = connection.send_config_set(config_commands)
print(output)

print(connection.save_config())

connection.disconnect()
