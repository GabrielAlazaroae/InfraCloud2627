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
show_version = connection.send_command("show version")
connection.disconnect()

def val(m):
    return m.group(1) if m else "Unknown"

hostname = val(re.search(r"(\S+) uptime is", show_version))
model    = val(re.search(r"cisco\s+(\S+)\s+\(\S+\)\s+processor", show_version, re.IGNORECASE))
serial   = val(re.search(r"Processor board ID (\S+)", show_version))
version  = val(re.search(r"Cisco IOS XE Software, Version (\S+)", show_version))

print("Device Information")
print("------------------")
print(f"Hostname: {hostname}")
print(f"Model: Cisco {model}")
print(f"Serial Number: {serial}")
print(f"IOS Version: IOS-XE {version}")
