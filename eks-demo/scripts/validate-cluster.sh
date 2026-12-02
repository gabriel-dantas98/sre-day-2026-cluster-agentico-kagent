#!/usr/bin/env bash
# Read-only checks against the SRE Day demo cluster.
# Uses a fixed kube context alias (sre-day). Does not apply, create, or
# delete AWS/Kubernetes resources. Port-forwards are ephemeral.
#
#   aws eks update-kubeconfig --region us-east-1 --name sre-day-kagent --alias sre-day
#   ./scripts/validate-cluster.sh
set -euo pipefail

CONTEXT="${KUBE_CONTEXT:-sre-day}"
REGION="${AWS_REGION:-${AWS_DEFAULT_REGION:-us-east-1}}"
CLUSTER="${CLUSTER_NAME:-sre-day-kagent}"
KUBECTL=(kubectl --context "$CONTEXT")

need() { command -v "$1" >/dev/null || { echo "faltando: $1" >&2; exit 1; }; }
need kubectl
need python3
need curl

RESULTS=() # "name|STATUS|detail"
add() { RESULTS+=("$1|$2|$3"); printf '%-6s %s — %s\n' "$2" "$1" "$3"; }

if ! "${KUBECTL[@]}" get ns >/dev/null 2>&1; then
  echo "não foi possível falar com o cluster no contexto '$CONTEXT'." >&2
  echo "rode: aws eks update-kubeconfig --region $REGION --name $CLUSTER --alias sre-day" >&2
  exit 1
fi

# --- nodes Ready ---
node_out="$(
  "${KUBECTL[@]}" get nodes -o json | python3 -c '
import json,sys
d=json.load(sys.stdin)
items=d.get("items") or []
if not items:
    print("FAIL|0 nodes")
    sys.exit(0)
bad=[]
for n in items:
    name=n["metadata"]["name"]
    conds=n.get("status",{}).get("conditions") or []
    ready=next((c["status"] for c in conds if c.get("type")=="Ready"), "Unknown")
    if ready!="True":
        bad.append(f"{name} Ready={ready}")
print(("OK|%d Ready" % len(items)) if not bad else ("FAIL|" + "; ".join(bad)))
'
)"
add "nodes Ready" "${node_out%%|*}" "${node_out#*|}"

# --- pods Running/Succeeded per namespace ---
pod_out="$(
  "${KUBECTL[@]}" get pods -A -o json | python3 -c '
import json,sys
d=json.load(sys.stdin)
items=d.get("items") or []
bad=[]
by_ns={}
for p in items:
    ns=p["metadata"]["namespace"]
    name=p["metadata"]["name"]
    phase=p.get("status",{}).get("phase","")
    by_ns[ns]=by_ns.get(ns,0)+1
    # Succeeded (Jobs) and Running+Ready are ok. Pending/Failed/Unknown are not.
    if phase=="Succeeded":
        continue
    if phase=="Running":
        cs=p.get("status",{}).get("containerStatuses") or []
        if cs and all(c.get("ready") for c in cs):
            continue
        bad.append(f"{ns}/{name} phase={phase} not all containers ready")
        continue
    bad.append(f"{ns}/{name} phase={phase}")
detail=("all %d pods Running/Succeeded across %d ns" % (len(items), len(by_ns))) if not bad else ("; ".join(bad[:20]) + (" ..." if len(bad)>20 else ""))
print(("OK|" if not bad else "FAIL|") + (detail if items else "no pods found"))
'
)"
add "pods Running/Completed" "${pod_out%%|*}" "${pod_out#*|}"

# --- PVCs Bound ---
pvc_out="$(
  "${KUBECTL[@]}" get pvc -A -o json | python3 -c '
import json,sys
d=json.load(sys.stdin)
items=d.get("items") or []
if not items:
    print("FAIL|no PVCs (StorageClass / charts may have failed)")
    sys.exit(0)
bad=[f"{p['"'"'metadata'"'"']['"'"'namespace'"'"']}/{p['"'"'metadata'"'"']['"'"'name'"'"']} {p.get('"'"'status'"'"',{}).get('"'"'phase'"'"','')}" for p in items if p.get("status",{}).get("phase")!="Bound"]
print(("OK|%d Bound" % len(items)) if not bad else ("FAIL|" + "; ".join(bad)))
'
)"
add "PVCs Bound" "${pvc_out%%|*}" "${pvc_out#*|}"

