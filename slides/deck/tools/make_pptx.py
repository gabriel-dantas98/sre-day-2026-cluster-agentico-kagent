#!/usr/bin/env python3
"""Gera slides/deck/sre-day-2026.pptx a partir de slides/deck/slides/*.md (fonte única).

Texto sempre em caixas de texto reais (editável no Google Slides). Notas do orador
vêm do bloco ??? de cada .md. Cada demo ao vivo vira: slide só com o prompt + slide
com placeholder de vídeo ("a gravar"), com o que o vídeo deve mostrar.

Uso:  python3 slides/deck/tools/make_pptx.py [saida.pptx]      (python-pptx, Pillow, segno)
Sem segredos: só lê os .md, assets/ e arquivos YAML do repo.
"""
import io, math, re, sys
from pathlib import Path
from PIL import Image, ImageSequence
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from build import AGENTS, ALIAS, parse_front  # noqa: E402

D = Path(__file__).resolve().parent.parent
REPO = D.parents[1]
SRC = D / "slides"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else D / "sre-day-2026.pptx"
DECK_URL = "https://gdantas.com.br/talks/sre-day-2026"

MONO, SANS = "Martian Mono", "IBM Plex Sans"
C = dict(bg="09080D", fg="F5F3F8", txt="E2DFE8", dim="C5C1CE", amber="DEA627", panel="12101A", panel2="07060A",
         line="3A3648", ok="7FB886", bad="E86AA6", warn="F0A35A")
SW, SH = 13.333, 7.5
MX = 0.65

# ---------------------------------------------------------------- títulos-afirmação (BO-9)
TITLES = {
    "03": "Plataforma dá runtime a todo time, *menos aos próprios agentes*",
    "04": "Um runtime de agente precisa de *seis coisas*",
    "05": "Só o *kagent* roda no seu cluster como CRD",
    "06": "O kagent foi de ferramenta interna a *1.0 GA* em 2026",
    "07": "O kagent tem *1 ano e 8 meses*; o que é novo é a 1.0",
    "08": "O cluster nasce do Terraform; *o resto é Argo lendo o repo*",
    "09": "O repo é a *fonte da verdade*; mudar fora dele é drift",
    "10": "Quatro recursos do kagent 1.0 *fazem a demo*",
    "11": "Cada conversa roda num *sandbox* gVisor",
    "12": "Instalar o kagent é *dar sync* no Argo",
    "13b": "Mudou o prompt? *Nova revisão* em segundos",
    "17": "O Bugadeiro tem *duas identidades*, dois escopos",
    "16": "Um agente é *um YAML no repo*",
    "21": "O Vigia *lê tudo*; escrever pede aprovação",
    "24": "Um PromQL inválido passa no Argo: *tudo verde, regra morta*",
    "25": "O Vigia percebe o erro que *ninguém olha*",
    "26": "A correção vai pro *repo*, não pro chart",
    "27": "Depois do merge, a *evidência* confirma",
    "28": "O ciclo fecha em *postmortem*, com merge humano",
    "29": "Schedule é *polling*: cron + prompt fixo",
    "29b": "Evento → *Argo Events* → agente, sem adaptador",
}
TAKEAWAY = "Agente em plataforma é *CRD no git*: o repo descreve, o Argo aplica, o humano aprova."

# ---------------------------------------------------------------- demos -> vídeos a gravar
DEMOS = [
    dict(n=1, after="09", name="Cluster e GitOps", prompt=None, dur="60–90 s",
         shows=["kubectl get nodepools,nodes (5 Ready) e pods por namespace",
                "Argo CD: app-of-apps, platform/kagent Synced · Healthy, agent-* em sync manual"]),
    dict(n=2, after="13", name="kagent instalado + UI", prompt=None, dur="45–60 s",
         shows=["kubectl get pods -n kagent (controller, ui, tools, postgres Running)",
                "Tour da kagent UI: agentes, sessões, tools, agendamentos"]),
    dict(n=3, after="18", name="Bugadeiro entra no cluster", prompt=None, dur="45–60 s",
         shows=["git log do eks-demo/demo/03-bug-developer/ (commit já no repo)",
                "argocd app sync agent-bug-developer: OutOfSync → Synced · Healthy",
                "kubectl get agent -n kagent bug-developer → READY True (opcional: secrets-check da identidade, 10 s)"]),
    dict(n=4, after="19", name="Conversa 1: sobe um nginx",
         prompt="Bugadeiro, sobe um nginx no namespace demo com uma página num ConfigMap dizendo “Olá, SRE Day Campinas”.",
         dur="60–90 s",
         shows=["O prompt enviado ao Bugadeiro (UI ou A2A 1.0 com header A2A-Version)",
                "Resposta citando deploy/nginx, cm/nginx-pagina, svc/nginx",
                "kubectl get deploy,cm,svc -n demo e curl localhost:8080 | grep h1 → <h1>Olá, SRE Day Campinas</h1>"]),
    dict(n=5, after="22", name="Vigia entra + Schedule",
         prompt="Vigia, como está o cluster agora?", dur="60–90 s",
         shows=["argocd app sync agent-plantonista → READY True",
                "A pergunta ao Vigia e a resposta (5 nodes, 59 pods, nenhum alerta ativo)",
                "Schedule: cron */5, prompt fixo, execução PENDING → RUNNING → SUCCEEDED"]),
    dict(n=6, after="24", name="PromQL inválido, Argo verde", prompt=None, dur="45–60 s",
         shows=["O commit com a expr quebrada: sum(rate(http_requests_total[5m]) by (job) >",
                "argocd app sync demo-nginx → Synced · Healthy (o verde mentiroso)"]),
    dict(n=7, after="25", name="O Vigia percebe",
         prompt="Schedule */5: “verifique regras e alertas que mudaram no último sync”", dur="60–90 s",
         shows=["Disparo do Schedule (TriggerScheduledRun) e a sessão nova do Vigia",
                "Log do prometheus-operator com 'invalid rule' / parse error",
                "kubectl get events (Warning InvalidConfiguration) e /api/v1/rules sem sre-day-nginx"]),
    dict(n=8, after="26", name="Corrige no repo",
         prompt="Vigia, pede pro Bugadeiro corrigir no repo.", dur="60–90 s",
         shows=["Vigia chama o Bugadeiro por A2A; PR aberto por bugadeiro-sre-day[bot]",
                "Gabs revisa e clica merge no GitHub (nada de gh pr merge no slide)",
                "Argo sync de main → Synced"]),
    dict(n=9, after="27", name="Nova evidência",
         prompt="Vigia, confirma?", dur="45–60 s",
         shows=["/api/v1/rules agora lista sre-day-nginx",
                "amtool alert query alertname=NginxDown → active",
                "Resposta do Vigia: regra carregada, sem novo Event InvalidConfiguration"]),
    dict(n=10, after="29b", name="Argo Events (opcional / backup)", prompt=None, dur="45–60 s",
         shows=["kubectl create configmap + label alerta=sre-day em demo-events",
                "Logs do EventSource e do Sensor (trigger a2a-plantonista ok)",
                "Sessão nova do Vigia na UI com a resposta (prints em assets/argo-events/)"]),
]
RUN_TO_DEMO = {"nodes": 1, "argo-apps": 1, "kagent-status": 2, "kagent-api": 2, "apply-bug-agent": 3, "agents-ready": 3,
               "secrets-check": 3, "a2a-send": 4, "apply-pl-agent": 5, "chat": 5, "argo-nginx": 6, "promql": 9, "alert-fire": 9}

