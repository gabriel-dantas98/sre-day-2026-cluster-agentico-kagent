"""Esqueleto Google ADK + kagent-adk (KAgentApp). Não é um binário pronto.

O bootstrap (materialize_from_bootstrap + KAgentApp.build) copia o exemplo
oficial: https://kagent.dev/docs/kagent/latest/agents/bring-your-own-agent/

Preencha build_agent() e o agent_card antes do build. A chave do LLM precisa
estar no ambiente do Actor (veja adk-visitor-harness.yaml.tmpl); o ModelConfig
gerenciado do kagent não é injetado no harness byo.
"""

from __future__ import annotations

from kagent.adk import KAgentApp
from kagent.core import KAgentConfig, materialize_from_bootstrap

# Preencha com o AgentCard / tipos do kagent-adk + ADK na versão que você pinar.
card = None


def build_agent():
    # Exemplo de intenção (complete com a API atual do Google ADK):
    #   from google.adk.agents import Agent
    #   return Agent(
    #       name="a2a-visitor",
    #       model="...",
    #       instruction="Você é o visitante A2A da talk Cluster Agêntico com kagent. "
    #                   "Explique o cluster e as personas em português. Não altere workloads.",
    #   )
    raise NotImplementedError("complete build_agent() and agent_card before building the image")


def main() -> None:
    materialize_from_bootstrap("/config")
    config = KAgentConfig.from_file()
    KAgentApp(
        root_agent_factory=build_agent,
        agent_card=card,
        kagent_api_url=config.api_url,
        app_name=config.app_name,
    ).build()


if __name__ == "__main__":
    main()
