# What Is in My Network? Taking Stock with nmap

## Step one: who is there?

Debian 13, nmap:

```console
# nmap -sn 192.168.10.0/24
Nmap scan report for 192.168.10.1
Host is up (0.000066s latency).
MAC Address: 3C:37:12:5A:0E:91 (AVM Audiovisuelles Marketing und Computersysteme GmbH)
Nmap scan report for 192.168.10.10
Host is up (0.0000080s latency).
MAC Address: 18:66:DA:7C:19:D4 (Dell)
Nmap scan report for 192.168.10.50
Host is up (0.000029s latency).
MAC Address: 00:1B:A9:C4:02:6F (Brother industries)
...
Nmap done: 256 IP addresses (5 hosts up) scanned in 28.01 seconds
```

Debian 13, nmap:

```console
$ nmap -sL -n 192.168.10.0/28
```

## Step two: which doors are there?

Debian 13, nmap:

```console
# nmap -sS --reason -p 22,80,443,445 192.168.10.10
PORT    STATE  SERVICE      REASON
22/tcp  open   ssh          syn-ack ttl 64
80/tcp  closed http         reset ttl 64
443/tcp closed https        reset ttl 64
445/tcp open   microsoft-ds syn-ack ttl 64
```

## The difficult case of UDP

Debian 13, nmap:

```console
# nmap -sU --reason -p 53,161 192.168.10.10
PORT    STATE  SERVICE REASON
53/udp  closed domain  port-unreach ttl 64
161/udp closed snmp    port-unreach ttl 64
```

## Step three: what is behind them?

Debian 13, nmap:

```console
# nmap -sV -p 22,445,5432 192.168.10.10
PORT     STATE SERVICE     VERSION
22/tcp   open  ssh         OpenSSH 10.0p2 Debian 7+deb13u4 (protocol 2.0)
445/tcp  open  netbios-ssn Samba smbd 4
5432/tcp open  postgresql  PostgreSQL DB 9.6.0 or later
```

## Step four: a closer look with scripts

Debian 13, nmap:

```console
# nmap --script smb-protocols -p 445 192.168.10.10
445/tcp open  microsoft-ds

Host script results:
| smb-protocols:
|   dialects:
|     2:0:2
|     2:1:0
|     3:0:0
|     3:0:2
|_    3:1:1
```

Debian 13, nmap:

```console
$ nmap --script-help ssl-enum-ciphers
```

## From the scan to the inventory

Debian 13, nmap:

```console
# nmap -sS -sV -oA inventory-2026-12-25 192.168.10.0/24
```

Debian 13, nmap:

```console
$ ndiff inventory-2026-11-25.xml inventory-2026-12-25.xml
 192.168.10.10, 18:66:DA:7C:19:D4:
-Not shown: 996 closed ports
+Not shown: 997 closed ports
 PORT     STATE SERVICE    VERSION
-5432/tcp open  postgresql PostgreSQL DB 9.6.0 or later
```
