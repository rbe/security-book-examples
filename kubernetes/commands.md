# Kubernetes: Many Containers, One Cluster

## Step 1: A network of its own

Proxmox VE:

```console
# ifreload -a
# qm clone 900 217 --name cluster --full
# qm set 217 --memory 4096
# qm start 217
```

## Step 2: Download while there is internet

cluster, Debian 13:

```console
# apt update && apt install ipset
```

cluster, Debian 13, K3s:

```console
# mkdir k3s && cd k3s
# V=https://github.com/k3s-io/k3s/releases/download/v1.37.4%2Bk3s1
# wget $V/k3s $V/k3s-airgap-images-amd64.tar.zst $V/sha256sum-amd64.txt
# sha256sum -c --ignore-missing sha256sum-amd64.txt
# install -m 0755 k3s /usr/local/bin/k3s
# mkdir -p /var/lib/rancher/k3s/agent/images
# cp k3s-airgap-images-amd64.tar.zst /var/lib/rancher/k3s/agent/images/
```

cluster, Debian 13, K3s:

```console
# podman pull docker.io/nginxinc/nginx-unprivileged:alpine
# podman save -o /var/lib/rancher/k3s/agent/images/web.tar \
    docker.io/nginxinc/nginx-unprivileged:alpine
```

cluster, Debian 13, K3s: [`/etc/rancher/k3s/config.yaml`](cluster/etc/rancher/k3s/config.yaml)

cluster, Debian 13, K3s:

```console
# wget -O install.sh https://get.k3s.io
# less install.sh
# INSTALL_K3S_SKIP_DOWNLOAD=true INSTALL_K3S_SKIP_START=true sh install.sh
```

## Step 3: Move and start

Proxmox VE:

```console
# qm shutdown 217
# qm set 217 --net0 virtio,bridge=vmbr60
# qm start 217
```

cluster, Debian 13, K3s:

```console
# kubectl get nodes
# kubectl get pods -A
```

## Step 4: Three services

cluster, Debian 13, K3s: [`services.yaml`](cluster/services.yaml)

cluster, Debian 13, K3s:

```console
# kubectl apply -f services.yaml
# kubectl -n services get pods
```

## Who may reach whom?

cluster, Debian 13, K3s:

```console
# kubectl -n services exec accounting -- curl -sS -m 5 -o /dev/null -w '%{http_code}\n' http://pdf
200
# kubectl -n services exec webshop -- curl -sS -m 5 -o /dev/null -w '%{http_code}\n' http://pdf
200
```

cluster, Debian 13, K3s: [`rules.yaml`](cluster/rules.yaml)

cluster, Debian 13, K3s:

```console
# kubectl apply -f rules.yaml
# kubectl -n services exec accounting -- curl -sS -m 5 -o /dev/null -w '%{http_code}\n' http://pdf
200
# kubectl -n services exec webshop -- curl -sS -m 5 http://pdf
curl: (7) Failed to connect to pdf:80 after 0 ms: Could not connect to server
```

## Accepted does not mean enforced

cluster, Debian 13, K3s:

```text
level=warning msg="Skipping network policy controller start, ipset unavailable: ipset utility not found"
```

cluster, Debian 13, K3s:

```console
# journalctl -u k3s | grep -i ipset
# ipset --version
```

## Who is calling?

Kubernetes, Istio: [`mesh.yaml`](kubernetes/mesh.yaml)

## What may a pod do?

cluster, Debian 13, K3s: [`too-much.yaml`](cluster/too-much.yaml)

cluster, Debian 13, K3s:

```console
# kubectl label namespace services pod-security.kubernetes.io/enforce=restricted
# kubectl -n services apply -f too-much.yaml
Error from server (Forbidden): ... violates PodSecurity "restricted:latest": ...
```

cluster, Debian 13, K3s: [`pdf-strict.yaml`](cluster/pdf-strict.yaml)

## Who may operate the cluster?

cluster, Debian 13, K3s:

```console
# kubectl -n services create serviceaccount jonas
# kubectl -n services create role reader --verb=get,list --resource=pods,pods/log
# kubectl -n services create rolebinding jonas-reads --role=reader --serviceaccount=services:jonas
```

cluster, Debian 13, K3s:

```console
# kubectl -n services auth can-i list pods --as=system:serviceaccount:services:jonas
yes
# kubectl -n services auth can-i get secrets --as=system:serviceaccount:services:jonas
no
# kubectl -n kube-system auth can-i get pods --as=system:serviceaccount:services:jonas
no
```

## Exercise: From the open to the closed cluster

cluster, Debian 13, K3s:

```console
# kubectl -n services delete pod pdf
# kubectl apply -f pdf-strict.yaml
```

cluster, Debian 13, K3s:

```console
# kubectl create clusterrolebinding convenient --clusterrole=cluster-admin \
    --serviceaccount=services:default
# kubectl delete clusterrolebinding convenient
```
