# Setting Up and Running a VPN

## Step 2: Key and interface on `fw`

fw, OpenBSD 8.0, WireGuard:

```console
# umask 077
# openssl rand -base64 32
```

fw, OpenBSD 8.0, WireGuard: [`/etc/hostname.wg0`](fw/etc/hostname.wg0)

fw, OpenBSD 8.0, WireGuard:

```console
# chmod 640 /etc/hostname.wg0
# sh /etc/netstart wg0
# ifconfig wg0 | grep wgpubkey
```

## Step 3: Key and file on the laptop

guest, Debian 13, WireGuard:

```console
# umask 077
# wg genkey | tee /etc/wireguard/private | wg pubkey
```

guest, Debian 13, WireGuard: [`/etc/wireguard/office.conf`](guest/etc/wireguard/office.conf)

## Step 4: Introduce the laptop to `fw`

fw, OpenBSD 8.0, WireGuard:

```text
wgpeer PUBLIC_KEY_LAPTOP wgaip 10.10.40.2/32 wgdescr "jonas-laptop"
```

## Step 5: Rules

fw, OpenBSD 8.0, pf:

```text
remote = "10.10.40.0/24"

# --- Remote access ---
pass in on $guest inet proto udp to ($guest) port 51820    # (7)
pass in on wg0 inet proto tcp from $remote to $web port 22 # (8)
```

Debian 13, nftables:

```text
    # input
    # (7)
    iifname $guest udp dport 51820 accept
```

Debian 13, nftables:

```text
    # forward
    # (8)
    iifname "wg0" ip saddr 10.10.40.0/24 ip daddr $web tcp dport 22 accept
```

## Step 6: Connect and prove

guest, Debian 13, WireGuard:

```console
# wg-quick up office
# wg show
```

## Names through the tunnel

fw, OpenBSD 8.0, unbound:

```text
        interface: 10.10.40.1
        access-control: 10.10.40.0/24 allow
        local-data: "web.lab.example. IN A 10.10.30.10"
```

fw, OpenBSD 8.0, pf:

```text
pass in on wg0 inet proto { tcp udp } from 10.10.40.0/24 to 10.10.40.1 port 53 # (19)
```

fw, OpenBSD 8.0, unbound:

```console
# unbound-checkconf
# pfctl -f /etc/pf.conf
# rcctl enable unbound
# rcctl restart unbound
```

guest, Debian 13:

```console
$ dig +short @10.10.40.1 web.lab.example
10.10.30.10
$ dig +short +time=2 +tries=1 @10.10.20.1 web.lab.example
```

Debian 13, nftables:

```text
    # (19)
    iifname "wg0" ip saddr 10.10.40.0/24 ip daddr 10.10.40.1 meta l4proto { tcp, udp } th dport 53 accept
```

## With WireGuard

fw, OpenBSD 8.0, WireGuard:

```text
inet alias 10.10.42.1 255.255.255.0
wgpeer PUBLIC_KEY_BRANCH wgendpoint 198.51.100.7 51820 wgaip 10.10.42.2/32 wgaip 10.30.10.0/24 wgdescr "branch"
!route add -inet 10.30.10.0/24 10.10.42.2
```

## With IPsec and iked

fw, OpenBSD 8.0, iked: [`/etc/iked.conf`](fw/etc/iked.conf)

fw, OpenBSD 8.0, iked:

```console
# iked -n
# rcctl enable iked
# rcctl start iked
# ipsecctl -sa
```

## Operation

fw, OpenBSD 8.0, WireGuard:

```console
# ifconfig wg0 -wgpeer PUBLIC_KEY_LAPTOP
```

## When the tunnel is up but pages hang

fw, OpenBSD 8.0, pf:

```text
match on wg0 scrub (max-mss 1360)
```

Debian 13, nftables:

```text
    oifname "wg0" tcp flags syn tcp option maxseg size set 1360
```

## An access that opens only on call

fw, OpenBSD 8.0, WireGuard:

```text
inet alias 10.10.41.1 255.255.255.0
wgpeer PUBLIC_KEY_TECHNICIAN wgaip 10.10.41.2/32
```

fw, OpenBSD 8.0, pf:

```text
maintenance = "10.10.41.0/24"
anchor "maintenance" in on wg0 from $maintenance                         # (15)
```

fw, OpenBSD 8.0, pf: [`/etc/pf.maintenance`](fw/etc/pf.maintenance)

fw, OpenBSD 8.0, pf:

```console
# echo 'pfctl -a maintenance -F rules; pfctl -k 10.10.41.2' | at now + 2 hours
# pfctl -a maintenance -f /etc/pf.maintenance
```

fw, OpenBSD 8.0, pf:

```console
# pfctl -a maintenance -F rules
# pfctl -k 10.10.41.2
```

Debian 13, nftables:

```console
# nft add rule inet fw maintenance ip saddr 10.10.41.2 ip daddr 10.10.30.10 tcp dport 22 accept
# nft flush chain inet fw maintenance
# conntrack -D -s 10.10.41.2
```
