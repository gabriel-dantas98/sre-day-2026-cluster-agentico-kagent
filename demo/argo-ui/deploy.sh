#!/usr/bin/env bash
# Sobe o argo-ui (namespace demo-ui) e o Sensor vigia-ui. Idempotente.
set -euo pipefail
cd "$(dirname "$0")"
kubectl apply -f manifests.yaml
kubectl -n demo-ui create configmap argo-ui-code --from-file=app.mjs --from-file=index.html --dry-run=client -o yaml | kubectl apply -f -
kubectl -n demo-ui rollout restart deploy/argo-ui
kubectl -n demo-ui rollout status deploy/argo-ui --timeout=120s
echo "abra: kubectl -n demo-ui port-forward svc/argo-ui 8090:8080  ->  http://localhost:8090"
