#!/usr/bin/env python3
"""Gera os title cards (1920x1080, tema escuro) da demo completa em out/cards/."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "out", "cards")
os.makedirs(OUT, exist_ok=True)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BG, FG, MUT, ACC = (11, 15, 20), (230, 237, 243), (139, 155, 176), (88, 166, 255)

CARDS = {
    "00-intro": ("cluster agêntico com kagent", "demo completa · EKS sre-day-kagent · SRE Day 02/12/2026", ""),
    "01": ("1/6 · kagent instalado via Helm", "helm list: kagent, kagent-crds, substrate (Agent Substrate), argo-events", "passo 1"),
    "02": ("2/6 · controllers rodando", "kagent · ate-system · argo-events", "passo 2"),
    "03": ("3/6 · os CRDs novos", "api.kagent.dev · ate.dev · argoproj.io", "passo 3"),
    "04": ("4/6 · nosso primeiro agente", "ModelConfig → RemoteMCPServer → AgentTemplate → Agent", "passo 4"),
    "05": ("5/6 · chat: leitura e execução", "kagent CLI · A2A 1.0 · tools do kagent-tools", "passo 5"),
    "06": ("6/6 · Argo Events + agente", "ConfigMap → EventSource → Sensor → argo-ui → primeiro-agente", "passo 6"),
    "07-tracing": ("tracing · OTel → Langfuse", "kagent exporta spans OTLP → otel-collector → Langfuse", "tracing"),
    "99-outro": ("obrigado!", "código da demo: github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent · demo/", "@gdantas"),
}

def center(d, y, text, font, fill):
    w = d.textlength(text, font=font)
    d.text(((1920 - w) / 2, y), text, font=font, fill=fill)

for key, (title, sub, tag) in CARDS.items():
    im = Image.new("RGB", (1920, 1080), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1920, 8], fill=ACC)
    if tag:
        center(d, 380, tag.upper(), ImageFont.truetype(FR, 30), MUT)
    center(d, 450, title, ImageFont.truetype(FB, 72), FG)
    center(d, 570, sub, ImageFont.truetype(FR, 34), MUT)
    center(d, 980, "kagent · Agent Substrate · Argo Events · EKS", ImageFont.truetype(FR, 24), (70, 85, 105))
    im.save(os.path.join(OUT, f"{key}.png"))
print("ok", OUT)