# --- default StorageClass ---
sc_out="$(
  "${KUBECTL[@]}" get storageclass -o json | python3 -c '
import json,sys
d=json.load(sys.stdin)
defaults=[]
for sc in d.get("items") or []:
    ann=(sc.get("metadata") or {}).get("annotations") or {}
    if ann.get("storageclass.kubernetes.io/is-default-class","").lower()=="true":
        defaults.append((sc["metadata"]["name"], sc.get("provisioner","")))
if not defaults:
    print("FAIL|no default StorageClass")
elif any(p=="ebs.csi.eks.amazonaws.com" for _,p in defaults):
    names=", ".join(f"{n} ({p})" for n,p in defaults)
    print("OK|"+names)
else:
    print("FAIL|default is not ebs.csi.eks.amazonaws.com: " + ", ".join(f"{n} ({p})" for n,p in defaults))
'
)"
add "StorageClass default" "${sc_out%%|*}" "${sc_out#*|}"

# --- ingresses have an ALB address ---
ing_json="$("${KUBECTL[@]}" get ingress -A -o json)"
ing_out="$(
  python3 -c '
import json,sys
d=json.load(sys.stdin)
items=d.get("items") or []
if not items:
    print("SKIP|no Ingress (expected if domain_name is empty)")
    sys.exit(0)
bad=[]
ok=[]
for i in items:
    ns=i["metadata"]["namespace"]; name=i["metadata"]["name"]
    lbs=(i.get("status") or {}).get("loadBalancer",{}).get("ingress") or []
    addrs=[x.get("hostname") or x.get("ip") or "" for x in lbs]
    addrs=[a for a in addrs if a]
    if addrs:
        ok.append(f"{ns}/{name}={addrs[0]}")
    else:
        bad.append(f"{ns}/{name}")
print(("FAIL|no address: " + ", ".join(bad)) if bad else ("OK|" + "; ".join(ok)))
' <<<"$ing_json"
)"
add "ingress ALB address" "${ing_out%%|*}" "${ing_out#*|}"

# --- ExternalDNS hosts resolve ---
if ! command -v dig >/dev/null; then
  add "ExternalDNS dig" "SKIP" "dig not installed"
else
  dns_out="$(
    python3 -c '
import json,sys
d=json.load(sys.stdin)
hosts=[]
for i in d.get("items") or []:
    for r in (i.get("spec") or {}).get("rules") or []:
        h=r.get("host")
        if h and h not in hosts:
            hosts.append(h)
print("\n".join(hosts))
' <<<"$ing_json"
  )"
  if [ -z "$dns_out" ]; then
    add "ExternalDNS dig" "SKIP" "no Ingress hosts"
  else
    dns_bad=()
    dns_ok=()
    while IFS= read -r host; do
      [ -z "$host" ] && continue
      ans="$(dig +short +time=3 +tries=2 "$host" A 2>/dev/null || true)"
      ans="$(printf '%s\n' "$ans" | tr '\n' ' ' | sed 's/[[:space:]]*$//')"
      if [ -z "$ans" ]; then
        dns_bad+=("$host")
      else
        dns_ok+=("$host -> $ans")
      fi
    done <<<"$dns_out"
    if [ "${#dns_bad[@]}" -gt 0 ]; then
      add "ExternalDNS dig" "FAIL" "no A record: ${dns_bad[*]}"
    else
      add "ExternalDNS dig" "OK" "$(IFS='; '; echo "${dns_ok[*]}")"
    fi
  fi
fi

# --- ESO ClusterSecretStore Ready + ExternalSecrets synced ---
eso_store_out="$(
  "${KUBECTL[@]}" get clustersecretstore aws-parameter-store -o json 2>/dev/null | python3 -c '
import json,sys
try:
    d=json.load(sys.stdin)
except Exception:
    print("FAIL|ClusterSecretStore aws-parameter-store not found")
    sys.exit(0)
conds=(d.get("status") or {}).get("conditions") or []
ready=next((c for c in conds if c.get("type") in ("Ready","Valid")), None)
if ready and str(ready.get("status"))=="True":
    print("OK|Ready")
else:
    print("FAIL|" + (ready.get("message") if ready else "no Ready/Valid condition"))
' || echo "FAIL|ClusterSecretStore aws-parameter-store not found"
)"
# the || echo may not run if python exits 0; the python already handles missing via kubectl fail
if [ -z "$eso_store_out" ]; then
  eso_store_out="FAIL|ClusterSecretStore aws-parameter-store not found"
