# Netwerk: CML-lab

## Topologie

```
 Mac / LABVM
     |
  [ext-conn]            (CML external connector, bridge naar 10.10.20.0/24)
     |
 [unmanaged switch 1]
     |  e0/0  10.10.20.150  (ip nat outside)
 [ router-1 ]
     |  e0/1  10.123.0.1    (ip nat inside)
 [unmanaged switch 2]
     |
 [Linux server]  10.123.0.x  (Ubuntu 24.04, <SERVER_IP>)
```

## Pad van een pakket (client -> app)

1. Client stuurt naar `10.10.20.150:8050` (app 1) of `:5555` (app 2) of `:2222` (ssh).
2. Switch 1 geeft het door aan router-1 e0/0 (NAT outside).
3. De statische NAT-regel vertaalt bestemming `10.10.20.150:8050` naar `<SERVER_IP>:5050`.
4. Router stuurt via e0/1 (NAT inside) en switch 2 naar de server.
5. De Flask-app antwoordt; de router vertaalt het bronadres terug naar `10.10.20.150:8050`.
6. Omgekeerd (server -> Internet) zorgt PAT (access-list 1 + overload) voor vertaling naar het buitenadres.

Daarom toont app 1 bij "Called via IP Gateway" het adres van de router/gateway en niet van de client.

## Gebruik

1. Vul `<GATEWAY>` en `<SERVER_IP>` in `router-config.txt` in en plak de config in router-1.
2. Geef de server een vast IP in 10.123.0.0/24 met gateway 10.123.0.1.

## Controle

```
show ip interface brief
show ip route
show ip nat translations
show ip nat statistics
show access-lists 1
ping <SERVER_IP>
```

Vanaf de client: `ssh -p 2222 <user>@10.10.20.150`, `curl http://10.10.20.150:8050/`.

## Bekende valkuilen

- De echte gateway is niet altijd `.1`: kijk in de ARP-tabel (`arp -a`) van de Mac/LABVM.
- Foutmelding `Static entry in use`: eerst `clear ip nat translation *`, dan de regel opnieuw invoeren.
- IOL-nodes starten soms niet: gebruik een unmanaged switch.
- IOS reserveert poort 5050, daarom 8050 aan de buitenkant.
