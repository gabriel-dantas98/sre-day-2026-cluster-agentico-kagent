# Apêndice: Slack + kagent (opcional, depois da demo base)

No kagent 1.0 o recurso `AgentHarness` da linha 0.x **foi removido**. Não há equivalente nativo que suba OpenClaw/Hermes com canais Slack/Telegram prontos. Fontes: [release notes 1.0](https://kagent.dev/docs/kagent/latest/reference/release-notes/1.0/) e o guia de upgrade 0.x.

Caminhos que ainda valem para a talk:

## 1. Bot Slack chamando o A2A do agente (mais simples)

A2A fica sempre ligado no kagent 1.0. Um bot (Slack Bolt, ou o exemplo antigo de ponte) faz uma chamada HTTP para:

```
http://kagent-controller.kagent.svc.cluster.local:8083/agents/<namespace>/<name>
```

O token do Slack vai num Secret do cluster (de preferência via External Secrets, no mesmo SSM Parameter Store, prefixo `/sre-day/`). Ninguém precisa expor o agente na internet se o bot rodar dentro do cluster.

A documentação 0.x ([slack-a2a](https://kagent.dev/docs/kagent/0.x/examples/slack-a2a/), [discord-a2a](https://kagent.dev/docs/kagent/0.x/examples/discord-a2a/)) descreve esse padrão. Trate-a como referência de arquitetura, não como manifesto copy-paste da 1.0.

## 2. Harness `byo` com imagem OpenClaw

Se quiser mostrar OpenClaw no palco: crie um `Harness` com runtime `byo` apontando para uma imagem OpenClaw que implemente o contrato A2A do kagent, e conecte o Slack pelo próprio OpenClaw. Isso substitui o antigo AgentHarness.

## Fecho sugerido para a talk

Alguém pergunta no Slack "quais pods estão quebrados?" e o agente responde de dentro do EKS. Deixe isso para depois que a plataforma (ESO, ingress, OTel, Langfuse) estiver no ar — não bloqueia o caminho mínimo.