# ---------------------------------------------------------------- imagens (leves p/ caber no upload do Drive)
CACHE = Path("/tmp/sre-day-pptx-cache"); CACHE.mkdir(exist_ok=True)


def agent_gif(aid, width=240):
    out = CACHE / f"{aid}-{width}.gif"
    if out.exists():
        return out
    im = Image.open(D / f"assets/agents/{aid}.gif")
    frames, durs = [], []
    for fr in ImageSequence.Iterator(im):
        rgba = fr.convert("RGBA")
        h = round(rgba.height * width / rgba.width)
        rgba = rgba.resize((width, h), Image.NEAREST)
        alpha = rgba.getchannel("A")
        pal = rgba.convert("RGB").quantize(63, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        px, al = pal.load(), alpha.load()
        for y in range(h):
            for x in range(width):
                if al[x, y] < 128:
                    px[x, y] = 63
        pal.putpalette(pal.getpalette()[:63 * 3] + [0, 0, 0] * 1 + [0] * (3 * 192))
        frames.append(pal); durs.append(fr.info.get("duration", 210))
    frames[0].save(out, save_all=True, append_images=frames[1:], loop=0, duration=durs, transparency=63, disposal=2, optimize=True)
    return out


def agent_png(aid, width=120):
    out = CACHE / f"{aid}-{width}.png"
    if not out.exists():
        im = Image.open(D / f"assets/agents/{aid}.png").convert("RGBA")
        im.resize((width, round(im.height * width / im.width)), Image.NEAREST).save(out, optimize=True)
    return out


def avatar():
    out = CACHE / "avatar.png"
    if not out.exists():
        Image.open(D / "assets/gd-avatar.png").convert("RGBA").resize((420, 420), Image.LANCZOS).save(out, optimize=True)
    return out


def qr_png(url):
    import segno
    out = CACHE / "qr.png"
    segno.make(url, error="m").save(str(out), scale=12, border=2, dark="#09080d", light="#ffffff")
    return out


# ---------------------------------------------------------------- helpers de desenho
def rgb(h):
    return RGBColor.from_string(h)


def aid_of(x):
    a = ALIAS.get(x.lower(), x)
    return a if a in AGENTS else None


def inline_runs(s):
    """`code`, **forte**, *âmbar*, [t](u) -> [(texto, estilo)]"""
    out = []
    for part in re.split(r"(`[^`]+`)", s):
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append((part[1:-1], "code")); continue
        for t in re.split(r"(\*\*.+?\*\*|\*.+?\*|\[[^\]]+\]\([^)]+\))", part):
            if not t:
                continue
            if t.startswith("**"):
                out.append((t[2:-2], "bold"))
            elif t.startswith("*") and t.endswith("*") and len(t) > 2:
                out.append((t[1:-1], "amber"))
            elif t.startswith("["):
                m = re.match(r"\[([^\]]+)\]\(([^)]+)\)", t)
                out.append((m.group(1), "amber"))
            else:
                out.append((t.replace("\\n", "\n"), "n"))
    return out


def plain(s):
    return "".join(t for t, _ in inline_runs(s))


def add_runs(p, s, size, color, font=SANS, bold=False, amber=C["amber"], mono_runs=True):
    for t, st in inline_runs(s):
        r = p.add_run(); r.text = t
        f = r.font; f.size = Pt(size)
        f.name = MONO if (st == "code" and mono_runs) else font
        f.bold = bold or st == "bold"
        f.color.rgb = rgb(amber if st == "amber" else (C["fg"] if st == "code" else color))
        if st == "code":
            f.size = Pt(max(size - 2, 10))


def est_lines(text, size, width_in, mono=False):
    cw = size * (0.74 if mono else 0.5) / 72
    per = max(int(width_in / cw), 8)
    return sum(max(1, math.ceil(len(l) / per)) for l in text.split("\n"))


def est_h(text, size, width_in, mono=False, lead=1.28):
    return est_lines(text, size, width_in, mono) * size * lead / 72 + 0.12


class Canvas:
    def __init__(self, slide):
        self.s = slide

    def rect(self, x, y, w, h, fill=None, line=None, lw=1.0, rounded=True, dash=False):
        sh = self.s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
                                     Inches(x), Inches(y), Inches(w), Inches(h))
        if rounded:
            sh.adjustments[0] = 0.06 if min(w, h) > 0.5 else 0.2
        if fill:
            sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
        else:
            sh.fill.background()
        if line:
            sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
            if dash:
                sh.line.dash_style = MSO_LINE.DASH
        else:
            sh.line.fill.background()
        sh.shadow.inherit = False
        sh.text_frame.text = ""
        return sh

    def text(self, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT, margins=(0.02, 0.02)):
        """paras: lista de callables(p) que preenchem cada parágrafo."""
        tb = self.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = Inches(margins[0]); tf.margin_top = tf.margin_bottom = Inches(margins[1])
        for i, fill in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            fill(p)
        return tb

    def simple(self, x, y, w, h, s, size, color=None, font=SANS, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, upper=False):
        color = color or C["txt"]
        return self.text(x, y, w, h, [lambda p: add_runs(p, s.upper() if upper else s, size, color, font, bold)], anchor, align)

    def pic(self, path, x, y, w=None, h=None):
        kw = {}
        if w: kw["width"] = Inches(w)
        if h: kw["height"] = Inches(h)
        return self.s.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)

    def line(self, x1, y1, x2, y2, color=C["line"], w=1.5):
        c = self.s.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        c.line.color.rgb = rgb(color); c.line.width = Pt(w)


