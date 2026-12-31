# Securing Large Networks: The Example of a University

## The zones of a university

Debian 13:

```console
$ ssh -J jump.university.example admin@10.20.190.20
```

## VLANs on OpenBSD

fw, OpenBSD 8.0: [`/etc/hostname.vlan130`](fw/etc/hostname.vlan130)

## The rule set: limits from the center, decisions on site

fw, OpenBSD 8.0, pf:

```text
# --- Macros (excerpt) ---
administration = "vlan110"
students       = "vlan120"
physics        = "vlan130"
informatics    = "vlan140"
server         = "vlan150"
management     = "vlan190"
institutes     = "{ vlan130 vlan140 }"
vpn_staff      = "vlan200"
vpn_students   = "vlan210"
users          = "{ vlan110 vlan120 vlan130 vlan140 vlan200 vlan210 }"
proxy          = "10.20.150.10"
database       = "10.20.160.10"
```

fw, OpenBSD 8.0, pf:

```text
table <core>    const { 10.20.110.0/24, 10.20.160.0/24, 10.20.170.0/24, 10.20.190.0/24 }
table <labs>  const { 10.20.130.0/24, 10.20.140.0/24 }
table <blocked> persist

set block-policy drop
set skip on lo
block log all
antispoof log quick for { vlan110 vlan120 vlan130 vlan140 vlan150 vlan160 vlan170 vlan180 vlan190 vlan200 vlan210 }
block in log quick from <blocked>
```

fw, OpenBSD 8.0, pf:

```text
# --- Stage 1: central borders, on the way in ---
# No user network ever reaches the core
block in log quick on $users inet from any to <core>

# Applications are available only through the web proxy
pass in on $users inet proto tcp to $proxy port 443                  # (10)
pass in on $server inet proto tcp from $proxy to $database port 5432 # (11)

# Between labs and from the remote access of the staff: possible
# in principle, the target institute decides in stage 2
pass in on { $informatics $vpn_staff } inet proto tcp to <labs>      # (12)

# The management zone may administer
pass in on $management inet proto tcp to any port 22                 # (13)
```

fw, OpenBSD 8.0, pf:

```text
# --- Stage 2: on the way out ---
pass out inet
block out log on $institutes inet
pass out on $institutes inet proto tcp from $management:network to any port 22
anchor "institute/physics"    out on $physics
anchor "institute/informatics" out on $informatics
load anchor "institute/physics"    from "/etc/pf.institute.physics"
load anchor "institute/informatics" from "/etc/pf.institute.informatics"
```

fw, OpenBSD 8.0, pf: [`/etc/pf.institute.physics`](fw/etc/pf.institute.physics)

fw, OpenBSD 8.0, pf:

```console
# pfctl -a institute/physics -nf /etc/pf.institute.physics
# pfctl -a institute/physics -f /etc/pf.institute.physics
```

Debian 13, nftables:

```text
  chain forward {
    type filter hook forward priority filter; policy drop;
    ct state established,related accept
    iifname $users ip daddr @core drop
    iifname $users ip daddr $proxy tcp dport 443 accept
    iifname { "vlan130", "vlan140", "vlan200" } ip daddr @labs jump labs_target
    iifname "vlan190" tcp dport 22 accept
  }
  chain labs_target {
    oifname "vlan130" jump physics
    oifname "vlan140" jump informatics
  }
  chain physics { }
  chain informatics { }
```

## Rules for a guest Wi-Fi

fw, OpenBSD 8.0: [`/etc/hostname.vlan20`](fw/etc/hostname.vlan20)

fw, OpenBSD 8.0, pf:

```text
guest  = "vlan20"
table <internal> const { 10/8, 172.16/12, 192.168/16 }

pass in on $guest inet proto { tcp udp } to ($guest) port 53
pass in on $guest inet proto udp from any port 68 to any port 67
block in log quick on $guest inet from any to <internal>
pass in on $guest inet proto tcp to any port { 80 443 }
pass in on $guest inet proto udp to any port 443
```

fw, OpenBSD 8.0, pf:

```text
pass in quick on $guest inet proto { tcp udp } to ($guest) port 53
```

## OpenBSD as a client and access point

OpenBSD 8.0: [`/etc/hostname.iwx0`](openbsd-8-0/etc/hostname.iwx0)

## Two firewalls

fw, OpenBSD 8.0: [`/etc/hostname.carp130`](fw/etc/hostname.carp130)

fw, OpenBSD 8.0: [`/etc/hostname.pfsync0`](fw/etc/hostname.pfsync0)

fw, OpenBSD 8.0, pf:

```text
pass quick on vlan inet proto carp keep state (no-sync)
pass quick on vio3 inet proto pfsync keep state (no-sync)
```

## Exceptions with an expiry date

fw, OpenBSD 8.0, pf:

```text
pass out inet proto tcp from 10.20.140.0/24 to $instrument port 443   # (P1) evaluation, until 2027-03-31
```

fw, OpenBSD 8.0: [`expired.sh`](fw/expired.sh)

fw, OpenBSD 8.0:

```console
# sh expired.sh /etc/pf.conf /etc/pf.institute.*
```

## Exercise: The stolen account

Proxmox VE:

```console
# qm set 241 --net0 virtio,bridge=vmbr40,tag=120
```
