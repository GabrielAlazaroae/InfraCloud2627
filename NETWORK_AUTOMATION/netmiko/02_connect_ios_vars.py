"""Opdracht 2: verbinden met variabelen
Bron: voorbeelden van de leerkracht (PythonExperiments/netmiko), aangepast voor de virtuele CSR1000V (poort 2222 via VPN).
"""
from netmiko import ConnectHandler

v_device_type = "cisco_ios"
v_host        = "10.66.66.1"
v_ssh_port    = 2222
v_username    = "cisco"
v_password    = "cisco123!"
v_secret      = "cisco123!"

device = {
    "device_type": v_device_type,
    "host": v_host,
    "port": v_ssh_port,
    "username": v_username,
    "password": v_password,
    "secret": v_secret,
}

connection = ConnectHandler(**device)
connection.enable()
output = connection.send_command("show ssh")
print(output)
connection.disconnect()
