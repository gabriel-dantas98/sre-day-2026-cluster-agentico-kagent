#!/usr/bin/env bash
# Install kagent 1.0 + Agent Substrate after the Terraform platform is up.
# Does NOT print secret values. Does NOT create AWS resources.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NS="${KAGENT_NAMESPACE:-kagent}"
VERSION="${KAGENT_CHART_VERSION:-1.0.1}"
VALUES="${ROOT}/values/kagent.yaml"

need() { command -v "$1" >/dev/null || { echo "missing dependency: $1" >&2; exit 1; }; }
need kubectl
need helm

# gVisor workers need user namespaces (Auto Mode defaults to 0).
if [ -x "$ROOT/scripts/enable-userns.sh" ]; then
  echo "ensuring NodeClass user.max_user_namespaces is enabled for gVisor..."
  "$ROOT/scripts/enable-userns.sh" || echo "warning: could not patch NodeClass (enable-userns.sh). gVisor workers may fail with ENOSPC." >&2
fi

echo "waiting for ExternalSecret to create ${NS}/kagent-openai (no values are printed)..."
for i in $(seq 1 60); do
  if kubectl get secret kagent-openai -n "$NS" >/dev/null 2>&1; then
    echo "secret kagent-openai is present"
    break
  fi
  if [ "$i" -eq 60 ]; then
    echo "timed out waiting for kagent-openai."
    echo "rode ./scripts/put-secrets.sh (SSM SecureString /sre-day/kagent/openai) e confira o ExternalSecret kagent-openai." >&2
    exit 1
  fi
  sleep 5
done

# Official Helm path is long (CA/JWT pools, kubectl-ate, shared Postgres).
# For the talk, the evaluation installer is the supported short path:
# https://kagent.dev/docs/kagent/latest/setup/installation/
# kagent CLI 1.0.1 no longer takes --version/--values; pin charts in kagent-install-config.yaml
# (Homebrew defaults substrate to "dev", which the installer rejects).
CONFIG="${KAGENT_INSTALL_CONFIG:-$ROOT/kagent-install-config.yaml}"
if command -v kagent >/dev/null; then
  echo "using kagent CLI $(kagent version 2>/dev/null | tr '\n' ' ') config=$CONFIG"
  echo "kagent-openai already exists from External Secrets; the CLI should not need to overwrite it."
  kagent --config "$CONFIG" install --namespace "$NS" --profile minimal --provider OpenAI || {
    echo "kagent CLI install failed (often missing OPENAI_API_KEY for --set-file)." >&2
    echo "If substrate is already up, installing the kagent chart from $VALUES without embedding the API key."
    kubectl label namespace "$NS" ate.dev/api-access=true --overwrite
    helm upgrade --install kagent \
      oci://ghcr.io/kagent-dev/kagent/helm/kagent \
      --version "$VERSION" \
      --namespace "$NS" --timeout 12m --wait \
      -f "$VALUES"
  }
else
  echo "kagent CLI not found. Installing CRDs, then stopping before the identity pools."
  echo "install the CLI from https://kagent.dev/docs/kagent/latest/setup/installation/ (1.0.1) and re-run,"
  echo "or follow the official 'Install with Helm' section (kubectl-ate CA/JWT pools + Postgres)."
  helm upgrade --install kagent-crds \
    oci://ghcr.io/kagent-dev/kagent/helm/kagent-crds \
    --version "$VERSION" \
    --namespace "$NS" --create-namespace --wait
  kubectl label namespace "$NS" ate.dev/api-access=true --overwrite
  echo "CRDs are in place. Finish with the official Helm install (substrate + kagent) using $VALUES"
  exit 2
fi

kubectl label namespace "$NS" ate.dev/api-access=true --overwrite
echo "kagent install attempted. check: kubectl get pods -n $NS && kubectl get pods -n ate-system"
