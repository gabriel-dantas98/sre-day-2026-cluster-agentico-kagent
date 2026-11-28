#!/usr/bin/env bash
# Demo completa da talk "Cluster Agêntico com kagent" (SRE Day 02/12/2026).
# Estilo demo-magic: digita o comando, roda de verdade no cluster, pausa.
#   ./demo/full-demo.sh          -> todos os passos (ENTER entre passos se INTERACTIVE=1)
#   ./demo/full-demo.sh 4        -> só o passo 4
#   ./demo/full-demo.sh reset    -> apaga só o que a demo cria (primeiro-agente e demo-agente)
# Nunca imprime segredos: só nomes de Secret aparecem (apiKeySecret), nunca valores.
set -uo pipefail
cd "$(dirname "$0")/.."
TYPE_SPEED=${TYPE_SPEED:-0.025}; PAUSE=${PAUSE:-1.6}
C='\033[1;36m'; G='\033[0;90m'; Y='\033[1;33m'; R='\033[0m'

say()  { printf "${G}# %s${R}\n" "$*"; sleep 0.6; }
title(){ clear; printf "\n${Y}━━ %s ━━${R}\n\n" "$*"; sleep 0.8; }
p() {   # digita e executa
  printf "${C}\$ ${R}"; local s="$*" i
  for ((i=0;i<${#s};i++)); do printf '%s' "${s:i:1}"; sleep "$TYPE_SPEED"; done
  sleep 0.3; printf '\n'; eval "$s"; sleep "$PAUSE"
}
fim() { printf "\n${G}# fim do passo $1${R}\n"; sleep 1; }

step1() { title "1/6 · kagent instalado via Helm"
  say "tudo que roda no cluster veio de Helm chart"
  p "helm list -A -o json | jq -r '.[] | [.name, .namespace, .chart, .status] | @tsv' | grep -E 'kagent|substrate|argo-events' | column -t"
  p "kubectl get nodes"
  fim 1; }

step2() { title "2/6 · controllers rodando"
  say "kagent: controller (API + A2A gateway), tools (MCP), UI e Postgres"
  p "kubectl get pods -n kagent"
  say "ate-system: o Agent Substrate (sandbox/snapshot de cada agente)"
  p "kubectl get pods -n ate-system"
  say "Argo Events: controller, EventBus JetStream, EventSource e Sensor"
  p "kubectl get pods -n argo-events"
  fim 2; }

step3() { title "3/6 · os CRDs novos"
  p "kubectl get crd -o name | grep -E 'kagent.dev|ate.dev|argoproj.io' | grep -v -E 'application'"
  say "agente = Agent + AgentTemplate + ModelConfig + RemoteMCPServer + Harness"
  p "kubectl api-resources --api-group=api.kagent.dev"
  fim 3; }

yaml() {  # mostra um manifest em tela limpa, com tempo para ler
  clear; printf "\n${Y}━━ 4/6 · primeiro agente: %s ━━${R}\n\n" "$1"; say "$2"
  p "grep -v '^#' demo/first-agent/$3"; sleep "${YAML_PAUSE:-4}"; }

step4() { title "4/6 · criando nosso primeiro agente"
  say "alvo: um nginx no namespace demo-agente (fora do ArgoCD)"
  p "kubectl apply -f demo/first-agent/00-demo-app.yaml"
  yaml "1) ModelConfig" "qual LLM; a chave fica num Secret, só o nome aparece" 01-modelconfig.yaml
  yaml "2) RemoteMCPServer" "de onde vêm as tools (MCP do kagent-tools)" 02-remotemcpserver.yaml
  yaml "3) AgentTemplate" "prompt + modelo + tools permitidas" 03-agenttemplate.yaml
  yaml "4) Agent" "template + harness = runtime no Agent Substrate" 04-agent.yaml
  clear; printf "\n${Y}━━ 4/6 · aplicando na ordem ━━${R}\n\n"
  p "kubectl apply -f demo/first-agent/01-modelconfig.yaml -f demo/first-agent/02-remotemcpserver.yaml -f demo/first-agent/03-agenttemplate.yaml -f demo/first-agent/04-agent.yaml"
  p "kubectl -n kagent wait agent/primeiro-agente --for=condition=Ready --timeout=180s"
  p "kubectl -n kagent get agents"
  p "kubectl -n kagent get modelconfig primeiro-modelo; kubectl -n kagent get remotemcpserver primeiro-tools -o custom-columns=NAME:.metadata.name,PROTOCOL:.spec.protocol,ACCEPTED:.status.conditions[0].status"
  fim 4; }

pf_controller() {   # API/A2A do controller em localhost:8083 (o kagent CLI usa isso)
  if ! nc -z 127.0.0.1 8083 2>/dev/null; then
    kubectl -n kagent port-forward svc/kagent-controller 8083:8083 >/dev/null 2>&1 & sleep 3
  fi; }

step5() { title "5/6 · conversando com o agente"
  pf_controller
  p "SESSION=\$(kagent agent session create --agent primeiro-agente -o json | jq -r '.id // .session.id'); echo \$SESSION"
  say "leitura"
  p "kagent agent invoke --session \$SESSION --task 'quais pods rodam no demo-agente? quantas réplicas tem o web?'"
  say "execução"
  p "kagent agent invoke --session \$SESSION --task 'escala o deployment web para 3 réplicas'"
  p "kubectl -n demo-agente get deploy,pods"
  fim 5; }

step6() { title "6/6 · Argo Events + agente numa UI própria"
  p "kubectl get eventsources,sensors -n argo-events"
  p "./demo/argo-ui/deploy.sh"
  p "kubectl get pods -n demo-ui"
  say "abrindo a UI: kubectl -n demo-ui port-forward svc/argo-ui 8090:8080"
  fim 6; }

reset() {
  kubectl delete -f demo/first-agent/04-agent.yaml -f demo/first-agent/03-agenttemplate.yaml \
    -f demo/first-agent/02-remotemcpserver.yaml -f demo/first-agent/01-modelconfig.yaml --ignore-not-found
  kubectl delete ns demo-agente --ignore-not-found --wait=true
}

case "${1:-all}" in
  1|2|3|4|5|6) "step$1" ;;
  reset) reset ;;
  all) for s in 1 2 3 4 5 6; do "step$s"; [[ "${INTERACTIVE:-0}" == 1 ]] && read -r -p "ENTER..."; done ;;
esac
