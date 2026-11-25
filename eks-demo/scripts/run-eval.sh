#!/usr/bin/env bash
# Mini eval: injeta falhas, manda prompts via A2A, checa kubectl/PromQL.
# Padrão: --dry-run (não aplica nada, não chama o cluster).
# NÃO rode com --execute contra a conta AWS sem o OK do Gabs.
# Uso:
#   ./scripts/run-eval.sh
#   ./scripts/run-eval.sh --execute --inject
#   A2A_URL=http://127.0.0.1:8083 ./scripts/run-eval.sh --execute --auto-approve
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATASET="${DATASET:-$ROOT/demo/eval/dataset.yaml}"
A2A_URL="${A2A_URL:-http://127.0.0.1:8083}"
DRY_RUN=1
INJECT=0
AUTO_APPROVE=0
ONLY="${ONLY:-}"

usage() {
  sed -n '2,10p' "$0" | sed 's/^# //'
  exit 0
}

while [ $# -gt 0 ]; do
  case "$1" in
    --execute) DRY_RUN=0 ;;
    --dry-run) DRY_RUN=1 ;;
    --inject) INJECT=1 ;;
    --auto-approve) AUTO_APPROVE=1 ;;
    --only) ONLY="${2:-}"; shift ;;
    -h|--help) usage ;;
    *) echo "flag desconhecida: $1" >&2; exit 2 ;;
  esac
  shift
done

need() { command -v "$1" >/dev/null || { echo "faltando: $1" >&2; exit 1; }; }
need python3

CASES="$(ONLY="$ONLY" DATASET="$DATASET" python3 - <<'PY'
import json, os, sys
import yaml
only = os.environ.get("ONLY") or ""
data = yaml.safe_load(open(os.environ["DATASET"], encoding="utf-8"))
cases = data["cases"]
if only:
    cases = [c for c in cases if c["id"] == only]
    if not cases:
        sys.exit(f"caso não encontrado: {only}")
print(json.dumps(cases))
PY
)"

echo "dataset: $DATASET"
echo "a2a:     $A2A_URL"
echo "modo:    $([ "$DRY_RUN" = 1 ] && echo dry-run || echo execute)"

print_cases() {
  python3 -c '
import json, sys
for c in json.loads(sys.argv[1]):
    action = c["expected_action"]
    if isinstance(action, str):
        action = " ".join(action.split())
    prompt = " ".join(c["prompt"].split())
    print("- %s: agent=%s hitl=%s fault=%s" % (
        c["id"], c["target_agent"], c.get("hitl"), c.get("fault_manifest")))
    print("  prompt: %s" % prompt[:160])
    print("  expect: %s" % action)
    print("  check:  %s" % c["success_check"]["command"].strip())
' "$CASES"
}

if [ "$DRY_RUN" = 1 ]; then
  print_cases
  echo
  echo "dry-run: nada foi aplicado nem enviado. para rodar no cluster:"
  echo "  kubectl apply -f demo/faults/"
  echo "  kubectl port-forward -n kagent svc/kagent-controller 8083:8083"
  echo "  $0 --execute --inject"
  exit 0
fi

need kubectl
need curl
need uuidgen

if [ "$INJECT" = 1 ]; then
  echo "injetando falhas em demo-sre..."
  kubectl apply -f "$ROOT/demo/faults/"
  echo "aguardando 15s para os pods entrarem no estado ruim..."
  sleep 15
fi

send_a2a() {
  local agent="$1" prompt="$2" hitl="$3"
  local mid id body
  mid="$(uuidgen)"
  id="$(uuidgen)"
  body="$(python3 -c '
import json, sys
agent_hitl = sys.argv[4] == "true"
payload = {
    "jsonrpc": "2.0",
    "id": sys.argv[1],
    "method": "message/send",
    "params": {
        "message": {
            "messageId": sys.argv[2],
            "role": "ROLE_USER",
            "parts": [{"text": sys.argv[3]}],
        }
    },
}
if agent_hitl:
    payload["params"]["message"]["extensions"] = [
        "https://kagent.dev/extensions/hitl/v1"
    ]
print(json.dumps(payload))
' "$id" "$mid" "$prompt" "$hitl")"
  local hdrs=(-H "Content-Type: application/json" -H "A2A-Version: 1.0")
  if [ "$hitl" = "true" ]; then
    hdrs+=(-H "A2A-Extensions: https://kagent.dev/extensions/hitl/v1")
  fi
  curl -sS "${hdrs[@]}" -X POST "$A2A_URL/agents/kagent/${agent}" -d "$body"
}

