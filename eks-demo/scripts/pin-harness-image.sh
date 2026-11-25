#!/usr/bin/env bash
# Copy the workload image (digest) from an already-installed Harness into
# demo/00-harness/kagent-harness.yaml. Does not talk to AWS APIs.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NS="${KAGENT_NAMESPACE:-kagent}"
SRC="${SRC_HARNESS:-}"
FILE="$ROOT/demo/00-harness/kagent-harness.yaml"

if [ -z "$SRC" ]; then
  SRC="$(kubectl get harness -n "$NS" -o jsonpath='{.items[0].metadata.name}' 2>/dev/null || true)"
fi
if [ -z "$SRC" ]; then
  echo "nenhum Harness em $NS. instale o kagent antes, ou passe SRC_HARNESS=..." >&2
  exit 1
fi
IMAGE="$(kubectl get harness "$SRC" -n "$NS" -o jsonpath='{.spec.workload.image}')"
if [ -z "$IMAGE" ] || [[ "$IMAGE" != *@sha256:* ]]; then
  echo "imagem inesperada em $SRC: ${IMAGE:-vazia}" >&2
  exit 1
fi
python3 - "$FILE" "$IMAGE" <<'PY'
import pathlib, sys, re
path, image = pathlib.Path(sys.argv[1]), sys.argv[2]
text = path.read_text()
new, n = re.subn(
    r"image:\s*ghcr.io/kagent-dev/kagent/golang-adk@sha256:[0-9a-f]+",
    f"image: {image}",
    text,
    count=1,
)
if n != 1:
    sys.exit(f"não achei o campo image para substituir em {path}")
path.write_text(new)
print(f"atualizado {path} -> {image}")
PY