fi
add "ESO ClusterSecretStore" "${eso_store_out%%|*}" "${eso_store_out#*|}"

eso_es_out="$(
  "${KUBECTL[@]}" get externalsecret -A -o json 2>/dev/null | python3 -c '
import json,sys
try:
    d=json.load(sys.stdin)
except Exception:
    print("FAIL|ExternalSecret CRD/list failed")
    sys.exit(0)
items=d.get("items") or []
if not items:
    print("FAIL|no ExternalSecrets")
    sys.exit(0)
bad=[]
for e in items:
    ns=e["metadata"]["namespace"]; name=e["metadata"]["name"]
    conds=(e.get("status") or {}).get("conditions") or []
    ready=next((c for c in conds if c.get("type") in ("Ready","Synced","SecretSynced")), None)
    ok=ready and str(ready.get("status"))=="True"
    # also accept status.synced=true used by some versions
    if not ok:
        synced=(e.get("status") or {}).get("synced")
        ok = str(synced).lower()=="true"
    if not ok:
        msg=ready.get("message") if ready else "not synced"
        bad.append(f"{ns}/{name}: {msg}")
print(("OK|%d synced" % len(items)) if not bad else ("FAIL|" + "; ".join(bad)))
' || echo "FAIL|ExternalSecret list failed"
)"
add "ESO ExternalSecrets" "${eso_es_out%%|*}" "${eso_es_out#*|}"

# --- ephemeral port-forward + curl ---
PF_PIDS=()
cleanup_pf() {
  local pid
  for pid in "${PF_PIDS[@]+"${PF_PIDS[@]}"}"; do
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
  done
  PF_PIDS=()
}
trap cleanup_pf EXIT

free_port() {
  python3 -c 'import socket; s=socket.socket(); s.bind(("",0)); print(s.getsockname()[1]); s.close()'
}

wait_http() {
  local url="$1" tries="${2:-15}"
  local i
  for i in $(seq 1 "$tries"); do
    if curl -fsS -m 3 -o /tmp/sre-day-validate-body "$url"; then
      return 0
    fi
    sleep 1
  done
  return 1
}

pf_svc() {
  local ns="$1" svc="$2" rport="$3"
  local lport pid
  lport="$(free_port)"
  "${KUBECTL[@]}" -n "$ns" port-forward "svc/${svc}" "${lport}:${rport}" >/tmp/sre-day-pf-${svc}.log 2>&1 &
  pid=$!
  PF_PIDS+=("$pid")
  echo "$lport"
}

# Prometheus targets
if "${KUBECTL[@]}" -n observability get svc kube-prometheus-stack-prometheus >/dev/null 2>&1; then
  cleanup_pf
  pport="$(pf_svc observability kube-prometheus-stack-prometheus 9090)"
  if wait_http "http://127.0.0.1:${pport}/-/ready"; then
    if curl -fsS -m 5 "http://127.0.0.1:${pport}/api/v1/targets?state=active" -o /tmp/sre-day-prom-targets.json; then
      prom_out="$(python3 -c '
import json
d=json.load(open("/tmp/sre-day-prom-targets.json"))
actives=(d.get("data") or {}).get("activeTargets") or []
up=[t for t in actives if t.get("health")=="up"]
down=[t for t in actives if t.get("health")!="up"]
def label(t):
    l=t.get("labels") or {}
    return l.get("job","?") + " " + (t.get("scrapeUrl") or l.get("instance",""))
if not actives:
    print("FAIL|no active targets")
elif down:
    print("FAIL|%d up, %d down: %s" % (len(up), len(down), "; ".join(label(t) for t in down[:8])))
else:
    print("OK|%d up" % len(up))
')"
      add "Prometheus targets" "${prom_out%%|*}" "${prom_out#*|}"
    else
      add "Prometheus targets" "FAIL" "could not GET /api/v1/targets"
    fi
  else
    add "Prometheus targets" "FAIL" "prometheus /-/ready did not respond"
  fi
  cleanup_pf
else
  add "Prometheus targets" "FAIL" "service kube-prometheus-stack-prometheus not found"
fi

