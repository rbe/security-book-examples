# Setting Up pf on OpenBSD

## Reading a rule

fw, OpenBSD 8.0, pf:

```text
pass in on vio0 inet proto tcp from 10.10.10.10 to 10.10.30.10 port 22
```

## The last matching rule wins

fw, OpenBSD 8.0, pf:

```text
block all
pass in on vio0 proto tcp to port 22
```

fw, OpenBSD 8.0, pf:

```text
block in quick from <blocked>
```

## Building blocks for readable rules

fw, OpenBSD 8.0, pf:

```text
lan = "vio0"
web = "10.10.30.10"
```

fw, OpenBSD 8.0, pf:

```text
pass in on $lan inet proto tcp to $web port { 22 3000 }
```

fw, OpenBSD 8.0, pf:

```text
table <blocked> persist file "/etc/pf.blocked"
```

## Step 1: Switch on forwarding permanently

fw, OpenBSD 8.0:

```console
# echo 'net.inet.ip.forwarding=1' >> /etc/sysctl.conf
# sysctl net.inet.ip.forwarding=1
```

## Step 2: Keep the old file

fw, OpenBSD 8.0:

```console
# cp -p /etc/pf.conf /etc/pf.conf.good
```

## Step 3: Write the ruleset

fw, OpenBSD 8.0, pf: [`/etc/pf.conf`](fw/etc/pf.conf)

Debian 13, nftables: [`/etc/nftables.conf`](debian-13/etc/nftables.conf)

fw, OpenBSD 8.0, pf:

```text
pass in proto tcp to port 22
```

## Step 4: Check without loading

fw, OpenBSD 8.0, pf:

```console
# pfctl -nf /etc/pf.conf
```

fw, OpenBSD 8.0, pf:

```console
# pfctl -vnf /etc/pf.conf
```

## Step 5: Load with a lifeline

fw, OpenBSD 8.0, pf:

```console
# (sleep 120; pfctl -f /etc/pf.conf.good) &
# pfctl -f /etc/pf.conf
```

fw, OpenBSD 8.0, pf:

```console
# kill %1
```

fw, OpenBSD 8.0, pf:

```console
# cp -p /etc/pf.conf /etc/pf.conf.good
```

Debian 13, nftables:

```console
# nft -c -f /etc/nftables.conf
# cp -p /etc/nftables.conf /etc/nftables.good
# (sleep 120; nft -f /etc/nftables.good) &
# nft -f /etc/nftables.conf
```

## The proof

admin, Debian 13, nmap:

```console
# nmap -n -Pn -sS --reason -p 22,3000 10.10.30.10
# nmap -n -Pn -sS --reason -p 22 10.10.10.1
# nmap -n -Pn -sS --reason -p 22 10.10.20.10
```

admin, Debian 13, nmap:

```console
# ip addr add 10.10.10.77/24 dev ens18
# nmap -n -Pn -sS -S 10.10.10.77 -e ens18 -p 22,3000 10.10.30.10
# nmap -n -Pn -sS -S 10.10.10.77 -e ens18 -p 22 10.10.10.1
# ip addr del 10.10.10.77/24 dev ens18
```

## Attaching OpenBSD to the line

fw, OpenBSD 8.0: [`/etc/hostname.vio3`](fw/etc/hostname.vio3)

fw, OpenBSD 8.0: [`/etc/hostname.pppoe0`](fw/etc/hostname.pppoe0)

fw, OpenBSD 8.0, pf:

```text
match on pppoe0 scrub (max-mss 1440)
```

## Translating addresses

fw, OpenBSD 8.0, pf:

```text
match out on egress inet from !(egress:network) to any nat-to (egress:0)
```

## Publishing a service

fw, OpenBSD 8.0, pf:

```text
pass in on egress inet proto tcp to (egress) port { 80 443 } rdr-to $web
```

Debian 13, nftables:

```text
  chain outgoing {
    type nat hook postrouting priority srcnat; policy accept;
    oifname $outside masquerade
  }
  chain incoming {
    type nat hook prerouting priority dstnat; policy accept;
    iifname $outside tcp dport { 80, 443 } dnat ip to $web
  }
```

Debian 13, nftables:

```text
    iifname $outside ct status dnat accept
```

## Blocking impossible addresses

fw, OpenBSD 8.0, pf:

```text
table <private> const { 10/8, 172.16/12, 192.168/16, 127/8, 169.254/16 }
block in quick on egress from <private>
block return out quick on egress to <private>
```

Debian 13, nftables:

```text
  set private {
    type ipv4_addr; flags interval;
    elements = { 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, 127.0.0.0/8, 169.254.0.0/16 }
  }
```

## Assigning addresses and resolving names

fw, OpenBSD 8.0:

```console
# rcctl enable dhcpd unbound
# rcctl set dhcpd flags vio0
```

fw, OpenBSD 8.0: [`/etc/dhcpd.conf`](fw/etc/dhcpd.conf)

fw, OpenBSD 8.0, unbound:

```text
        interface: 10.10.10.1
        access-control: 10.10.10.0/24 allow
```

## The name server validates and filters

fw, OpenBSD 8.0, unbound:

```console
# grep 'validation failure' /var/log/daemon
Dec 28 14:19:54 fw unbound: [20228:0] info: validation failure <broken.lab.example. A IN>: signature crypto failed from 10.0.2.2
```

fw, OpenBSD 8.0, unbound:

```text
        local-zone: "ads.example." always_nxdomain
```

