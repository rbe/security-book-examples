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

web, Debian 13, nginx:

```console
# echo '<h1>Secret project list</h1>' > /var/www/html/projects.html
# systemctl start nginx
```

## Case 1: The connection succeeds

admin, Debian 13:

```console
$ curl -s http://10.10.30.10/projects.html
```

web, Debian 13:

```text
12:31:02.101426 IP 10.10.10.10.45292 > 10.10.30.10.80: Flags [S], seq 2064008250, win 64240, length 0
12:31:02.101432 IP 10.10.30.10.80 > 10.10.10.10.45292: Flags [S.], seq 2070270317, ack 2064008251, length 0
12:31:02.101440 IP 10.10.10.10.45292 > 10.10.30.10.80: Flags [.], ack 1, length 0
12:31:02.101474 IP 10.10.10.10.45292 > 10.10.30.10.80: Flags [P.], seq 1:89, ack 1, length 88: HTTP: GET ...
12:31:02.101476 IP 10.10.30.10.80 > 10.10.10.10.45292: Flags [.], ack 89, length 0
12:31:02.103423 IP 10.10.30.10.80 > 10.10.10.10.45292: Flags [P.], seq 1:259, ack 89, length 258: HTTP: ...
...
12:31:02.103547 IP 10.10.10.10.45292 > 10.10.30.10.80: Flags [F.], seq 89, ack 259, length 0
12:31:02.103578 IP 10.10.30.10.80 > 10.10.10.10.45292: Flags [F.], seq 259, ack 90, length 0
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

guest, Debian 13:

```text
12:31:08.123968 IP 10.10.20.10.43334 > 10.10.30.10.80: Flags [S], seq 1764836592, length 0
12:31:09.143305 IP 10.10.20.10.43334 > 10.10.30.10.80: Flags [S], seq 1764836592, length 0
12:31:10.167311 IP 10.10.20.10.43334 > 10.10.30.10.80: Flags [S], seq 1764836592, length 0
```

## What an eavesdropper sees

web, Debian 13:

```console
# tcpdump -A -ni ens18 'tcp port 80'
```

web, Debian 13:

```text
GET /projects.html HTTP/1.1
Host: 10.10.30.10
...
<h1>Secret project list</h1>
```

web, Debian 13, OpenSSL:

```console
$ mkdir page && cp /var/www/html/projects.html page && cd page
$ openssl s_server -accept 8443 -key ../key.pem -cert ../certificate.pem -WWW
```

admin, Debian 13:

```console
$ scp 10.10.30.10:certificate.pem .
# echo '10.10.30.10 web.lab.example' >> /etc/hosts
$ curl --cacert certificate.pem https://web.lab.example:8443/projects.html
```

web, Debian 13:

```console
$ tshark -r tls.pcap -Y tls
    4   0.001660  10.10.10.10 → 10.10.30.10  TLSv1.2 1641 Client Hello (SNI=web.lab.example)
    6   0.002442  10.10.30.10 → 10.10.10.10  TLSv1.3 1957 Server Hello, Change Cipher Spec, Application Data, ...
    9   0.003139  10.10.10.10 → 10.10.30.10  TLSv1.3 185 Application Data
   10   0.003175  10.10.30.10 → 10.10.10.10  TLSv1.3 321 Application Data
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