# ---------------------------------------------------------------- parser dos .md
def parse_md(path):
    meta, body = parse_front(path.read_text(encoding="utf-8"))
    body, _, notes = body.partition("\n???")
    analogia = "<!-- analogia: Gabs define -->" in body
    body = body.replace("<!-- analogia: Gabs define -->", "")
    lines, i, blocks, lst = body.splitlines(), 0, [], []

    def flush():
        if lst:
            items = []
            for x in lst:
                m = re.match(r"^\[\d+\]\s*(.*)$", x); x = m.group(1) if m else x
                k, sep, v = x.partition(" :: ")
                items.append((k, v) if sep else (None, x))
            blocks.append(("list", items)); lst.clear()

    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("- "):
            lst.append(s[2:]); i += 1; continue
        flush()
        if s.startswith("```"):
            info = s[3:].split(); kind = info[0] if info else "code"
            opts = dict(x.split("=", 1) if "=" in x else (x, "1") for x in info[1:])
            buf = []; i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            blocks.append(("term" if kind == "term" else "snip", opts, buf)); continue
        if s.startswith(":::"):
            info = s[3:].split(); kind = info[0] if info else ""
            opts = dict(x.split("=", 1) if "=" in x else (x, "1") for x in info[1:])
            buf = []; i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                if lines[i].strip(): buf.append(lines[i].strip())
                i += 1
            i += 1
            blocks.append((kind, opts, buf)); continue
        if s.startswith("|"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                buf.append(lines[i].strip()); i += 1
            rows = [[c.strip() for c in r.strip("|").split("|")] for r in buf if not re.match(r"^\|[\s:|-]+\|$", r)]
            blocks.append(("table", rows)); continue
        if s.startswith("+++"):
            blocks.append(("split",)); i += 1; continue
        if s.startswith("### "): blocks.append(("eyebrow", s[4:]))
        elif s.startswith("## "): blocks.append(("sub", s[3:]))
        elif s.startswith("# "):
            tl = [s[2:]]
            while i + 1 < len(lines) and lines[i + 1].strip().startswith("# "):
                i += 1; tl.append(lines[i].strip()[2:])
            blocks.append(("title", tl))
        elif s.startswith("> "): blocks.append(("lede", s[2:]))
        elif s.startswith("!agent "): blocks.append(("agent", s.split()[1]))
        elif s.startswith("!img "): blocks.append(("img", s.split()[1]))
        elif s.startswith("!run "): pass
        elif s.startswith("<"):
            if 'class="uiwin"' in s: blocks.append(("uiwin",))
            elif 'class="seal' in s:
                blocks.append(("seal", re.sub(r"<[^>]+>", "", s)))
            elif 'class="src"' in s:
                blocks.append(("src", re.sub(r"<[^>]+>", "", s)))
            elif s.startswith("<li"):
                m = re.search(r'<span class="k">(.*?)</span>\s*(.*?)</li>', s)
                if m: lst.append(f"{m.group(1)} :: {m.group(2)}")
            elif "class=\"pair" in s:
                blocks.append(("pair_open",))
            elif s.startswith("</ul") : flush()
        elif s:
            m = re.match(r"^\[\d+\]\s*(.*)$", s)
            blocks.append(("para", m.group(1) if m else s))
        i += 1
    flush()
    # fecha pair: agentes seguidos viram uma fila
    out, k = [], 0
    while k < len(blocks):
        if blocks[k][0] == "pair_open":
            ids = []; k += 1
            while k < len(blocks) and blocks[k][0] == "agent":
                ids.append(blocks[k][1]); k += 1
            out.append(("lineup", {}, [" ".join(ids)]))
            continue
        out.append(blocks[k]); k += 1
    return dict(meta=meta, blocks=out, notes=notes.strip(), analogia=analogia, stem=path.stem)


# ---------------------------------------------------------------- blocos
class Renderer:
    def __init__(self, cv, meta):
        self.cv, self.meta = cv, meta

    # cada bloco devolve a altura usada
    def block(self, b, x, y, w, ymax):
        kind = b[0]
        fn = getattr(self, "b_" + kind, None)
        return fn(b, x, y, w, ymax) if fn else 0

    def render(self, blocks, x, y, w, ymax):
        for b in blocks:
            h = self.block(b, x, y, w, ymax)
            y += h + (0.18 if h else 0)
        return y

    def b_lede(self, b, x, y, w, ymax):
        h = est_h(plain(b[1]), 21, w)
        self.cv.text(x, y, w, h, [lambda p: add_runs(p, b[1], 21, C["txt"])]); return h

    b_para = b_lede

    def b_sub(self, b, x, y, w, ymax):
        self.cv.simple(x, y, w, 0.5, plain(b[1]), 20, C["dim"], MONO); return 0.5

    def b_src(self, b, x, y, w, ymax):
        self.cv.simple(x, y, w, 0.4, b[1], 12, C["dim"], MONO); return 0.4

    def b_seal(self, b, x, y, w, ymax):
        txt = b[1].upper()
        ww = min(w, 0.28 * len(txt) + 0.7)
        sh = self.cv.rect(x, y + 0.2, ww, 0.8, None, C["ok"], 2.5)
        self.cv.simple(x, y + 0.2, ww, 0.8, txt, 24, C["ok"], MONO, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        return 1.1

    def b_list(self, b, x, y, w, ymax):
        items, hero = b[1], False
        keyed = any(k for k, _ in items)
        start = y
        size = 22 if w < 5 else 20
        kw = 1.55 if keyed and w < 5 else (2.1 if keyed else 0)
        for k, v in items:
            vw = w - kw - 0.1
            h = max(0.5, est_h(plain(v), size, vw))
            if k:
                self.cv.simple(x, y + 0.06, kw, h, plain(k), 12, C["dim"], MONO, upper=True)
            self.cv.text(x + kw, y, vw, h, [lambda p, v=v: add_runs(p, v, size, C["txt"])])
            y += h
            self.cv.line(x, y, x + w, y, C["line"], 0.75)
            y += 0.08
        return y - start

    def b_table(self, b, x, y, w, ymax):
        rows = b[1]; ncol = len(rows[0]); hi = self.meta.get("highlight", "").lower()
        rh = 0.46
        gs = self.cv.s.shapes.add_table(len(rows), ncol, Inches(x), Inches(y), Inches(w), Inches(rh * len(rows)))
        tbl = gs.table
        tblPr = gs._element.graphic.graphicData.tbl.tblPr
        for a in ("firstRow", "bandRow"): tblPr.set(a, "0")
        first = 0.46 if ncol > 2 else 0.5
        tbl.columns[0].width = Inches(w * first)
        for c in range(1, ncol): tbl.columns[c].width = Inches(w * (1 - first) / (ncol - 1))
        for r, row in enumerate(rows):
            tbl.rows[r].height = Inches(rh)
            for c, val in enumerate(row):
                cell = tbl.cell(r, c)
                cell.fill.solid()
                is_hi = bool(hi) and r > 0 and rows[r][0].lower().startswith(hi)
                cell.fill.fore_color.rgb = rgb("1B1708" if is_hi else C["bg"])
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf = cell.text_frame; tf.paragraphs[0].alignment = PP_ALIGN.LEFT
                if r == 0:
                    add_runs(tf.paragraphs[0], val.upper(), 12, C["dim"], MONO)
                else:
                    add_runs(tf.paragraphs[0], val, 16, C["amber"] if is_hi else (C["fg"] if c == 0 else C["txt"]),
                             MONO if c == 0 else SANS, bold=(c == 0))
        return rh * len(rows)

    def b_flow(self, b, x, y, w, ymax):
        opts, buf = b[1], b[2]
        nodes = []
        for line in buf:
            m = re.match(r"^\[\d+\]\s*(.*)$", line); line = m.group(1) if m else line
            lab, _, sub = line.partition("|"); lab, sub = lab.strip(), sub.strip()
            icon = None
            mm = re.match(r"^@([\w-]+)\s*(.*)$", lab)
            if mm:
                if mm.group(1) == "argo":
                    icon, lab = D / "assets/argo-events/argo-icon-color.png", mm.group(2) or "Argo Events"
                else:
                    a = aid_of(mm.group(1)); icon = agent_png(a) if a else None
                    lab = mm.group(2) or (AGENTS.get(a, "") if a else "")
            nodes.append((lab, sub, icon))
        n = len(nodes)
        if n > 4 and opts.get("dir") != "col":  # linha do tempo: linhas data | evento
            rh = min(0.6, (ymax - y) / n)
            for lab, sub, _ in nodes:
                last = lab is nodes[-1][0]
                self.cv.simple(x, y, 2.6, rh, plain(lab), 16, C["amber"] if last else C["dim"], MONO, True, anchor=MSO_ANCHOR.MIDDLE)
                self.cv.simple(x + 2.7, y, w - 2.7, rh, plain(sub) if sub else "", 20, C["fg"] if last else C["txt"], anchor=MSO_ANCHOR.MIDDLE)
                y += rh
            return n * rh
        if opts.get("dir") == "col":
            gap = 0.22; nh = min(0.95, (ymax - y - gap * (n - 1)) / n)
            for k, (lab, sub, icon) in enumerate(nodes):
                last = k == n - 1
                self.cv.rect(x, y, w, nh, C["panel"], C["amber"] if last else C["line"], 1.5 if last else 1)
                tx = x + 0.2
                if icon:
                    self.cv.pic(icon, x + 0.18, y + (nh - 0.55) / 2, h=0.55); tx = x + 0.9
                self.cv.text(tx, y + 0.04, w - (tx - x) - 0.15, nh - 0.08, [
                    lambda p, lab=lab, last=last: add_runs(p, lab, 17, C["amber"] if last else C["fg"], MONO, True),
                    lambda p, sub=sub: add_runs(p, sub, 15, C["txt"])] if sub else
                    [lambda p, lab=lab: add_runs(p, lab, 17, C["fg"], MONO, True)], MSO_ANCHOR.MIDDLE)
                y += nh
                if k < n - 1:
                    self.cv.line(x + 0.4, y, x + 0.4, y + gap, C["dim"], 1.5); y += gap
            return y
        # horizontal
        gap = 0.45; nw = (w - gap * (n - 1)) / n; nh = 1.7
        for k, (lab, sub, icon) in enumerate(nodes):
            nx = x + k * (nw + gap)
            self.cv.rect(nx, y, nw, nh, C["panel"], C["line"])
            if icon: self.cv.pic(icon, nx + 0.15, y + 0.15, h=0.5)
            self.cv.text(nx + 0.12, y + (0.7 if icon else 0.1), nw - 0.24, nh - 0.8, [
                lambda p, lab=lab: add_runs(p, lab, 18, C["fg"], MONO, True),
                lambda p, sub=sub: add_runs(p, sub, 15, C["txt"])])
            if k < n - 1: self.cv.line(nx + nw + 0.05, y + nh / 2, nx + nw + gap - 0.05, y + nh / 2, C["amber"], 2)
        return nh

    def b_stack(self, b, x, y, w, ymax):
        buf = b[2]; rh = min(0.56, (ymax - y) / len(buf)); y0 = y
        for k, line in enumerate(buf):
            lab, _, sub = line.partition("|")
            last = k == len(buf) - 1
            self.cv.rect(x, y, w, rh - 0.07, C["panel"], C["amber"] if last else C["line"], 1.25)
            self.cv.simple(x + 0.2, y, w * 0.5, rh - 0.07, plain(lab.strip()), 16, C["amber"] if last else C["fg"], MONO, True, anchor=MSO_ANCHOR.MIDDLE)
            self.cv.simple(x + w * 0.5, y, w * 0.5 - 0.2, rh - 0.07, plain(sub.strip()), 14, C["txt"], align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
            y += rh
        return y - y0

    def b_tree(self, b, x, y, w, ymax):
        y0 = y
        for line in b[2]:
            ind = (len(line) - len(line.lstrip())) // 2
            lab, _, sub = line.strip().partition("|")
            self.cv.text(x + ind * 0.55, y, w - ind * 0.55, 0.5, [lambda p, lab=lab, sub=sub: (
                add_runs(p, lab.strip(), 20, C["fg"], MONO, True), add_runs(p, "   " + sub.strip(), 15, C["dim"]))])
            y += 0.55
        return y - y0

    def b_cards(self, b, x, y, w, ymax):
        cols = int(b[1].get("cols", 1)); buf = b[2]; gap = 0.25
        cw = (w - gap * (cols - 1)) / cols
        rows = math.ceil(len(buf) / cols); y0 = y; hs = []
        for k, line in enumerate(buf):
            lab, _, sub = line.partition("|")
            m = re.match(r"^\[\d+\]\s*(.*)$", lab.strip()); lab = m.group(1) if m else lab.strip()
            hs.append(max(1.1, est_h(plain(sub), 16, cw - 0.4) + 0.55))
        rh = [max(hs[r * cols:(r + 1) * cols]) for r in range(rows)]
        for k, line in enumerate(buf):
            r, c = divmod(k, cols); lab, _, sub = line.partition("|")
            m = re.match(r"^\[\d+\]\s*(.*)$", lab.strip()); lab = m.group(1) if m else lab.strip()
            cx, cy = x + c * (cw + gap), y0 + sum(rh[:r]) + r * 0.2
            self.cv.rect(cx, cy, cw, rh[r], C["panel"], C["line"])
            self.cv.text(cx + 0.2, cy + 0.12, cw - 0.4, rh[r] - 0.2, [
                lambda p, lab=lab: add_runs(p, lab, 17, C["amber"], MONO, True),
                lambda p, sub=sub: add_runs(p, sub.strip(), 16, C["txt"])])
        return sum(rh) + 0.2 * (rows - 1)

    def b_chat(self, b, x, y, w, ymax):
        y0 = y
        for line in b[2]:
            m = re.match(r"^\[\d+\]\s*(.*)$", line); line = m.group(1) if m else line
            who, _, txt = line.partition(":"); who = who.strip(); txt = txt.strip()
            a = aid_of(who); me = who.lower() in ("eu", "gabs")
            bw = w - 1.0 if not me else w * 0.8
            h = max(0.85, est_h(plain(txt), 17, bw - 0.4) + 0.4)
            bx = x + 0.8 if not me else x + w - bw
            self.cv.rect(bx, y, bw, h, "1B1708" if me else C["panel"], C["amber"] if me else C["line"])
            name = "gabs" if me else AGENTS.get(a, who)
            self.cv.text(bx + 0.18, y + 0.07, bw - 0.36, h - 0.1, [
                lambda p, name=name: add_runs(p, name.upper(), 11, C["dim"], MONO),
                lambda p, txt=txt: add_runs(p, txt, 17, C["fg"] if me else C["txt"])])
            if a and not me: self.cv.pic(agent_png(a), x, y + 0.1, h=0.62)
            y += h + 0.18
        return y - y0

    def b_big(self, b, x, y, w, ymax):
        buf = b[2]; n = len(buf)
        cols = n if n <= 3 and w > 9 else 1 if w < 6 else 2
        cw = w / cols; y0 = y
        for k, line in enumerate(buf):
            m = re.match(r"^\[\d+\]\s*(.*)$", line); line = m.group(1) if m else line
            num, _, lab = line.partition("|")
            r, c = divmod(k, cols)
            first = k == 0
            size = 40 if first else 34
            self.cv.text(x + c * cw, y0 + r * 2.1, cw - 0.2, 1.2, [lambda p, num=num, first=first, size=size: add_runs(
                p, num.strip(), size, C["amber"] if first else C["fg"], MONO, True)], MSO_ANCHOR.BOTTOM)
            self.cv.simple(x + c * cw, y0 + r * 2.1 + 1.25, cw - 0.2, 0.7, plain(lab.strip()), 18, C["txt"])
        return math.ceil(n / cols) * 2.1

    def b_lineup(self, b, x, y, w, ymax):
        ids = b[2][0].split(); n = len(ids); cell = w / n
        sz = min(1.5, cell - 0.3)
        for k, a in enumerate(ids):
            a = aid_of(a)
            if not a: continue
            cx = x + k * cell + (cell - sz) / 2
            self.cv.pic(agent_gif(a), cx, y, w=sz)
            self.cv.simple(x + k * cell, y + sz * 1.15 + 0.05, cell, 0.35, AGENTS[a], 16, C["fg"], MONO, True, PP_ALIGN.CENTER)
            self.cv.simple(x + k * cell, y + sz * 1.15 + 0.38, cell, 0.3, a, 11, C["dim"], MONO, align=PP_ALIGN.CENTER)
        return sz * 1.15 + 0.7

    def b_compare(self, b, x, y, w, ymax):
        y0 = y
        for line in b[2]:
            bad = line.startswith("!"); good = line.startswith("+")
            txt = line[2:] if (bad or good) else line
            col = C["warn"] if bad else (C["ok"] if good else C["txt"])
            h = max(0.95, est_h(txt, 22, w - 1.0, mono=True) + 0.3)
            self.cv.rect(x, y, w, h, "1B1708" if bad else "0E1A12", C["amber"] if bad else C["ok"], 1.5)
            self.cv.simple(x + 0.2, y, 0.5, h, "✗" if bad else "✓", 24, col, MONO, True, anchor=MSO_ANCHOR.MIDDLE)
            self.cv.simple(x + 0.75, y, w - 0.95, h, txt, 22, col, MONO, anchor=MSO_ANCHOR.MIDDLE)
            y += h + 0.25
        return y - y0

    def panel_text(self, x, y, w, title, lines_, ymax, size=15, fill=None):
        """lines_: lista de (texto, cor, bold) em Martian Mono"""
        h = est_h("\n".join(t for t, _, _ in lines_), size, w - 0.5, True, 1.3) + (0.4 if title else 0.15)
        h = min(h, ymax - y)
        self.cv.rect(x, y, w, h, fill or C["panel2"], C["line"])
        paras = []
        if title:
            paras.append(lambda p: add_runs(p, title.replace("_", " ").upper(), 11, C["dim"], MONO))
        for t, col, bold in lines_:
            paras.append(lambda p, t=t, col=col, bold=bold: add_runs(p, t, size, col, MONO, bold, mono_runs=False))
        self.cv.text(x + 0.2, y + 0.08, w - 0.4, h - 0.1, paras)
        return h

    def b_term(self, b, x, y, w, ymax):
        ls = []
        for l in b[2]:
            if l.startswith("$ "): ls.append((l, C["fg"], False))
            elif l.startswith("! "): ls.append((l[2:], C["bad"], False))
            elif l.startswith("+ "): ls.append((l[2:], C["ok"], False))
            else: ls.append((l, C["txt"], False))
        return self.panel_text(x, y, w, b[1].get("title", ""), ls, ymax, 16)

    def b_snip(self, b, x, y, w, ymax):
        return self.panel_text(x, y, w, b[1].get("title", ""), [(l, C["txt"], False) for l in b[2]], ymax, 16)

    def b_code(self, b, x, y, w, ymax):
        opts = b[1]; f = opts.get("file") or self.meta.get("file")
        src = (REPO / f).read_text(encoding="utf-8").splitlines()
        hl = []
        for part in filter(None, (v.strip() for v in self.meta.get("hl", "").split(","))):
            a, _, bb = part.partition("-"); hl.append((int(a), int(bb or a)))
        ranges = []
        for part in (opts.get("lines") or self.meta.get("lines") or "1-40").split(","):
            a, _, bb = part.strip().partition("-"); ranges.append((int(a), min(int(bb or a), len(src))))
        rows, prev = [], None
        for a, bb in ranges:
            if prev and a > prev + 1: rows.append(("…", None))
            for n in range(a, bb + 1): rows.append((src[n - 1], n))
            prev = bb
        title = f + "   ·   linhas " + ", ".join(f"{a}–{bb}" if a != bb else str(a) for a, bb in ranges)
        size = 15
        wrap = int((w - 0.6) / (size * 0.74 / 72))
        total = 0.5 + sum(max(1, math.ceil((len(t) + 4) / wrap)) for t, _ in rows) * size * 1.3 / 72 + 0.2
        h = min(total, ymax - y)
        self.cv.rect(x, y, w, h, C["panel2"], C["line"])
        self.cv.simple(x + 0.2, y + 0.08, w - 0.4, 0.35, title, 11, C["dim"], MONO)
        self.cv.line(x, y + 0.45, x + w, y + 0.45, C["line"], 0.75)
        paras = []
        for t, n in rows:
            on = n is not None and any(a <= n <= bb for a, bb in hl)
            lab = f"{n:>3}  " if n else "  …"
            paras.append(lambda p, t=t, n=n, on=on, lab=lab: (
                add_runs(p, lab, size, C["dim"], MONO, mono_runs=False),
                add_runs(p, t if n else "", size, C["amber"] if on else C["txt"], MONO, bold=on, mono_runs=False)))
        self.cv.text(x + 0.2, y + 0.52, w - 0.4, h - 0.55, paras)
        return h

    def b_agent(self, b, x, y, w, ymax):
        a = aid_of(b[1])
        if not a: return 0
        sz = min(w, ymax - y, 4.6)
        self.cv.pic(agent_gif(a), x + (w - sz) / 2, y, h=sz); return sz

    def b_img(self, b, x, y, w, ymax):
        p = avatar() if "avatar" in b[1] else D / b[1]
        sz = min(w, ymax - y, 4.6); self.cv.pic(p, x + (w - sz) / 2, y, w=sz); return sz

    def b_uiwin(self, b, x, y, w, ymax):
        video_box(self.cv, x, y, w, min(ymax - y, w * 9 / 16), "tour da kagent UI — a gravar (demo 2)"); return min(ymax - y, w * 9 / 16)


def video_box(cv, x, y, w, h, label):
    cv.rect(x, y, w, h, "0D0B12", C["amber"], 2.5, dash=True)
    tri = cv.s.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(x + w / 2 - 0.4), Inches(y + h * 0.22), Inches(0.8), Inches(0.7))
    tri.rotation = 90; tri.fill.solid(); tri.fill.fore_color.rgb = rgb(C["amber"]); tri.line.fill.background()
    cv.text(x + 0.3, y + h * 0.58, w - 0.6, h * 0.35, [lambda p: add_runs(p, label, 20, C["fg"], MONO, True, mono_runs=False)], align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------- slides
def base_slide(prs, idx, total, notes="", analogia=False):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(C["bg"])
    cv = Canvas(s)
    cv.simple(MX, 7.0, 6, 0.3, "gd · SRE DAY 2026", 11, C["amber"], MONO)
    cv.simple(SW - MX - 3, 7.0, 3, 0.3, f"{idx} / {total}", 11, C["dim"], MONO, align=PP_ALIGN.RIGHT)
    cv.line(MX, 6.95, SW - MX, 6.95, "211F2B", 0.75)
    if analogia:
        cv.simple(SW - MX - 3.2, 0.3, 3.2, 0.3, "analogia · gabs define", 10, C["amber"], MONO, align=PP_ALIGN.RIGHT)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s, cv


def draw_header(cv, blocks, x, y, w, size=None, center=False):
    eyebrow = next((b[1] for b in blocks if b[0] == "eyebrow"), None)
    title = next((b[1] for b in blocks if b[0] == "title"), None)
    sub = next((b[1] for b in blocks if b[0] == "sub"), None)
    al = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
    if eyebrow:
        cv.simple(x, y, w, 0.3, plain(eyebrow), 13, C["dim"], MONO, align=al, upper=True); y += 0.42
    if title:
        text = " ".join(title)
        size = size or (32 if len(plain(text)) <= 34 else 28 if len(plain(text)) <= 42 else 24)
        lines_n = est_lines(plain(text), size, w, True)
        h = lines_n * size * 1.22 / 72 + 0.1
        cv.text(x, y, w, h, [lambda p: add_runs(p, text, size, C["fg"], MONO, True, mono_runs=False)], align=al)
        y += h + 0.1
    if sub:
        cv.simple(x, y, w, 0.5, plain(sub), 20, C["dim"], align=al); y += 0.55
    return y


def render_md_slide(prs, md, idx, total):
    meta, blocks, stem = md["meta"], list(md["blocks"]), md["stem"]
    lay = meta.get("layout", "title")
    # título-afirmação
    key = stem.split("-")[0]
    if key in TITLES:
        blocks = [("title", [TITLES[key]]) if b[0] == "title" else b for b in blocks]
    notes = md["notes"]
    s, cv = base_slide(prs, idx, total, notes, md["analogia"])
    r = Renderer(cv, meta)
    ymax = 6.75
    if meta.get("agent"):
        a = aid_of(meta["agent"])
        if a: cv.pic(agent_gif(a, 240), SW - MX - 1.15, 5.6, w=1.15)
    hdr_kinds = ("eyebrow", "title", "sub")
    if lay == "cover":
        y = 1.2
        if stem.startswith("30"):
            return render_closing(prs, s, cv, md, blocks)
        y = draw_header(cv, [b for b in blocks if b[0] in hdr_kinds], MX, 1.0, SW - 2 * MX, size=40)
        r.render([b for b in blocks if b[0] not in hdr_kinds], MX, y + 0.2, SW - 2 * MX, ymax)
        return s
    if lay == "section":
        cv.rect(MX, 2.7, 1.2, 0.07, C["amber"], None, rounded=False)
        y = draw_header(cv, [b for b in blocks if b[0] in hdr_kinds], MX, 2.9, SW - 2 * MX, size=44)
        r.render([b for b in blocks if b[0] not in hdr_kinds], MX, y + 0.15, SW - 2 * MX, ymax)
        return s
    if lay == "agent":  # sprite grande à esquerda, texto no terço oposto
        left, right = split_blocks(blocks)
        a = next((b[1] for b in left if b[0] == "agent"), None)
        if aid_of(a or ""):
            sz = 4.9; cv.pic(agent_gif(aid_of(a), 360), MX + 0.6, 1.1, h=sz)
        y = draw_header(cv, [b for b in right if b[0] in hdr_kinds], 6.3, 2.0, SW - 6.3 - MX)
        r.render([b for b in right if b[0] not in hdr_kinds], 6.3, y + 0.1, SW - 6.3 - MX, ymax)
        return s
    # split / code / title
    left, right = split_blocks(blocks)
    full = SW - 2 * MX
    if right is None:
        y = draw_header(cv, [b for b in left if b[0] in hdr_kinds], MX, 0.55, full)
        r.render([b for b in left if b[0] not in hdr_kinds], MX, y + 0.15, full, ymax)
        return s
    head = []
    while left and left[0][0] in hdr_kinds:
        head.append(left.pop(0))
    y = draw_header(cv, head, MX, 0.55, full) + 0.1 if head else 0.7
    ratio = meta.get("split", "")
    fr = {"wide-l": 2 / 3, "wide-r": 1 / 3}.get(ratio, 2 / 3 if lay == "code" else 0.5)
    gap = 0.5; lw = (full - gap) * fr; rw = full - gap - lw
    r.render(left, MX, y, lw, ymax); r.render(right, MX + lw + gap, y, rw, ymax)
    return s


def split_blocks(blocks):
    if ("split",) in blocks:
        k = blocks.index(("split",)); return blocks[:k], blocks[k + 1:]
    return blocks, None


def render_closing(prs, s, cv, md, blocks):
    cv.simple(MX, 0.8, 8, 0.3, "// PRÓXIMOS PASSOS · OBRIGADO", 13, C["dim"], MONO)
    cv.text(MX, 1.3, 7.6, 2.0, [lambda p: add_runs(p, "*Obrigado*", 54, C["amber"], MONO, True, mono_runs=False)])
    cv.text(MX, 2.5, 7.4, 1.6, [lambda p: add_runs(p, TAKEAWAY, 24, C["fg"])])
    items = next((b[1] for b in blocks if b[0] == "list"), [])
    y = 3.75
    for k, v in items:
        cv.simple(MX, y + 0.05, 1.7, 0.4, plain(k or ""), 12, C["dim"], MONO, upper=True)
        cv.text(MX + 1.8, y, 6, 0.45, [lambda p, v=v: add_runs(p, v, 18, C["txt"])]); y += 0.5
    qx = SW - MX - 3.4
    cv.rect(qx - 0.15, 1.1, 3.7, 3.7, "FFFFFF", None, rounded=False)
    cv.pic(qr_png(DECK_URL), qx, 1.25, w=3.4)
    cv.simple(qx - 0.4, 4.95, 4.2, 0.4, DECK_URL.replace("https://", ""), 14, C["fg"], MONO, align=PP_ALIGN.CENTER)
    cv.simple(qx - 0.4, 5.3, 4.2, 0.35, "gdantas.com.br", 14, C["amber"], MONO, align=PP_ALIGN.CENTER)
    ids = ["bug-developer", "plantonista", "sre-observability", "sre", "sao-jeronimo"]
    for k, a in enumerate(ids):
        cv.pic(agent_gif(a), MX + k * 1.1, 5.75, w=0.95)
    return s


def prompt_slide(prs, dm, idx, total):
    s, cv = base_slide(prs, idx, total, f"Slide só com o prompt da demo {dm['n']} ({dm['name']}). Leia o prompt em voz alta; o vídeo vem no próximo slide.")
    cv.simple(MX, 0.8, 9, 0.3, f"// DEMO {dm['n']} · O PEDIDO", 13, C["dim"], MONO)
    cv.rect(MX, 1.9, 0.07, 3.0, C["amber"], None, rounded=False)
    cv.text(MX + 0.5, 1.8, SW - 2 * MX - 0.5, 3.4, [lambda p: add_runs(p, dm["prompt"], 36, C["fg"], MONO, True, mono_runs=False)], MSO_ANCHOR.MIDDLE)
    return s


def video_slide(prs, dm, idx, total):
    notes = (f"DEMO {dm['n']} · {dm['name']} — VÍDEO A GRAVAR ({dm['dur']}).\nO vídeo deve mostrar:\n- " + "\n- ".join(dm["shows"]) +
             "\nComo inserir: Inserir → Vídeo → Google Drive (ou arquivo .mp4 no Drive) e remover este placeholder.")
    s, cv = base_slide(prs, idx, total, notes)
    cv.simple(MX, 0.5, 9, 0.3, f"// DEMO {dm['n']} · VÍDEO · A GRAVAR", 13, C["amber"], MONO)
    cv.simple(MX, 0.85, SW - 2 * MX, 0.6, dm["name"], 28, C["fg"], MONO, True)
    vw = 7.6; vh = vw * 9 / 16
    video_box(cv, MX, 1.8, vw, vh, f"vídeo da demo {dm['n']} — a gravar")
    cv.simple(MX, 1.8 + vh + 0.1, vw, 0.3, f"duração alvo {dm['dur']} · 16:9 · sem áudio ou com narração curta", 12, C["dim"], MONO)
    x2 = MX + vw + 0.5; w2 = SW - MX - x2
    cv.simple(x2, 1.8, w2, 0.3, "O VÍDEO DEVE MOSTRAR", 12, C["amber"], MONO)
    y = 2.2
    for sh in dm["shows"]:
        h = est_h(sh, 17, w2 - 0.35)
        cv.simple(x2, y, 0.3, 0.4, "▸", 16, C["amber"], MONO)
        cv.text(x2 + 0.35, y, w2 - 0.35, h, [lambda p, sh=sh: add_runs(p, sh, 17, C["txt"])]); y += h + 0.12
    return s


def main():
    prs = Presentation(); prs.slide_width, prs.slide_height = Inches(SW), Inches(SH)
    mds = [parse_md(p) for p in sorted(SRC.glob("*.md")) if not p.name.startswith("_")]
    by_after = {}
    for dm in DEMOS: by_after.setdefault(dm["after"], []).append(dm)
    seq = []
    for md in mds:
        seq.append(("md", md))
        for dm in by_after.get(md["stem"].split("-")[0], []):
            if dm["prompt"]: seq.append(("prompt", dm))
            seq.append(("video", dm))
    total = len(seq)
    for i, (kind, obj) in enumerate(seq, 1):
        {"md": render_md_slide, "prompt": prompt_slide, "video": video_slide}[kind](prs, obj, i, total)
    prs.save(OUT)
    print(f"{OUT}  {total} slides, {OUT.stat().st_size // 1024} KB, {len(DEMOS)} demos")


if __name__ == "__main__":
    main()
