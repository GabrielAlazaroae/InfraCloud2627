# primary_interface.py ; zoekt de "primaire" netwerkinterface
#
# Criterium 1: de interface waarlangs de computer het internet bereikt. We vragen aan het
#              besturingssysteem welk eigen IP-adres het zou gebruiken voor een verbinding naar het
#              internet (er wordt niets verstuurd) en zoeken de interface met dat adres.
# Criterium 2 (reserve, als er geen internet is): de interface die aan staat, een bruikbaar
#              IPv4-adres heeft (niet 127.x of 169.254.x) en het meeste verkeer ontving.
import socket


def get_default_route_ipv4():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))  # bij UDP wordt er niets verstuurd
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


def is_usable_ipv4(address):
    return not (address.startswith("127.") or address.startswith("169.254."))


def find_primary_interface(info):
    interfaces = info["network"]["interfaces"]

    # Criterium 1
    route_ip = get_default_route_ipv4()
    if route_ip:
        for name, iface in interfaces.items():
            for a in iface["addrs"]:
                if a["family"] == socket.AF_INET and a["address"] == route_ip:
                    return name

    # Criterium 2
    best_name, best_traffic = None, -1
    for name, iface in interfaces.items():
        if not (iface["stats"] or {}).get("isup"):
            continue
        has_ipv4 = any(a["family"] == socket.AF_INET and is_usable_ipv4(a["address"])
                       for a in iface["addrs"])
        if not has_ipv4:
            continue
        traffic = (iface["io"] or {}).get("bytes_recv", 0)
        if traffic > best_traffic:
            best_name, best_traffic = name, traffic
    return best_name
