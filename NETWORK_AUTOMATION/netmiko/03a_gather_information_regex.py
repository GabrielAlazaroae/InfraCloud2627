"""Opdracht 3A: toestelinfo uit show version met reguliere expressies
Bron: voorbeelden van de leerkracht (PythonExperiments/netmiko), aangepast voor de virtuele CSR1000V (poort 2222 via VPN).
"""
import re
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

output = connection.send_command("show version")

hostname = re.search(r"(\S+) uptime is", output)
model    = re.search(r"cisco\s+(\S+)\s+\(\S+\)\s+processor", output, re.IGNORECASE)
serial   = re.search(r"Processor board ID (\S+)", output)
version  = re.search(r"Cisco IOS XE Software, Version (\S+)", output)
uptime   = re.search(r"uptime is (.+)", output)

def val(m):
    return m.group(1) if m else "Unknown"

print("Device Information")
print("------------------")
print("Hostname:", val(hostname))
print("Model:", "Cisco " + val(model))
print("Serial Number:", val(serial))
print()
print("Software Information")
print("--------------------")
print("IOS Version: IOS-XE", val(version))
print("System Uptime:", val(uptime))

connection.disconnect()