fw, OpenBSD 8.0, unbound:

```console
# unbound-checkconf
# rcctl reload unbound
```

## The way from the office into the internet

fw, OpenBSD 8.0, pf:

```text
mail = "198.51.100.1"        # mail server of your provider
table <internal> const { 10/8, 172.16/12, 192.168/16 }

# --- LAN to the internet ---
pass in on $lan inet proto { tcp udp } from $lan:network to ($lan) port 53       # (21)
pass in on $lan inet proto udp from $lan:network to ($lan) port 123              # (22)
pass in on $lan inet proto tcp from $lan:network to ! <internal> port { 80 443 } # (23)
pass in on $lan inet proto udp from $lan:network to ! <internal> port 443        # (24)
pass in on $lan inet proto tcp from $lan:network to $mail port { 465 993 }       # (25)
```

fw, OpenBSD 8.0, pf:

```text
pass in log on $lan inet from $lan:network to ! <internal>                     # (20)
```

fw, OpenBSD 8.0, pf:

```console
# tcpdump -n -e -ttt -r /var/log/pflog
Dec 24 09:35:12.609919 rule 10/(match) pass in on vio0: 10.10.10.10.40076 > 198.51.100.1.25: S ...
Dec 24 09:35:12.844835 rule 10/(match) pass in on vio0: 10.10.10.10.16483 > 198.51.100.1.8443: S ...
```

Debian 13, nftables:

```text
    # input
    # (21)
    iifname $lan ip daddr 10.10.10.1 meta l4proto { tcp, udp } th dport 53 accept
    # (22)
    iifname $lan ip daddr 10.10.10.1 udp dport 123 accept
```

Debian 13, nftables:

```text
    # forward
# (23)
    iifname $lan oifname $outside tcp dport { 80, 443 } accept
# (24)
    iifname $lan oifname $outside udp dport 443 accept
# (25)
    iifname $lan oifname $outside ip daddr 198.51.100.1 tcp dport { 465, 993 } accept
# (20)
    iifname $lan oifname $outside log prefix "outgoing: " accept
```

fw, OpenBSD 8.0, pf:

```text
table <updates> persist

pass in on $dmz inet proto { tcp udp } from $web to ($dmz) port 53             # (26)
pass in on $dmz inet proto tcp from $web to <updates> port { 80 443 }          # (27)
```

fw, OpenBSD 8.0, pf:

```console
# pfctl -t updates -T replace deb.debian.org security.debian.org
```

fw/web:

```console
fw# pfctl -t updates -T show
web$ dig +short deb.debian.org
```

## Rules for a guest Wi-Fi

fw, OpenBSD 8.0: [`/etc/hostname.vlan20`](fw/etc/hostname.vlan20)

fw, OpenBSD 8.0, pf:

```text
pass in quick on $guest inet proto { tcp udp } from $guest:network to ($guest) port 53 # (28)
pass in quick on $guest inet proto udp from any port 68 to any port 67                 # (29)
block in log quick on $guest inet from any to <internal>
pass in on $guest inet proto tcp from $guest:network to any port { 80 443 }            # (30)
pass in on $guest inet proto udp from $guest:network to any port 443                   # (31)
```

Debian 13, nftables:

```text
    # input
    # (28)
    iifname $guest ip daddr 10.10.20.1 meta l4proto { tcp, udp } th dport 53 accept
    # (29)
    iifname $guest udp sport 68 udp dport 67 accept
```

Debian 13, nftables:

```text
    # forward
# (30)
    iifname $guest oifname $outside tcp dport { 80, 443 } accept
# (31)
    iifname $guest oifname $outside udp dport 443 accept
```

## What is different with IPv6

fw, OpenBSD 8.0, pf:

```text
web6 = "fd10:10:30::10"
admin6 = "fd10:10:10::10"

# Find neighbors: nothing works without this line
pass inet6 proto icmp6 icmp6-type { neighbrsol neighbradv }
pass in inet6 proto icmp6 to self icmp6-type echoreq

pass in on $lan  inet6 proto tcp from $admin6 to ($lan) port 22               # (1)
pass in on $lan  inet6 proto tcp from $admin6 to $web6 port 22                # (3)
pass in on $lan  inet6 proto tcp from $lan:network to $web6 port 3000         # (4)
pass in on $guest inet6 proto tcp from $guest:network to $web6 port 3000      # (5)
pass out inet6
```

Debian 13, nftables:

```text
    # arrival
    icmpv6 type { nd-neighbor-solicit, nd-neighbor-advert } accept
```

Debian 13, nftables:

```text
    # input
    icmpv6 type { nd-neighbor-solicit, nd-neighbor-advert, echo-request } accept
    # (1)
    iifname $lan ip6 saddr fd10:10:10::10 ip6 daddr fd10:10:10::1 tcp dport 22 accept
```

Debian 13, nftables:

```text
    # forward
    iifname $lan  ip6 saddr fd10:10:10::10 ip6 daddr fd10:10:30::10 tcp dport 22 accept
    iifname $lan  ip6 saddr fd10:10:10::/64 ip6 daddr fd10:10:30::10 tcp dport 3000 accept
    iifname $guest ip6 saddr fd10:10:20::/64 ip6 daddr fd10:10:30::10 tcp dport 3000 accept
```

## Exercise: From the matrix to the passed test

fw, OpenBSD 8.0, pf:

```text
pass in on $lan inet proto tcp from $admin to 10.10.20.10 port 22        # (6)
```
