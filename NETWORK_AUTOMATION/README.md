# NETWORK_AUTOMATION - Netmiko en Ansible

Automatisering van een virtuele **Cisco CSR1000V** (IOS XE 16.09.05), eerst met **Python en Netmiko**, daarna met **Ansible-playbooks**. De nummering volgt de cursus (*Opdracht N = Experiment N*) van de les van 14/10/2026, met deadline 21/10/2026.

- De router is bereikbaar via het **WireGuard-VPN** op `10.66.66.1`, SSH-poort **2222**.
- De voorbeelden komen uit de repositories van de leerkracht ([PythonExperiments](https://github.com/yroosel/PythonExperiments), [IaCExperiments](https://github.com/yroosel/IaCExperiments)) en zijn aangepast voor deze router.
- Alles is uitgevoerd tegen de echte router; de uitvoer staat in `voorbeeld_output/`.

| Opdracht | Tool | Bestand |
| --- | --- | --- |
| 1 | Netmiko | `netmiko/01_connect_ios.py` |
| 2 | Netmiko | `netmiko/02_connect_ios_vars.py` |
| 3A, 3B | Netmiko + regex | `netmiko/03a_gather_information_regex.py`, `netmiko/03b_show_commands.py` |
| 4 | Netmiko | `netmiko/04_device_info.py` (uitvoer omleiden met `>`) |
| 5A, 5B | Netmiko | `netmiko/05a_configure_router.py`, `netmiko/05b_verify_config.py` |
| 6 | Ansible `ios_facts` | `ansible/playbooks/router_ios_facts_hw_if.yaml` |
| 7A | Ansible `ios_command` | `ansible/playbooks/router_ios_command_gather_ip_interfaces.yaml` |
| 7B | Ansible `ios_command` + `fact_diff` | `router_ios_command_save_baseline.yaml`, `router_ios_command_compare_config.yaml` |
| 8 | Ansible (compliance) | niet uitgevoerd (geen essentieel experiment) |
| 9A, 9B | Ansible `ios_config` | `router_ios_config_loopback_interfaces.yaml`, `router_ios_config_no_loopback_interfaces.yaml` |

`Opdracht_1-9_Netmiko_Ansible.ipynb` bevat alles in volgorde, met uitleg per opdracht en een tabel *Problemen en oplossingen*.

## Ansible uitvoeren

```bash
pip3 install ansible netmiko
ansible-galaxy collection install cisco.ios ansible.netcommon ansible.utils
cd ansible
mkdir -p backups baselines diffs
ansible-playbook playbooks/router_ios_facts_hw_if.yaml
```

Let op: `ansible.cfg` bevat `look_for_keys = False` onder `[paramiko_connection]`. Zonder die regel sluit de oude SSH-server van de router de verbinding voor het wachtwoord aan bod komt (`Failed to authenticate: ... transport shut down or saw EOF`).

## Niet in de repository
De baseline (`baselines/`), het diff-bestand (`diffs/`) en het facts-bestand (`backups/`) bevatten de volledige router-configuratie en staan daarom niet op GitHub; ze worden bij het uitvoeren van de playbooks aangemaakt.

`hosts` bevat de gegevens van de **labo-router** (geen productie).