# Grafana /api/health
if "${KUBECTL[@]}" -n observability get svc kube-prometheus-stack-grafana >/dev/null 2>&1; then
  cleanup_pf
  gport="$(pf_svc observability kube-prometheus-stack-grafana 80)"
  if wait_http "http://127.0.0.1:${gport}/api/health"; then
    add "Grafana /api/health" "OK" "$(python3 -c 'import json; d=json.load(open("/tmp/sre-day-validate-body")); print("database="+str(d.get("database",d)))' 2>/dev/null || echo ok)"
  else
    add "Grafana /api/health" "FAIL" "no healthy response"
  fi
  cleanup_pf
else
  add "Grafana /api/health" "FAIL" "service kube-prometheus-stack-grafana not found"
fi

# Langfuse health
if "${KUBECTL[@]}" -n langfuse get svc langfuse-web >/dev/null 2>&1; then
  cleanup_pf
  lport="$(pf_svc langfuse langfuse-web 3000)"
  if wait_http "http://127.0.0.1:${lport}/api/public/health" || wait_http "http://127.0.0.1:${lport}/api/health"; then
    add "Langfuse health" "OK" "health endpoint returned 200"
  else
    add "Langfuse health" "FAIL" "/api/public/health and /api/health did not respond"
  fi
  cleanup_pf
else
  add "Langfuse health" "FAIL" "service langfuse-web not found"
fi

# OTel collector up (pods Ready; no health_check extension in values)
otel_out="$(
  "${KUBECTL[@]}" -n observability get pods -l app.kubernetes.io/instance=otel-collector -o json 2>/dev/null | python3 -c '
import json,sys
try:
    d=json.load(sys.stdin)
except Exception:
    print("FAIL|could not list otel-collector pods")
    sys.exit(0)
items=d.get("items") or []
if not items:
    print("FAIL|no otel-collector pods")
    sys.exit(0)
bad=[]
for p in items:
    name=p["metadata"]["name"]
    phase=p.get("status",{}).get("phase","")
    cs=p.get("status",{}).get("containerStatuses") or []
    if phase!="Running" or not cs or not all(c.get("ready") for c in cs):
        bad.append(f"{name} phase={phase}")
print(("OK|%d Running" % len(items)) if not bad else ("FAIL|" + "; ".join(bad)))
'
)"
add "OTel collector" "${otel_out%%|*}" "${otel_out#*|}"

# kagent agents Ready
agent_out="$(
  "${KUBECTL[@]}" get agents.api.kagent.dev -A -o json 2>/dev/null | python3 -c '
import json,sys
try:
    d=json.load(sys.stdin)
except Exception:
    print("FAIL|Agent CRD not available (install kagent and apply demo manifests)")
    sys.exit(0)
items=d.get("items") or []
if not items:
    print("FAIL|no Agent CRs (install kagent and apply demo/ )")
    sys.exit(0)
bad=[]
ok=[]
for a in items:
    ns=a["metadata"]["namespace"]; name=a["metadata"]["name"]
    st=a.get("status") or {}
    conds=st.get("conditions") or []
    ready=next((c for c in conds if c.get("type")=="Ready"), None)
    if ready and str(ready.get("status"))=="True":
        ok.append(f"{ns}/{name}")
        continue
    desired=st.get("desiredRevision") or ""
    latest=st.get("latestSuccessfulRevision") or ""
    if desired and latest and desired==latest:
        ok.append(f"{ns}/{name}")
        continue
    msg=ready.get("message") if ready else (f"desired={desired} latestSuccessful={latest}" if (desired or latest) else "no Ready condition")
    bad.append(f"{ns}/{name}: {msg}")
print(("OK|%d Ready: %s" % (len(ok), ", ".join(ok))) if not bad else ("FAIL|" + "; ".join(bad)))
' || echo "FAIL|Agent CRD not available (install kagent and apply demo manifests)"
)"
add "kagent agents Ready" "${agent_out%%|*}" "${agent_out#*|}"

echo
echo "=== resumo ==="
printf '%-28s %-6s %s\n' "CHECK" "RESULT" "DETAIL"
printf '%-28s %-6s %s\n' "-----" "------" "------"
fail=0
for row in "${RESULTS[@]}"; do
  IFS='|' read -r name status detail <<<"$row"
  printf '%-28s %-6s %s\n' "$name" "$status" "$detail"
  [ "$status" = "FAIL" ] && fail=1
done

if [ "$fail" -ne 0 ]; then
  echo
  echo "algum check falhou (exit 1)."
  exit 1
fi
echo
echo "todos os checks obrigatórios passaram (SKIP é aceitável)."
exit 0
