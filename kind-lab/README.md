# kind lab (kagent-demo)

Single-node kind cluster used as a local scratch pad for kagent (Kubernetes 1.37). kagent is not installed by default.

This box has no systemd (PID 1 is tini). Docker Engine is installed, but `systemctl` cannot start it. After a restart, start `dockerd` by hand.

Config: `kind-lab/cluster.yaml` (one control-plane node). Context after create: `kind-kagent-demo`.

`dockerd.log` is gitignored on purpose.

## After a box restart: start dockerd

```bash
mkdir -p /workspace/sre-day-2026/kind-lab
# if dockerd is not already running:
pgrep dockerd >/dev/null || sudo nohup dockerd > /workspace/sre-day-2026/kind-lab/dockerd.log 2>&1 &
# wait until the socket is up
for i in $(seq 1 30); do
  sg docker -c 'docker info' >/dev/null 2>&1 && break
  sleep 1
done
sg docker -c 'docker info' >/dev/null

# kind containers do not survive a dockerd restart. Recreate the cluster (see below).
```

`box` is in the `docker` group. In an existing shell, use `sg docker -c '...'` (or start a new login) so the group applies.

## Recreate the cluster

```bash
# PATH already includes ~/.local/bin (kind, kubectl)
sg docker -c 'kind delete cluster --name kagent-demo' || true
sg docker -c "kind create cluster --name kagent-demo --config /workspace/sre-day-2026/kind-lab/cluster.yaml --wait 5m"
kubectl get nodes
# expect: kagent-demo-control-plane  Ready
```

## Versions (installed 2026-11-24)

- Docker Engine 29.10.1 (containerd 2.4.2), overlayfs, cgroup v2
- kind v0.33.0
- kubectl client v1.37.1
- cluster: Kubernetes v1.37.0 (`kindest/node:v1.37.0`)
