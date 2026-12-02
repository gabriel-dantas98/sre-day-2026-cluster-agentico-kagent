#!/usr/bin/env python3
"""Title cards 1920x1080 (tema escuro) da talk-demo, em out/cards-talk/."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "out", "cards-talk")
os.makedirs(OUT, exist_ok=True)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BG, FG, MUT, ACC = (11, 15, 20), (230, 237, 243), (139, 155, 176), (88, 166, 255)

CARDS = {
    "00-intro": ("cluster agêntico com kagent", "demo · EKS sre-day-kagent · SRE Day 02/12/2026", ""),
    "01": ("1 · o que o helm install sobe", "controllers · CRDs · pods  (kagent + Agent Substrate)", "passo 1"),
    "02": ("2 · os YAMLs, na ordem dos slides", "ModelConfig → AgentTemplate → MCP + IngressClass → Agent", "passo 2"),
    "03": ("3 · o que criamos, na UI", "kagent UI + kubectl  ·  sem curl", "passo 3"),
    "04": ("4 · três perguntas", "cluster  ·  MCP  ·  o agente publica a página da palestra", "passo 4"),
    "04b": ("o agente publica a página", "skill de design com o logo oficial do SREday", "passo 4"),
    "05": ("a página no ar", "https://palestra.sre-day.gdantas.com.br", "ao vivo"),
    "06": ("5 · traces no Langfuse", "as mesmas mensagens, com tokens, custo e tool calls", "passo 5"),
    "99-outro": ("obrigado!", "github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent", "@gdantas"),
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
    center(d, 450, title, ImageFont.truetype(FB, 64 if len(title) > 28 else 72), FG)
    center(d, 570, sub, ImageFont.truetype(FR, 32), MUT)
    center(d, 980, "kagent · Agent Substrate · Langfuse · EKS", ImageFont.truetype(FR, 24), (70, 85, 105))
    im.save(os.path.join(OUT, f"{key}.png"))
print("ok", OUT)
