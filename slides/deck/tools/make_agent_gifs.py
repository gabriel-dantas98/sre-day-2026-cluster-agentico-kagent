#!/usr/bin/env python3
"""GIFs animados dos 5 agentes do cluster, fundo transparente, para o deck.

Reaproveita os sprites aprovados (art/codex-tests/*-front) e as animações de
art/codex-tests/gifs/make_idle.py (bob, piscada, traço de cada bot), mas sem o
fundo chapado: o GIF fica transparente e assenta no fundo escuro do Operator.
Gera também um PNG estático (quadro 0) para prefers-reduced-motion.

Esse scratch não vem no clone público. Os GIFs publicados estão em
slides/deck/assets/agents/.

Uso: python3 slides/deck/tools/make_agent_gifs.py   (só Pillow)
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ART = REPO / "art/codex-tests"
if not (ART / "gifs" / "make_idle.py").is_file():
    raise SystemExit(
        "art/codex-tests não está neste clone. Use os GIFs em slides/deck/assets/agents/."
    )

from PIL import Image  # noqa: E402

sys.path.insert(0, str(ART / "gifs"))
import make_idle as mi  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "assets/agents"
SCALE = 5
KEY = (255, 0, 255)
# id do Agent no cluster -> (callsign, sprite, traço)
AGENTS = {
    "bug-developer": ("Bugadeiro", "bugadeiro-front/bugadeiro-front-v2.png", "gear"),
    "plantonista": ("Vigia", "vigia-front/vigia-front-v1.png", "siren"),
    "sre-observability": ("Grafos", "grafos-front/grafos-front-v1.png", "sparkline"),
    "sre": ("Helm", "helm-front/helm-front-v1.png", "wheel"),
    "sao-jeronimo": ("Jerônimo", "jeronimo-front/jeronimo-front-v1.png", "book"),
}


def frames_for(slug, src, trait):
    im = mi.load_sprite(ART / src)
    w, h = im.size
    cw, ch = w + mi.PAD * 2, h + mi.PAD * 2 + 2
    out = []
    for fi in range(mi.NFRAMES):
        work = mi.apply_trait(im.copy(), trait, fi)
        if fi == mi.BLINK_FRAME:
            work = mi.apply_blink(work, slug)
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        c.paste(work, (mi.PAD, mi.PAD + 2 - mi.BOB[fi]), work)
        out.append(c.resize((cw * SCALE, ch * SCALE), Image.Resampling.NEAREST))
    return out


def to_p(frames):
    """Paleta única com uma cor-chave transparente (pixel art = alfa binário)."""
    flat = []
    for f in frames:
        bg = Image.new("RGBA", f.size, KEY + (255,))
        a = f.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
        bg.paste(f.convert("RGB"), (0, 0), a)
        flat.append(bg.convert("RGB"))
    strip = Image.new("RGB", (flat[0].width, flat[0].height * len(flat)))
    for i, f in enumerate(flat):
        strip.paste(f, (0, i * f.height))
    pal = strip.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in flat]
    p = pal.getpalette()
    n = len(p) // 3
    key = min(range(n), key=lambda i: sum((p[i * 3 + k] - KEY[k]) ** 2 for k in range(3)))
    return q, key


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for agent, (label, src, trait) in AGENTS.items():
        slug = src.split("-front")[0]
        fr = frames_for(slug, src, trait)
        q, key = to_p(fr)
        dest = OUT / f"{agent}.gif"
        q[0].save(dest, save_all=True, append_images=q[1:], duration=int(mi.DURATION_MS * 1.4),
                  loop=0, disposal=2, transparency=key, optimize=False)
        fr[0].save(OUT / f"{agent}.png")
        print(agent, label, fr[0].size, dest.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
