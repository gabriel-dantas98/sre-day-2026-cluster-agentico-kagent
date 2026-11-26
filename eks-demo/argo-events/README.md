# Argo Events → kagent (A2A 1.0 direto)

Validado no EKS `sre-day-kagent` em 26/11/2026 (Argo Events chart 2.4.28 / v1.9.11).

```bash
helm repo add argo https://argoproj.github.io/argo-helm
helm upgrade --install argo-events argo/argo-events --version 2.4.28 -n argo-events --create-namespace --wait
kubectl apply -f eks-demo/argo-events/        # EventBus (JetStream x3), RBAC, EventSource, Sensor
kubectl -n demo-events create configmap regra-alterada --from-literal=nota=teste
kubectl -n demo-events label cm regra-alterada alerta=sre-day      # dispara
kagent agent session list                                           # sessão nova do plantonista
```

O Sensor faz `POST http://kagent-controller.kagent.svc.cluster.local:8083/agents/kagent/plantonista` com `A2A-Version: 1.0`, sem adaptador.
Pontos que importam: método `SendMessage` (o `message/send` do A2A 0.3 dá `-32601`), `params.message.messageId` obrigatório, `role: ROLE_USER`,
e `dest: params.message.parts.0.text` gera `parts` como array. O 8083 não tem auth (`insecure`): só dentro do cluster.
Prints em `slides/deck/assets/argo-events/`.
