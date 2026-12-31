# The Lab

## Step 1: Three networks without an exit

Proxmox VE:

```console
# cp /etc/network/interfaces /root/interfaces.before-lab
```

Proxmox VE:

```text
auto vmbr10
iface vmbr10 inet manual
        bridge-ports none
        bridge-stp off
        bridge-fd 0
        post-up sysctl -w net.ipv6.conf.vmbr10.disable_ipv6=1
# Lab: LAN
```

Proxmox VE:

```text
auto vmbr20
iface vmbr20 inet manual
        bridge-ports none
        bridge-stp off
        bridge-fd 0
        post-up sysctl -w net.ipv6.conf.vmbr20.disable_ipv6=1
# Lab: guest network

auto vmbr30
iface vmbr30 inet manual
        bridge-ports none
        bridge-stp off
        bridge-fd 0
        post-up sysctl -w net.ipv6.conf.vmbr30.disable_ipv6=1
# Lab: DMZ
```

Proxmox VE:

```console
# ifreload -a
# ip -br addr show dev vmbr10
```

## Step 2: The firewall with OpenBSD

Proxmox VE:

```console
# cd /var/lib/vz/template/iso
# wget https://cdn.openbsd.org/pub/OpenBSD/8.0/amd64/install80.iso
# wget https://cdn.openbsd.org/pub/OpenBSD/8.0/amd64/SHA256
# sha256sum -c --ignore-missing SHA256
install80.iso: OK
```

Proxmox VE:

```console
# qm create 201 --name fw --ostype other --memory 1024 --cores 1 \
    --scsihw virtio-scsi-pci --scsi0 local-lvm:32 \
    --ide2 local:iso/install80.iso,media=cdrom \
    --net0 virtio,bridge=vmbr10 \
    --net1 virtio,bridge=vmbr20 \
    --net2 virtio,bridge=vmbr30 \
    --boot 'order=scsi0;ide2'
# qm start 201
```

fw, OpenBSD 8.0:

```console
# cat /etc/hostname.vio0
inet 10.10.10.1 0xffffff00
```

## Step 3: A template for the Debian machines

Proxmox VE:

```console
# qm create 900 --name debian-template --ostype l26 --memory 2048 --cores 2 \
    --scsihw virtio-scsi-pci --scsi0 local-lvm:20 \
    --ide2 local:iso/debian-13-amd64-netinst.iso,media=cdrom \
    --net0 virtio,bridge=vmbr0 \
    --boot 'order=scsi0;ide2'
# qm start 900
```

Debian 13:

```console
# apt update && apt full-upgrade
# apt install nmap ndiff tcpdump tshark podman curl netcat-openbsd openssl \
    gnupg signify-openbsd git wireguard-tools rsync rsyslog \
    sudo lynis nginx samba smbclient shellcheck conntrack \
    unattended-upgrades debsecan ipset suricata apache2-utils \
    restic jq bind9-dnsutils
# for s in nginx smbd nmbd winbind samba-ad-dc suricata exim4; do systemctl disable --now $s; done
```

Debian 13, Podman:

```console
$ podman pull docker.io/bkimminich/juice-shop:v20.5.0
$ podman pull ghcr.io/zaproxy/zaproxy:stable
```

Debian 13:

```console
# git clone https://github.com/rbe/security-book-examples \
    /opt/security-book-examples
```

Proxmox VE:

```console
# qm shutdown 900
# qm clone 900 211 --name admin --full
# qm clone 900 221 --name guest  --full
# qm clone 900 231 --name web   --full
# qm set 211 --net0 virtio,bridge=vmbr10
# qm set 221 --net0 virtio,bridge=vmbr20
# qm set 231 --net0 virtio,bridge=vmbr30
```

## Step 4: Assigning addresses

admin, Debian 13:

```text
auto ens18
iface ens18 inet static
        address 10.10.10.10/24
        gateway 10.10.10.1
```

admin, Debian 13:

```console
# hostnamectl set-hostname admin
# rm /etc/ssh/ssh_host_*
# dpkg-reconfigure openssh-server
# reboot
```

## Step 5: Starting the vulnerable application

web, Debian 13, Podman:

```console
$ podman run -d --name juice -p 10.10.30.10:3000:3000 docker.io/bkimminich/juice-shop:v20.5.0
$ podman ps
```

web, Debian 13:

```console
$ curl -sI http://10.10.30.10:3000 | head -1
HTTP/1.1 200 OK
```

## Step 6: The way back

Proxmox VE:

```console
# for vm in 201 211 221 231; do qm snapshot $vm clean --description "Clean state of the lab"; done
# qm listsnapshot 231
```

Proxmox VE:

```console
# qm rollback 231 clean
```

## From chapter @central-login on: a workplace with a browser

Proxmox VE:

```console
# qm clone 900 212 --name office --full
# qm start 212
```

office, Debian 13:

```console
# apt update && apt install xfce4 lightdm firefox-esr
# poweroff
```

Proxmox VE:

```console
# qm set 212 --net0 virtio,bridge=vmbr10
# qm start 212
```

## Proving the separation

Proxmox VE:

```console
# for vm in 201 211 221 231; do qm config $vm | grep '^net'; done
```
