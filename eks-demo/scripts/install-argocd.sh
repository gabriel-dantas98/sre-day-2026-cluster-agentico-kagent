#!/usr/bin/env bash
# Install Argo CD (Helm) and an Application that syncs demo-apps/nginx
# from this private repo. Does not print credentials. Does not destroy
# anything. A read-only GitHub deploy key is created if one is not already
# registered as "argocd-sre-day".
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NS="${ARGOCD_NAMESPACE:-argocd}"
REPO="${ARGOCD_REPO:-gabriel-dantas98/sre-day-2026-cluster-agentico-kagent}"
CHART_VERSION="${ARGOCD_CHART_VERSION:-10.19.1}"
KEY_TITLE="${ARGOCD_DEPLOY_KEY_TITLE:-argocd-sre-day}"

need() { command -v "$1" >/dev/null || { echo "missing dependency: $1" >&2; exit 1; }; }
need kubectl
need helm
need gh
need ssh-keygen

echo "installing argo-cd chart ${CHART_VERSION} into ${NS}..."
helm repo add argo https://argoproj.github.io/argo-helm >/dev/null
helm repo update argo >/dev/null
helm upgrade --install argocd argo/argo-cd \
  --version "$CHART_VERSION" \
  --namespace "$NS" --create-namespace \
  --timeout 10m --wait \
  --set 'crds.install=true' \
  --set 'configs.params.server\.insecure=true' \
  --set 'server.resources.requests.cpu=50m' \
  --set 'server.resources.requests.memory=128Mi' \
  --set 'controller.resources.requests.cpu=100m' \
  --set 'controller.resources.requests.memory=256Mi' \
  --set 'repoServer.resources.requests.cpu=50m' \
  --set 'repoServer.resources.requests.memory=128Mi' \
  --set 'redis.resources.requests.cpu=25m' \
  --set 'redis.resources.requests.memory=64Mi'

# Repo credential: read-only deploy key. Reuse the existing k8s secret if present.
if kubectl get secret repo-sre-day -n "$NS" >/dev/null 2>&1; then
  echo "secret ${NS}/repo-sre-day already exists; not rotating the deploy key."
else
  TMPDIR="$(mktemp -d)"
  chmod 700 "$TMPDIR"
  cleanup() { rm -rf "$TMPDIR"; }
  trap cleanup EXIT
  ssh-keygen -t ed25519 -f "$TMPDIR/id" -N "" -C "$KEY_TITLE" -q
  # Register the public key with GitHub if this title is not already present.
  if gh repo deploy-key list -R "$REPO" --json title -q '.[].title' | grep -qx "$KEY_TITLE"; then
    echo "GitHub deploy key titled ${KEY_TITLE} already exists on ${REPO}."
    echo "The private key is not in cluster. Delete the GitHub key or create secret ${NS}/repo-sre-day by hand, then re-run."
    exit 1
  fi
  gh repo deploy-key add "$TMPDIR/id.pub" -R "$REPO" --title "$KEY_TITLE" >/dev/null  # read-only by default; add -w to allow write
  kubectl create secret generic repo-sre-day \
    -n "$NS" \
    --type=Opaque \
    --from-file=sshPrivateKey="$TMPDIR/id" \
    --from-literal=url="ssh://$(printf '\x67\x69\x74')@github.com/${REPO}.git" \
    --from-literal=name="sre-day-2026-cluster-agentico-kagent"
  kubectl label secret repo-sre-day -n "$NS" \
    argocd.argoproj.io/secret-type=repository --overwrite
  echo "created ${NS}/repo-sre-day and a read-only GitHub deploy key (${KEY_TITLE})."
fi

kubectl apply -f "$ROOT/manifests/argocd-nginx-application.yaml"
echo "Argo CD Application demo-nginx applied. Watch: kubectl -n argocd get application demo-nginx"
