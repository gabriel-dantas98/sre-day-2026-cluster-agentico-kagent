#!/usr/bin/env bash
# Enable Linux user namespaces for kagent gVisor workers on EKS Auto Mode.
#
# Bottlerocket Auto Mode defaults user.max_user_namespaces=0. runsc then
# fails golden builds with:
#   fork/exec .../gvisor-sentry-prewarmer: no space left on device
# That ENOSPC is namespace exhaustion, not a full disk.
#
# Official setting: NodeClass advancedCompute.kernel.sysctl
# https://docs.aws.amazon.com/eks/latest/userguide/create-node-class.html
# Do not patch the EKS-managed NodeClass `default` — the controller reverts
# it. This script applies a user-owned NodeClass/NodePool (`sre-day`) and
# the kagent worker should nodeSelect sre-day.3dantas.dev/userns=true.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MANIFEST="${ROOT}/manifests/nodeclass-userns.yaml"

kubectl apply -f "$MANIFEST"

echo "applied NodeClass/NodePool sre-day (user.max_user_namespaces=65536)."
echo "kagent workers should use nodeSelector sre-day.3dantas.dev/userns=true."
kubectl get nodeclass sre-day -o jsonpath='{.spec.advancedCompute.kernel.sysctl}{"\n"}' || true
kubectl get nodepool sre-day -o wide 2>/dev/null || true