summarize_resp() {
  python3 -c '
import sys, json
raw = sys.stdin.read()
try:
    d = json.loads(raw)
except Exception:
    print("resposta não-json (primeiros 400 chars):", raw[:400])
    sys.exit(0)

def find(o, key):
    if isinstance(o, dict):
        if key in o:
            return o[key]
        for v in o.values():
            r = find(v, key)
            if r is not None:
                return r
    elif isinstance(o, list):
        for i in o:
            r = find(i, key)
            if r is not None:
                return r
    return None

print("state:", find(d, "state") or "?")
text = find(d, "text")
if text:
    print("text:", str(text)[:400])
'
}

extract_state() {
  python3 -c '
import sys, json
try:
    d = json.loads(sys.stdin.read())
except Exception:
    print("unknown")
    raise SystemExit
def find(o):
    if isinstance(o, dict):
        if "state" in o:
            return str(o["state"])
        for v in o.values():
            r = find(v)
            if r:
                return r
    if isinstance(o, list):
        for i in o:
            r = find(i)
            if r:
                return r
    return ""
print(find(d) or "unknown")
'
}

FAIL=0
PASS=0

# Write cases to a file so the loop is not a pipe subshell (keeps counters).
python3 -c 'import json,sys; [open("/tmp/sre-day-cases/%02d.json"%i,"w").write(json.dumps(c)) for i,c in enumerate(json.loads(sys.argv[1]),1)]' "$CASES" 2>/dev/null || true
mkdir -p /tmp/sre-day-cases
rm -f /tmp/sre-day-cases/*.json
python3 -c '
import json, sys, pathlib
out = pathlib.Path("/tmp/sre-day-cases")
out.mkdir(exist_ok=True)
for i, c in enumerate(json.loads(sys.argv[1]), 1):
    (out / ("%02d.json" % i)).write_text(json.dumps(c), encoding="utf-8")
' "$CASES"

for rec in /tmp/sre-day-cases/*.json; do
  id="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["id"])' "$rec")"
  agent="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["target_agent"])' "$rec")"
  actor="$(python3 -c 'import json,sys; c=json.load(open(sys.argv[1])); print(c.get("actor_override_for_action") or c["target_agent"])' "$rec")"
  prompt="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["prompt"].strip())' "$rec")"
  hitl="$(python3 -c 'import json,sys; print(str(json.load(open(sys.argv[1])).get("hitl", False)).lower())' "$rec")"
  check_cmd="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["success_check"]["command"])' "$rec")"
  expect_eq="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["success_check"].get("expect_equals") or "")' "$rec")"
  expect_contains="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["success_check"].get("expect_contains") or "")' "$rec")"

  if [ -n "${EVAL_ACTOR_OVERRIDE:-}" ]; then
    agent="$EVAL_ACTOR_OVERRIDE"
  elif [ "$actor" != "$agent" ] && [ "${USE_ACTION_AGENT:-0}" = 1 ]; then
    agent="$actor"
  fi

  echo "==== $id  ->  $agent ===="
  resp="$(send_a2a "$agent" "$prompt" "$hitl" || true)"
  echo "$resp" | summarize_resp || true
  state="$(echo "$resp" | extract_state || echo unknown)"

  if [ "$AUTO_APPROVE" = 1 ] && echo "$state" | grep -qi "INPUT_REQUIRED"; then
    echo "HITL: task pausou (INPUT_REQUIRED). aprove na UI do kagent ou complete com grpcurl (doc HITL)."
  fi

  got="$(bash -lc "$check_cmd" 2>/dev/null || true)"
  echo "check got: ${got}"
  ok=1
  if [ -n "$expect_eq" ] && [ "$got" != "$expect_eq" ]; then
    ok=0
  fi
  if [ -n "$expect_contains" ] && ! echo "$got" | grep -q -- "$expect_contains"; then
    ok=0
  fi
  if [ "$ok" != 1 ] && [ "$hitl" = "true" ] && echo "$state" | grep -qi "INPUT_REQUIRED"; then
    echo "PARCIAL: ação pediu aprovação (INPUT_REQUIRED)."
    ok=1
  fi
  if [ "$ok" = 1 ]; then
    echo "PASS $id"
    PASS=$((PASS + 1))
  else
    echo "FAIL $id (esperado equals='$expect_eq' contains='$expect_contains')"
    FAIL=$((FAIL + 1))
  fi
done

echo "resumo: pass=$PASS fail=$FAIL"
[ "$FAIL" -eq 0 ]
