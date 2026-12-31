# Running pf

## Seeing: the log of pf

fw, OpenBSD 8.0, pf:

```console
# tcpdump -n -e -ttt -i pflog0
# tcpdump -n -e -ttt -r /var/log/pflog
```

fw, OpenBSD 8.0, pf:

```text
Dec 22 15:06:20.891268 rule 0/(match) block in on vio1: 10.10.20.10.42392 > 10.10.10.10.22: S ...
```

## Filtering the log

fw, OpenBSD 8.0, pf:

```console
# tcpdump -n -e -ttt -i pflog0 action block and on vio1
# tcpdump -n -e -ttt -r /var/log/pflog host 10.10.20.10 and port 22
```

Debian 13, nftables:

```console
# journalctl -k -f -g 'blocked: '
# journalctl -k --since today -g 'SRC=10.10.20.10.*DPT=22 '
```

## Seeing: states and counters

fw, OpenBSD 8.0, pf:

```console
# pfctl -t blocked -T add 10.10.20.10
# pfctl -k 10.10.20.10
```

Debian 13, nftables:

```console
# nft add element inet fw blocked { 10.10.20.10 }
# conntrack -D -s 10.10.20.10
# conntrack -D -d 10.10.20.10
```

## Blocking addresses without reloading

fw, OpenBSD 8.0, pf:

```console
# pfctl -t blocked -T add 203.0.113.7
# pfctl -t blocked -T show
# pfctl -t blocked -T delete 203.0.113.7
```

Debian 13, nftables:

```console
# nft add element inet fw blocked { 203.0.113.7 }
# nft list set inet fw blocked
# nft delete element inet fw blocked { 203.0.113.7 }
```

## Blocking excessive connections automatically

fw, OpenBSD 8.0, pf:

```text
table <guessers> persist
block in log quick from <guessers>

pass in log on egress inet proto tcp to (egress) port 2222 rdr-to $web \
    keep state (max-src-conn 10, max-src-conn-rate 5/60, \
                overload <guessers> flush global)
```

fw, OpenBSD 8.0, pf:

```text
0 * * * * /sbin/pfctl -t guessers -T expire 86400
```

Debian 13, nftables:

```text
  set attempts { type ipv4_addr; flags dynamic; timeout 1m; }
  set guessers { type ipv4_addr; flags dynamic,timeout; timeout 1d; }
```

Debian 13, nftables:

```text
    # arrival
    ip saddr @guessers drop
```

Debian 13, nftables:

```text
    # forward, before the line with "ct status dnat accept"
    ip daddr $web tcp dport 2222 ct state new \
        add @attempts { ip saddr limit rate over 5/minute } \
        add @guessers { ip saddr } drop
```

## Tidying: anchors

fw, OpenBSD 8.0, pf:

```text
anchor "guestnet" on $guest
load anchor "guestnet" from "/etc/pf.guestnet"
```

fw, OpenBSD 8.0, pf:

```console
# pfctl -a guestnet -nf /etc/pf.guestnet
# pfctl -a guestnet -f /etc/pf.guestnet
# pfctl -a guestnet -sr
```

Debian 13, nftables:

```text
  chain guestnet { }
```

Debian 13, nftables:

```text
    # forward
    iifname $guest jump guestnet
```

Debian 13, nftables: [`/etc/nftables.guestnet`](debian-13/etc/nftables.guestnet)

Debian 13, nftables:

```console
# nft -c -f /etc/nftables.guestnet && nft -f /etc/nftables.guestnet
```

## Keeping old versions

fw, OpenBSD 8.0:

```console
# pkg_add git
# mkdir -m 700 /root/firewall && cd /root/firewall && git init
# cp /etc/pf.conf . && git add pf.conf && git commit -m "State after chapter @setting-up-pf"
```

fw, OpenBSD 8.0:

```console
# install -o jonas -m 600 /etc/pf.conf /home/jonas/
```

admin, Debian 13:

```console
$ scp jonas@10.10.10.1:pf.conf .
```

## The rollback plan

fw, OpenBSD 8.0, pf:

```console
# pfctl -f /etc/pf.conf.good
```

## When the firewall fails

fw, OpenBSD 8.0:

```console
# ifconfig carp0 create
# ifconfig carp0 vhid 1 pass SECRET carpdev vio0 advskew 0 10.10.10.1 netmask 255.255.255.0
```

fw, OpenBSD 8.0, pf:

```text
pass on $lan inet proto carp
pass on $sync proto pfsync
```

## pf on macOS

macOS 26, pf:

```text
block in all
pass in proto tcp from 10.10.10.0/24 to any port 22 flags S/SA keep state
pass in inet proto icmp all icmp-type echoreq keep state
pass out all keep state
```

## Exercise: Three mistakes

fw, OpenBSD 8.0, pf: [`/etc/pf.conf.three-mistakes`](fw/etc/pf.conf.three-mistakes)
