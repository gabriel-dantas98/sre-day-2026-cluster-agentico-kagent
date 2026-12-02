#!/usr/bin/env bash
# Cria (idempotente) o dashboard "Custos por agente e sessão" no Langfuse
# via API instável /api/public/unstable. As chaves saem do Secret langfuse-init
# e nunca são impressas.
set -euo pipefail
NS="${LANGFUSE_NS:-langfuse}"
SECRET="${LANGFUSE_INIT_SECRET:-langfuse-init}"
BASE="${LANGFUSE_URL:-http://langfuse-web.${NS}.svc.cluster.local:3000}"
NAME="${DASHBOARD_NAME:-Custos por agente e sessão}"

need() { command -v "$1" >/dev/null || { echo "faltando: $1" >&2; exit 1; }; }
need kubectl; need python3; need curl

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
kubectl -n "$NS" get secret "$SECRET" -o json > "$tmp/secret.json"
python3 - "$tmp" <<'PY'
import json, os, sys, base64
d = json.load(open(sys.argv[1]+"/secret.json"))["data"]
def g(k):
    return base64.b64decode(d[k]).decode()
open(sys.argv[1]+"/auth","w").write(g("LANGFUSE_INIT_PROJECT_PUBLIC_KEY")+":"+g("LANGFUSE_INIT_PROJECT_SECRET_KEY"))
PY

# Se o script roda no laptop, o service DNS do cluster não resolve: use port-forward.
if [[ "$BASE" == *".svc.cluster.local"* ]]; then
  if ! curl -sf -o /dev/null --max-time 2 "$BASE/api/public/health" 2>/dev/null && ! curl -sf -o /dev/null --max-time 2 "http://127.0.0.1:13000/api/public/health" 2>/dev/null; then
    kubectl -n "$NS" port-forward svc/langfuse-web 13000:3000 >/dev/null 2>&1 &
    pf=$!; trap 'kill $pf 2>/dev/null || true; rm -rf "$tmp"' EXIT
    for i in $(seq 1 40); do curl -sf -o /dev/null --max-time 1 http://127.0.0.1:13000/api/public/health && break; sleep 0.25; done
  fi
  BASE="http://127.0.0.1:13000"
fi

api() { # method path [json-file]
  local method="$1" path="$2" data="${3:-}"
  local args=(-sS -u "$(cat "$tmp/auth")" -H 'Content-Type: application/json' -X "$method" "$BASE$path")
  [[ -n "$data" ]] && args+=(--data-binary @"$data")
  curl "${args[@]}"
}

# já existe?
api GET "/api/public/unstable/dashboards?limit=50" > "$tmp/list.json"
existing="$(python3 -c 'import json,os,sys; ds=json.load(open(sys.argv[1])); name=sys.argv[2]
print(next((d["id"] for d in ds.get("data") or [] if d.get("name")==name),"") )' "$tmp/list.json" "$NAME")"
if [[ -n "$existing" ]]; then
  echo "dashboard já existe: $NAME"
  exit 0
fi

widget() {
  local file="$1"
  api POST /api/public/unstable/dashboard-widgets "$file" > "$tmp/w.out"
  python3 -c 'import json,sys; j=json.load(open(sys.argv[1]));
print(j.get("id") or "")
sys.exit(0 if j.get("id") else 1)' "$tmp/w.out" || { echo "falha ao criar widget:" >&2; python3 -c 'import json,sys; j=json.load(open(sys.argv[1])); print({k:j[k] for k in j if k!="message" or True})' "$tmp/w.out" | head -c 400 >&2; exit 1; }
}

# widgets (view observations; agrupamento por traceName = agente após o processor transform/langfuse)
python3 - "$tmp" <<'PY'
import json, os, sys
d = sys.argv[1]
def w(name, fname, dims, measure, agg, chart, desc=""):
    open(f"{d}/{fname}.json","w").write(json.dumps({
        "name": name, "description": desc, "view": "observations",
        "dimensions": [{"field": x} for x in dims],
        "metrics": [{"measure": measure, "agg": agg}],
        "filters": [], "chartType": chart,
    }))
w("Custo total", "w1", [], "totalCost", "sum", "NUMBER", "Custo LLM no período")
w("Custo por agente", "w2", ["traceName"], "totalCost", "sum", "HORIZONTAL_BAR", "traceName = nome do agente (langfuse.trace.name)")
w("Tokens por agente", "w3", ["traceName"], "totalTokens", "sum", "HORIZONTAL_BAR", "")
w("Custo por sessão", "w4", ["sessionId"], "totalCost", "sum", "HORIZONTAL_BAR", "sessionId = gen_ai.conversation.id / sessão kagent")
w("Custo no tempo por agente", "w5", ["traceName"], "totalCost", "sum", "LINE_TIME_SERIES", "")
w("Latência p95 por agente", "w6", ["traceName"], "latency", "p95", "HORIZONTAL_BAR", "")
PY

ids=()
for i in 1 2 3 4 5 6; do
  ids+=("$(widget "$tmp/w$i.json")")
done

# layout 12 colunas: 2x NUMBER+bars na primeira fileira, etc.
python3 - "$tmp" "${ids[@]}" <<'PY'
import json,sys
ids=sys.argv[2:]
# 12-col grid, tiles 6x5 (half width)
pos=[(0,0,6,5),(6,0,6,5),(0,5,6,5),(6,5,6,5),(0,10,6,5),(6,10,6,5)]
widgets=[]
for i,wid in enumerate(ids):
    x,y,w,h=pos[i]
    widgets.append({"type":"widget","id":f"p{i+1}","widgetId":wid,"x":x,"y":y,"width":w,"height":h})
open(sys.argv[1]+"/dash.json","w").write(json.dumps({
    "name": "Custos por agente e sessão",
    "description": "Custo, tokens e latência agrupados pelo agente (traceName) e pela sessão kagent. Gerado por eks-demo/scripts/langfuse-dashboards.sh.",
    "definition": {"widgets": widgets},
    "filters": [],
}))
PY
api POST /api/public/unstable/dashboards "$tmp/dash.json" > "$tmp/d.out"
python3 -c 'import json,sys; j=json.load(open(sys.argv[1]));
assert j.get("id"), j; print("dashboard criado:", j["name"])' "$tmp/d.out"
# limpa o arquivo de auth no trap
rm -f "$tmp/auth"
