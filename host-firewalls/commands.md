# The Firewall on Every Computer

## Linux

Debian 13, ufw:

```console
# ufw default deny incoming
# ufw default allow outgoing
# ufw allow from 192.168.10.20 to any port 22 proto tcp
# ufw enable
# ufw status verbose
```

## Profiles

Windows 11:

```console
PS> Get-NetConnectionProfile
PS> Get-NetFirewallProfile | Select-Object Name, Enabled, DefaultInboundAction, LogBlocked
```

## Solving the task

Windows 11:

```console
PS> Set-NetFirewallProfile -All -Enabled True -DefaultInboundAction Block -DefaultOutboundAction Allow
PS> New-NetFirewallRule -DisplayName "SSH from Jonas" -Direction Inbound `
      -Protocol TCP -LocalPort 22 -RemoteAddress 192.168.10.20 -Action Allow
PS> New-NetFirewallRule -DisplayName "Ping" -Direction Inbound `
      -Protocol ICMPv4 -IcmpType 8 -Action Allow
PS> New-NetFirewallRule -DisplayName "Ping, IPv6" -Direction Inbound `
      -Protocol ICMPv6 -IcmpType 128 -Action Allow
```

Windows 11:

```console
PS> Get-NetFirewallRule -Direction Inbound -Action Allow -Enabled True |
      Where-Object { ($_ | Get-NetFirewallPortFilter).LocalPort -contains '22' } |
      Select-Object DisplayName, Profile
PS> Disable-NetFirewallRule -DisplayName "NAME OF THE OLD RULE"
```

## Log

Windows 11:

```console
PS> Set-NetFirewallProfile -All -LogBlocked True
```

## What pays off on every Windows workplace

Windows 11:

```console
PS> $ports = '139', '445', '3389', '5985', '5986'
PS> $doors = Get-NetFirewallPortFilter -Protocol TCP, UDP |
      Where-Object { $_.LocalPort | Where-Object { $_ -in $ports } } |
      Get-NetFirewallRule | Where-Object { $_.Direction -eq 'Inbound' -and $_.Action -eq 'Allow' }
PS> $doors | Select-Object DisplayName, Enabled, Profile
PS> $doors | Set-NetFirewallRule -RemoteAddress 192.168.10.20
```

Windows 11, nmap:

```console
PS> nmap -Pn -p 139,445,3389,5985,5986 ADDRESS
```

Windows 11:

```console
PS> netsh advfirewall firewall add rule name="SSH from Jonas" dir=in action=allow protocol=TCP localport=22 remoteip=192.168.10.20
```

## macOS

macOS 26:

```console
# FW=/usr/libexec/ApplicationFirewall/socketfilterfw
# $FW --setglobalstate on
# $FW --setstealthmode on
# $FW --getglobalstate
# $FW --listapps
```
