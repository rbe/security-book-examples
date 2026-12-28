# Analyzing Network Traffic

## tcpdump: capturing on the command line

Debian 13:

```console
# tcpdump -ni ens18 'tcp port 80'
```

## Reading three connections

fw, OpenBSD 8.0:

```console
# sysctl net.inet.ip.forwarding=1
net.inet.ip.forwarding: 0 -> 1
```

## Case 1: The connection succeeds

admin, Debian 13:

```console
$ curl -s http://10.10.30.10:3000/ > /dev/null
```

web, Debian 13:

```text
15:06:08.572241 IP 10.10.10.10.38682 > 10.10.30.10.80: Flags [S], seq 254084145, win 64240, length 0
15:06:08.572271 IP 10.10.30.10.80 > 10.10.10.10.38682: Flags [S.], seq 2432224410, ack 254084146, length 0
15:06:08.572282 IP 10.10.10.10.38682 > 10.10.30.10.80: Flags [.], ack 1, length 0
15:06:08.572331 IP 10.10.10.10.38682 > 10.10.30.10.80: Flags [P.], seq 1:75, ack 1, length 74
15:06:08.572337 IP 10.10.30.10.80 > 10.10.10.10.38682: Flags [.], ack 75, length 0
15:06:08.572861 IP 10.10.30.10.80 > 10.10.10.10.38682: Flags [P.], seq 1:187, ack 75, length 186
...
15:06:08.573094 IP 10.10.10.10.38682 > 10.10.30.10.80: Flags [F.], seq 75, ack 217, length 0
15:06:08.573102 IP 10.10.30.10.80 > 10.10.10.10.38682: Flags [F.], seq 217, ack 75, length 0
```

## Case 2: The service is missing

admin, Debian 13:

```console
$ curl http://10.10.30.10:8080/
```

web, Debian 13:

```text
15:03:23.070440 IP 10.10.10.10.54210 > 10.10.30.10.8080: Flags [S], seq 1628658832, length 0
15:03:23.070504 IP 10.10.30.10.8080 > 10.10.10.10.54210: Flags [R.], seq 0, ack 1628658833, length 0
```

## Case 3: Somebody discards the packet

web, Debian 13:

```text
15:06:20.891268 IP 10.10.20.10.42392 > 10.10.30.10.443: Flags [S], seq 4149668323, length 0
15:06:21.911855 IP 10.10.20.10.42392 > 10.10.30.10.443: Flags [S], seq 4149668323, length 0
15:06:22.935843 IP 10.10.20.10.42392 > 10.10.30.10.443: Flags [S], seq 4149668323, length 0
```

## What an eavesdropper sees

web, Debian 13:

```console
# tcpdump -A -ni ens18 'tcp port 80'
```

web, Debian 13:

```text
GET / HTTP/1.1
Host: 10.10.30.10
...
<h1>Secret project list</h1>
```

web, Debian 13:

```console
$ tshark -r tls.pcap -Y tls
    4   0.006523  10.10.10.10 → 10.10.30.10  TLSv1 1649 Client Hello (SNI=web.lab.example)
    6   0.007631  10.10.30.10 → 10.10.10.10  TLSv1.3 1962 Server Hello, Change Cipher Spec, Application Data, ...
    9   0.010405  10.10.10.10 → 10.10.30.10  TLSv1.3 168 Application Data
   11   0.011194  10.10.30.10 → 10.10.10.10  TLSv1.3 581 Application Data, Application Data, Application Data
```

## What a scan looks like from the other side

web, Debian 13:

```console
# tcpdump -ni ens18 'tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn'
```

web, Debian 13:

```text
15:06:25.596167 IP 10.10.10.10.40896 > 10.10.30.10.554: Flags [S], win 1024, length 0
15:06:25.596180 IP 10.10.10.10.40896 > 10.10.30.10.445: Flags [S], win 1024, length 0
15:06:25.596182 IP 10.10.10.10.40896 > 10.10.30.10.110: Flags [S], win 1024, length 0
15:06:25.596184 IP 10.10.10.10.40896 > 10.10.30.10.53: Flags [S], win 1024, length 0
```

## Exercise: The comparison

web, Debian 13:

```console
# tcpdump -ni ens18 -w http.pcap 'host 10.10.30.10 and tcp port 3000'
# tcpdump -ni ens18 -w https.pcap 'host 10.10.30.10 and tcp port 8443'
```

fw, OpenBSD 8.0:

```console
# sysctl net.inet.ip.forwarding=0
```
