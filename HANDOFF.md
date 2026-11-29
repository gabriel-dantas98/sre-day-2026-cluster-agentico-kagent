# HANDOFF — SRE Day 2026 (talk 02/12)

Dump de 28/11/2026 (America/Sao_Paulo) para outro agente continuar. Sem segredos neste arquivo nem no repo.

- Talk: **Cluster Agêntico com kagent**, SRE Day, 2 de dezembro de 2026, Campinas.
- Repo canônico: [gabriel-dantas98/sre-day-2026-cluster-agentico-kagent](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent), branch `main`.
- Pasta de assets para o agente da apresentação: [`handoff/apresentacao/`](handoff/apresentacao/README.md).
- Cluster: EKS `sre-day-kagent`, us-east-1 — **derrubado em 28/11/2026 21:38 (America/Sao_Paulo)** com OK do Gabs (119 recursos, destroy exit 0, sem sobras de ALB/NAT/EIP/VPC). Religar: [`REBUILD.md`](REBUILD.md). UIs (quando subir de novo): https://kagent.sre-day.gdantas.com.br e https://langfuse.sre-day.gdantas.com.br (projeto `sre-day-kagent`).
- **Teardown do cluster só com OK explícito do Gabs.**
- Operar o cluster a partir do Mac do Gabs (`73edb476`, `~/sre-day-2026`): **não é git repo**, não tem Makefile. Sessão `aws login` expira com frequência. Não passar tokens a outros agentes.
- Backups (tfvars + state pré-destroy, **não commitar**): `~/sre-day-2026-backup/` no Mac e `/workspace/sre-day-2026-backup/` no box.

## O que já está no main

- Vídeo da demo completa: `demo/video/full-demo.mp4` (~5 min 02 s, 1080p, sem áudio). Script: `demo/full-demo.sh` + `demo/README.md`.
- Prints reais: `slides/assets/kagent-ui/`, `slides/assets/langfuse/`, `slides/assets/demo/`.
- Logos CNCF + IA: `slides/assets/logos/`.
- Init headless do Langfuse (as code): `eks-demo/langfuse-init.tf`. Mapping agente/sessão no collector e dashboard de custos.
- Whoami no deck de produção (merge de `talk-whoami`); fotos em `slides/assets/whoami/`.
- Variante Claude Design em `slides/deck-claude/web/` (não na árvore antiga do Mac).
- Fallback manual do collector (não imprime chaves; preferir o Terraform): `eks-demo/scripts/configure-langfuse-otel.sh`.

## Issues abertas (`handoff`)

| # | tema |
| --- | --- |
| [#4](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent/issues/4) | Encaixar prints no deck (slides ~10, 13, 16, 19, 29b), Google Slides e Claude Design |
| [#5](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent/issues/5) | Auto-deploy Vercel bloqueado no e-mail do Gabs (`sre-day-2026-deck` e `sre-day-2026-deck-claude`) |
| [#6](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent/issues/6) | `grafana-mcp` Forbidden (0 tools) e `sao-jeronimo` com 0 tools |
| [#7](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent/issues/7) | Aprovar rascunhos das cenas e gerar as 5 que faltam (Fal ~US$ 5, LoRA do Bugadeiro) |
| [#8](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent/issues/8) | Claude Design: trocar slide 02 pelo whoami (`slides/deck-claude/UPDATE.md`) |
| [#9](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent/issues/9) | Lacunas Langfuse: Sessions $0, spans sem nome, I/O undefined, p95 do SendMessage |
| [#10](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent/issues/10) | Operação do cluster: sobras da demo, allowlist do ALB, sessão AWS |
| [#11](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent/issues/11) | Checklist de ensaio (ordem dos slides, roteiro do vídeo, recovery) |
| [#12](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent/issues/12) | Branch `wip/gitops-slides-local` no remoto, **sem merge** (Gabs pediu para não publicar) |

Google Slides: https://docs.google.com/presentation/d/1bx6VjAlIe-RNQ9Q946j4-tMiWKk1rxftQYlIMAC518U/edit

## Mac vs repo (28/11)

A pasta `~/sre-day-2026` no Mac foi comparada com o repo (sem `terraform.tfvars`, tfstate, `.terraform`, kubeconfig, `.env` ou chaves).

- Quase tudo que importa já estava no `main`, muitas vezes numa árvore mais nova (`slides/deck-claude/web/…`, README/scripts do `eks-demo` e `runbook-ui`).
- Não havia `README.md` na raiz do Mac. O `eks-demo/README.md` do Mac estava **atrás** do repo (ainda descrevia o fluxo manual de chaves do Langfuse). A versão do repo foi mantida; não vale a pena guardar a do Mac como `docs/README-mac.md`.
- Importado neste dump: `eks-demo/scripts/configure-langfuse-otel.sh`, `demo/record/browser/package-lock.json`, `slides/deck-claude/UPDATE.md`.
- `plans/` no Mac (logs/tfplan) ficou de fora de propósito.

## Esboço de ensaio (completar na #11)

Gabs sai quarta ~06:00 da Barra Funda. Hotel Assay Plaza: cancelamento grátis até 29/11/2026 23:59 (America/Sao_Paulo) — só avisar, não cancelar sem OK.

1. **Ordem dos slides:** `slides/deck/slides/*.md`. Preview https://sre-day-2026-deck.vercel.app (deploy pode estar preso na #5). Encaixar prints (#4) antes do ensaio final.
2. **Vídeo:** `demo/video/full-demo.mp4`, na ordem helm → controllers → CRDs → `primeiro-agente` → chat leitura/scale em `demo-agente/web` → Argo Events + `demo-ui` → prints do Langfuse. Tudo gravado de verdade no cluster.
3. **Recovery:** `./demo/full-demo.sh reset` limpa a demo (não é teardown). Se o ingress falhar, conferir IP na allowlist (#10) ou `kubectl port-forward -n kagent svc/kagent-ui 8082:8080`. Teardown/apply da plataforma: `eks-demo/scripts/`, **só com OK**.

## Regras

- Não commitar `terraform.tfvars`, `*.tfstate`, `.terraform/`, kubeconfig, `.env` ou chaves (SSM `/sre-day/kagent/*` inclusive).
- Não enviar para cliente, não publicar, não comprar (Fal, hotel) e não derrubar o cluster sem OK do Gabs.
