# Runbook: CrashLoopBackOff

Sintoma: pod em CrashLoopBackOff, restarts subindo, eventos BackOff.

Checagem:
1. `kubectl get pod -n demo-sre` e `kubectl describe pod`.
2. `kubectl logs --previous` do container que caiu.
3. Causas comuns: comando inválido, config errada, secret ausente, probe falhando.

Correção nesta demo:
- demo-crashloop: o container roda `command: ["sh", "-c", "exit 1"]`. Troque o command para `sleep 3600` ou a imagem `public.ecr.aws/nginx/nginx:1.27` e faça `kubectl rollout restart deploy/demo-crashloop`.
- Peça aprovação humana antes do rollout.
