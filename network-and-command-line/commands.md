# Network and Command Line

## Question 1: Which addresses do I have?

Debian 13:

```console
$ ip -br addr
lo               UNKNOWN        127.0.0.1/8
ens18            UP             192.168.10.10/24
```

## Question 2: Where do my packets go?

Debian 13:

```console
$ ip route
default via 192.168.10.1 dev ens18
192.168.10.0/24 dev ens18 proto kernel scope link src 192.168.10.10
```

Debian 13:

```console
$ ip route get 192.168.10.10
192.168.10.10 dev ens18 src 192.168.10.20 uid 1000
$ ip route get 192.0.2.10
192.0.2.10 via 192.168.10.1 dev ens18 src 192.168.10.20 uid 1000
```

## Question 3: Who is listening on my computer?

Debian 13:

```console
# ss -tulpn
Netid State  Recv-Q Send-Q Local Address:Port Peer Address:PortProcess
tcp   LISTEN 0      200          0.0.0.0:5432      0.0.0.0:*    users:(("postgres",pid=7313,fd=6))
tcp   LISTEN 0      50           0.0.0.0:445       0.0.0.0:*    users:(("smbd",pid=7304,fd=27))
tcp   LISTEN 0      128          0.0.0.0:22        0.0.0.0:*    users:(("sshd",pid=7301,fd=6))
```

Windows 11:

```console
PS> Get-NetTCPConnection -State Listen |
      Select-Object LocalAddress, LocalPort,
        @{n='Program'; e={(Get-Process -Id $_.OwningProcess).ProcessName}} |
      Sort-Object LocalPort
```

OpenBSD 8.0:

```console
# fstat | grep internet
```

## Checking a single port from outside

Debian 13:

```console
# apt install netcat-openbsd
```

Debian 13:

```console
$ nc -vz -w 3 192.168.10.10 8080
nc: connect to 192.168.10.10 port 8080 (tcp) failed: Connection refused
```

Debian 13:

```console
$ nc -vz -w 3 192.168.10.10 443
nc: connect to 192.168.10.10 port 443 (tcp) timed out: Operation now in progress
```

Windows 11:

```console
PS> Test-NetConnection 192.168.10.10 -Port 443
```

## Exercise: Taking stock

Linux, macOS:

```console
$ nc -l 8000
```

Windows 11:

```console
PS> $door = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Any, 8000)
PS> $door.Start()
PS> $door.Pending()
```

Linux, macOS:

```console
$ nc -l 127.0.0.1 8000
```

Windows 11:

```console
PS> $program = (Get-Process -Id $PID).Path
PS> $exceptions = Get-NetFirewallApplicationFilter |
      Where-Object Program -eq $program | Get-NetFirewallRule
PS> $exceptions | Select-Object DisplayName, Profile, Action
PS> $exceptions | Remove-NetFirewallRule
```
