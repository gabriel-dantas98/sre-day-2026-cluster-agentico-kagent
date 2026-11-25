#!/usr/bin/env bash
# — gd · runbook: sobe o notebook de shell em http://127.0.0.1:4747 (só loopback).
#   ./start.sh          modo live (roda de verdade; precisa de AWS creds, kubectl, terraform)
#   ./start.sh --dry    modo simulado: nada é executado, o chat usa um mock
# Variáveis: PORT (4747), REPO_DIR (pai desta pasta), EKS_DIR (REPO_DIR/eks-demo), A2A_URL (pula o port-forward),
#            RUNBOOK_FILE, RUNS_DIR. Chaves de modelo (OPENAI_API_KEY, ANTHROPIC_API_KEY) só vão para o put-secrets.
set -euo pipefail
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
command -v node >/dev/null || { echo "faltando: node (brew install node)" >&2; exit 1; }
[ "${1:-}" = "--dry" ] && export RUNBOOK_MODE=dry
[ -d node_modules/yaml ] || npm install --omit=dev --no-audit --no-fund
exec node server.mjs
