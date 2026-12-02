# Esqueleto ADK visitor (follow-up do byoa2a)

Não aplicar no cluster até build + digest. Este diretório é o caminho oficial
Python (`kagent-adk` / `KAgentApp`) para um agente **útil**, depois que o
contrato A2A já estiver demonstrado com `byoa2a`.

## O que falta antes de ir ao palco

1. Completar `agent.py`: factory do agente ADK e o `agent_card` (o bootstrap
   `KAgentApp` já está no formato da [doc](https://kagent.dev/docs/kagent/latest/agents/bring-your-own-agent/)).
2. Build da imagem, push, e pin do `sha256` em `../adk-visitor-harness.yaml.tmpl`.
3. Entregar a chave do modelo **dentro do Actor**. O harness `byo` é opaco:
   o ModelConfig gerenciado do kagent não injeta a API key neste container.
   `spec.env` no Harness só aceita literais (`RuntimeEnvVar`); `secretKeyRef`
   é rejeitado. Não commite o valor. Este é um item em aberto — no dia,
   overlay local fora do git, ou outro canal.
4. `workload.command` tem que apontar para o entrypoint real da imagem.

Uso pensado para a talk: um “visitante A2A” que explica o cluster / a
história das personas, contrastando com o eco fixo do `byoa2a`.
