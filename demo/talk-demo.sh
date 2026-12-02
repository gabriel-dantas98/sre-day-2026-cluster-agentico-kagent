#!/usr/bin/env bash
# Demo da talk "Cluster Agêntico com kagent" (SRE Day 02/12/2026) — versão curta.
# Ordem pedida pelo Gabs (substitui demo/full-demo.sh no vídeo):
#   1. o que o helm install do kagent sobe (controllers, CRDs, pods)
#   2. kubectl apply na ordem dos slides: ModelConfig → AgentTemplate → resto → Agent
#   3. (gravação) UI do kagent + kubectl, sem curl
#   4. (gravação) 3 perguntas no chat da UI: cluster, MCP, deploy do nginx público
#   5. (gravação) traces dessas mensagens no Langfuse
#
# Uso:
#   ./demo/talk-demo.sh           # passos 1 e 2 (terminal)
#   ./demo/talk-demo.sh 1|2|3     # um passo (3 = kubectl get, para ficar lado a lado da UI)
#   ./demo/talk-demo.sh reset     # apaga só o que esta demo cria (agente, demo-palestra, alb-public)
# Nunca imprime segredos (a chave do modelo só aparece como nome de Secret).
set -uo pipefail
cd "$(dirname "$0")/.."
TYPE_SPEED=${TYPE_SPEED:-0.025}; PAUSE=${PAUSE:-1.6}; YAML_PAUSE=${YAML_PAUSE:-4}
C='\033[1;36m'; G='\033[0;90m'; Y='\033[1;33m'; R='\033[0m'
DIR=demo/talk-demo

say()  { printf "${G}# %s${R}\n" "$*"; sleep 0.6; }
title(){ clear; printf "\n${Y}━━ %s ━━${R}\n\n" "$*"; sleep 0.8; }
p() {
  printf "${C}\$ ${R}"; local s="$*" i
  for ((i=0;i<${#s};i++)); do printf '%s' "${s:i:1}"; sleep "$TYPE_SPEED"; done
  sleep 0.3; printf '\n'; eval "$s"; sleep "$PAUSE"
}
fim() { printf "\n${G}# fim do passo $1${R}\n"; sleep 1; }
yaml() {
  clear; printf "\n${Y}━━ 2/3 · %s ━━${R}\n\n" "$1"; say "$2"
  p "grep -v '^#' $DIR/$3"; sleep "$YAML_PAUSE"
}

step1() { title "1/3 · o que o helm install sobe"
  say "no cluster: kagent install --namespace kagent --profile minimal"
  p "helm list -A | awk 'NR==1 || /kagent|substrate/' "
  say "controllers, UI, tools (MCP) e Postgres"
  p "kubectl get pods -n kagent"
  say "CRDs do kagent e do Agent Substrate"
  p "kubectl get crd -o name | grep -E 'kagent.dev|ate.dev'"
  fim 1
}

step2() { title "2/3 · aplicando os YAMLs, na ordem dos slides"
  yaml "ModelConfig" "qual LLM; a chave fica num Secret, só o nome aparece" 01-modelconfig.yaml
  p "kubectl apply -f $DIR/01-modelconfig.yaml"
  yaml "AgentTemplate" "prompt + modelo + tools do MCP" 02-agenttemplate.yaml
  p "kubectl apply -f $DIR/02-agenttemplate.yaml"
  yaml "RemoteMCPServer" "de onde vêm as tools (MCP do kagent-tools)" 03-remotemcpserver.yaml
  p "kubectl apply -f $DIR/03-remotemcpserver.yaml"
  yaml "o resto" "namespace demo-palestra + IngressClass pública (ALB separado)" 04-resto.yaml
  p "kubectl apply -f $DIR/04-resto.yaml"
  say "skill de design: ConfigMap com o HTML e o logo oficial do SREday"
  p "kubectl apply -f $DIR/06-palestra-page-skill.yaml"
  p "kubectl -n demo-palestra get configmap palestra-page-skill"
  yaml "Agent" "por último: template + harness = o agente de fato" 05-agent.yaml
  p "kubectl apply -f $DIR/05-agent.yaml"
  p "kubectl -n kagent wait agent/primeiro-agente --for=condition=Ready --timeout=180s"
  fim 2
}

step3() { title "3/3 · o que acabamos de criar"
  p "kubectl -n kagent get modelconfig/primeiro-modelo agenttemplate/primeiro-agente remotemcpserver/primeiro-tools agent/primeiro-agente"
  p "kubectl get ns demo-palestra; kubectl get ingressclass alb-public"
  say "agora a UI do kagent: https://kagent.sre-day.gdantas.com.br"
  fim 3
}

reset() {
  kubectl delete -f $DIR/05-agent.yaml -f $DIR/02-agenttemplate.yaml \
    -f $DIR/03-remotemcpserver.yaml -f $DIR/01-modelconfig.yaml --ignore-not-found
  kubectl delete ingressclass alb-public --ignore-not-found
  kubectl delete ingressclassparams alb-public --ignore-not-found
  kubectl delete ns demo-palestra --ignore-not-found --wait=true
  echo "reset ok (só o que a talk-demo cria)"
}

case "${1:-all}" in
  1|2|3) "step$1" ;;
  reset) reset ;;
  all) step1; step2; step3 ;;
esac
