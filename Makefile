# Port-forwards das UIs da demo (EKS sre-day-kagent). Só leitura: não aplica nada.
# Conferido no cluster em 27/11/2026: nomes e portas dos Services abaixo.
#
# Uso: make argocd | grafana | prometheus | langfuse | kagent | urls
# Ctrl-C encerra o port-forward. As senhas nunca são impressas — só o comando
# para você rodar localmente.

.PHONY: help urls argocd grafana prometheus langfuse kagent argo-events \
	argocd-password grafana-password

PF = kubectl port-forward --address 127.0.0.1

help:
	@echo "targets: urls argocd grafana prometheus langfuse kagent argo-events"
	@echo "senhas (só imprime o comando): make argocd-password grafana-password"

urls:
	@echo "port-forward (make <alvo>):"
	@echo "  Argo CD     http://127.0.0.1:8081   make argocd"
	@echo "  Grafana     http://127.0.0.1:3001   make grafana"
	@echo "  Prometheus  http://127.0.0.1:9090   make prometheus"
	@echo "  Langfuse    http://127.0.0.1:3000   make langfuse"
	@echo "  kagent UI   http://127.0.0.1:8082   make kagent"
	@echo "  Argo Events (sem UI)                make argo-events"
	@echo
	@echo "Ingress no ALB (grupo sre-day), se o seu IP estiver em allowed_cidrs:"
	@echo "  https://kagent.sre-day.gdantas.com.br"
	@echo "  https://grafana.sre-day.gdantas.com.br"
	@echo "  https://langfuse.sre-day.gdantas.com.br"
	@echo "  (Argo CD e Prometheus não têm Ingress.)"

# Argo CD foi instalado com configs.params.server.insecure=true, então HTTP na :80 funciona.
argocd:
	@echo "Argo CD  http://127.0.0.1:8081  (usuário: admin)"
	@echo "senha: rode  make argocd-password"
	$(PF) -n argocd svc/argocd-server 8081:80

grafana:
	@echo "Grafana  http://127.0.0.1:3001  (usuário: admin, salvo no secret)"
	@echo "senha: rode  make grafana-password"
	$(PF) -n observability svc/kube-prometheus-stack-grafana 3001:80

prometheus:
	@echo "Prometheus  http://127.0.0.1:9090"
	$(PF) -n observability svc/kube-prometheus-stack-prometheus 9090:9090

langfuse:
	@echo "Langfuse  http://127.0.0.1:3000"
	$(PF) -n langfuse svc/langfuse-web 3000:3000

kagent:
	@echo "kagent UI  http://127.0.0.1:8082"
	$(PF) -n kagent svc/kagent-ui 8082:8080

# Argo Events não tem interface. A UI de eventos do Argo é a do Argo Workflows
# (argo-server), que não está neste cluster. EventBus/EventSource/Sensor: kubectl.
argo-events:
	@echo "Argo Events não tem UI."
	@echo "Não há Argo Workflows (argo-server) instalado — confirmado no cluster."
	@echo "Para inspecionar:"
	@echo "  kubectl -n argo-events get eventbus,eventsource,sensor,pods"
	@echo "  kubectl -n argo-events logs -l eventsource-name=configmap-alerta --tail=20"
	@echo "Não há Service de interface para port-forward."

# Imprime o comando, nunca o valor da senha.
argocd-password:
	@echo "kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d; echo"

grafana-password:
	@echo "kubectl -n observability get secret kube-prometheus-stack-grafana -o jsonpath='{.data.admin-password}' | base64 -d; echo"
