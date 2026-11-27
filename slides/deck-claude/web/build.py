#!/usr/bin/env python3
"""Gera index.html (nesta pasta) a partir de slides/*.md. Só stdlib.
Variante deck-claude: Operator + padrões de organização do Gabs (ver ../PATTERNS.md).

Uso:  python3 build.py          (gera uma vez)
      python3 build.py --watch  (regera quando um .md muda)
Formato dos .md: ver README.md.
"""
import html, json, re, sys, time
from pathlib import Path

D = Path(__file__).resolve().parent
REPO = next(p for p in D.parents if (p / "eks-demo").is_dir())  # raiz do repo (arquivos reais do ::: code)
SRC = D / "slides"
AGENTS = {"bug-developer": "Bugadeiro", "plantonista": "Vigia", "sre-observability": "Grafos",
          "sre": "Helm", "sao-jeronimo": "Jerônimo"}
ALIAS = {v.lower(): k for k, v in AGENTS.items()} | {"jeronimo": "sao-jeronimo", "eu": "eu", "gabs": "eu"}
RUNBOOK = "http://127.0.0.1:4747"
# espinha: o diagrama que volta ganhando uma camada (frontmatter `spine: <chave>`)
SPINE = [("cluster", "cluster"), ("gitops", "git · Argo CD"), ("kagent", "kagent"),
         ("agentes", "agentes"), ("schedule", "Schedule"), ("eventos", "Argo Events")]
SPINE_KEYS = [k for k, _ in SPINE]
STICKERS = {"important": "Important!", "prereq": "Pre-req!"}


def spine_mini(stage):
    n = SPINE_KEYS.index(stage)
    parts = []
    for i, (_, lab) in enumerate(SPINE[:n + 1]):
        if i:
            parts.append('<i class="spc"></i>')
        parts.append(f'<span class="sp{" cur" if i == n else ""}">{esc(lab)}</span>')
    return f'<nav class="spine" aria-label="onde estamos no mapa">{"".join(parts)}</nav>'


def spine_big(stage):
    """Pilha isométrica hairline: uma placa por camada; a atual acende, as futuras ficam fantasma."""
    n = SPINE_KEYS.index(stage)
    cx, a, b, t, pitch, y0 = 140, 130, 75, 12, 100, 590
    out = ['<svg viewBox="0 0 640 680" role="img" aria-label="mapa da plataforma: ' + esc(SPINE[n][1]) + '">',
           '<defs><filter id="spg" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="9"/></filter></defs>']
    for i, (_, lab) in enumerate(SPINE):
        cy = y0 - i * pitch
        top = f"{cx},{cy - b} {cx + a},{cy} {cx},{cy + b} {cx - a},{cy}"
        lft = f"{cx - a},{cy} {cx},{cy + b} {cx},{cy + b + t} {cx - a},{cy + t}"
        rgt = f"{cx + a},{cy} {cx},{cy + b} {cx},{cy + b + t} {cx + a},{cy + t}"
        state = "cur" if i == n else ("on" if i < n else "off")
        glow = f'<polygon class="glow" points="{top}"/>' if state == "cur" else ""
        out.append(f'<g class="pl {state}">{glow}<polygon class="sl" points="{lft}"/><polygon class="sr" points="{rgt}"/>'
                   f'<polygon class="st" points="{top}"/>'
                   f'<line class="ld" x1="{cx + a + 10}" y1="{cy}" x2="{cx + a + 64}" y2="{cy}"/>'
                   f'<text x="{cx + a + 80}" y="{cy + 8}"><tspan class="ix">{i + 1:02d}</tspan> {esc(lab)}</text></g>')
    out.append("</svg>")
    return "".join(out)


def esc(s):
    return html.escape(s, quote=False)


def inline(s):
    """`code`, **forte**, *âmbar*, [texto](url), \\n -> <br>."""
    out, parts = [], re.split(r"(`[^`]+`)", s)
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append(f"<code>{esc(p[1:-1])}</code>")
            continue
        p = esc(p)
        p = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", p)
        p = re.sub(r"\*(.+?)\*", r'<span class="amber">\1</span>', p)
        p = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', p)
        p = p.replace("\\n", "<br>")
        out.append(p)
    return "".join(out)


def parse_front(text):
    meta = {}
    if text.startswith("---\n"):
        end = text.index("\n---", 4)
        for line in text[4:end].splitlines():
            if ":" in line and not line.lstrip().startswith("#"):
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[end + 4:].lstrip("\n")
    return meta, text


def agent_img(aid, cls="sprite"):
    aid = ALIAS.get(aid.lower(), aid)
    if aid not in AGENTS:
        return ""
    return (f'<picture class="{cls}"><source srcset="assets/agents/{aid}.png" media="(prefers-reduced-motion: reduce)">'
            f'<img src="assets/agents/{aid}.gif" alt="{AGENTS[aid]}"></picture>')


class Slide:
    def __init__(self, path):
        self.path = path
        raw = path.read_text(encoding="utf-8")
        self.meta, body = parse_front(raw)
        body, _, notes = body.partition("\n???")
        self.notes = notes.strip()
        self.analogia = "<!-- analogia: Gabs define -->" in body
        self.body = body.replace("<!-- analogia: Gabs define -->", "")
        self.step = 0
        self.has_qr = False
        self.spine = self.meta.get("spine", "")
        if self.spine and self.spine not in SPINE_KEYS:
            raise SystemExit(f"{path.name}: spine desconhecido '{self.spine}' (use {', '.join(SPINE_KEYS)})")
        self.anim = self.meta.get("anim", "rise")
        self.hl = []
        for part in filter(None, (x.strip() for x in self.meta.get("hl", "").split(","))):
            a, _, b = part.partition("-")
            self.hl.append((int(a), int(b or a)))

    def nxt(self, explicit=None):
        if explicit is not None:
            return int(explicit)  # passo fixo: não mexe no contador
        self.step += 1
        return self.step

    # ---- blocos ----
    def render_blocks(self, text):
        lines, i, out = text.splitlines(), 0, []
        para = []
        lst = []

        def flush_list():
            if not lst:
                return
            keyed = any(" :: " in x for x in lst)
            items = []
            for x in lst:
                m = re.match(r"^\[(\d+)\]\s*(.*)$", x)
                st = self.nxt(m.group(1) if m else None) if self.meta.get("steps") != "off" else 0
                x = m.group(2) if m else x
                attr = f' data-step="{st}" class="reveal dimmable"' if st else ""
                if " :: " in x:
                    k, v = x.split(" :: ", 1)
                    items.append(f'<li{attr}><span class="k">{inline(k)}</span><span class="v">{inline(v)}</span></li>')
                else:
                    items.append(f"<li{attr}><span class=\"v\">{inline(x)}</span></li>")
            out.append(f'<ul class="list{" keyed" if keyed else ""}">' + "".join(items) + "</ul>")
            lst.clear()

        while i < len(lines):
            ln = lines[i]
            s = ln.strip()
            if s.startswith("- "):
                lst.append(s[2:]); i += 1; continue
            flush_list()
            if s.startswith("```"):
                info = s[3:].strip().split()
                kind = info[0] if info else "code"
                opts = dict(x.split("=", 1) if "=" in x else (x, "1") for x in info[1:])
                buf = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("```"):
                    buf.append(lines[i]); i += 1
                i += 1
                out.append(self.fence(kind, opts, buf))
                continue
            if s.startswith(":::"):
                info = s[3:].strip().split()
                kind = info[0] if info else ""
                opts = dict(x.split("=", 1) if "=" in x else (x, "1") for x in info[1:])
                buf = []
                i += 1
                while i < len(lines) and lines[i].strip() != ":::":
                    buf.append(lines[i]); i += 1
                i += 1
                out.append(getattr(self, "blk_" + kind)(opts, [b for b in buf if b.strip()]))
                continue
            if s.startswith("|"):
                buf = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    buf.append(lines[i].strip()); i += 1
                out.append(self.table(buf)); continue
            if s.startswith("+++"):
                out.append("\x00SPLIT\x00"); i += 1; continue
            if s.startswith("### "):
                out.append(f'<p class="eyebrow">{inline(s[4:])}</p>')
            elif s.startswith("## "):
                out.append(f'<h2 class="sub">{inline(s[3:])}</h2>')
            elif s.startswith("# "):
                tl = [s[2:]]
                while i + 1 < len(lines) and lines[i + 1].strip().startswith("# "):
                    i += 1; tl.append(lines[i].strip()[2:])
                out.append(f'<h1 class="title">{"<br>".join(inline(t) for t in tl)}</h1>')
            elif s.startswith("> "):
                out.append(f'<p class="lede">{inline(s[2:])}</p>')
            elif s.startswith("<"):
                out.append(s)
            elif s.startswith("!agent "):
                out.append(agent_img(s.split()[1], "sprite big"))
            elif s.startswith("!img "):
                out.append(f'<img class="pic" src="{esc(s.split()[1])}" alt="">')
            elif s.startswith("!run "):
                out.append(self.run_btn(s[5:].strip()))
            elif s:
                m = re.match(r"^\[(\d+)\]\s*(.*)$", s)
                if m:
                    out.append(f'<p class="para reveal" data-step="{self.nxt(m.group(1))}">{inline(m.group(2))}</p>')
                else:
                    out.append(f'<p class="para">{inline(s)}</p>')
            i += 1
        flush_list()
        return "\n".join(out)

    def run_btn(self, cell):
        return (f'<button class="run" data-cell="{esc(cell)}" title="dispara a célula no runbook-ui (127.0.0.1:4747)">'
                f'<span>▶</span> runbook · {esc(cell)}</button>')

    def fence(self, kind, opts, buf):
        st = self.nxt(opts.get("step")) if "nostep" not in opts else 0
        attr = f' data-step="{st}"' if st else ""
        if kind == "term":
            sim = '<span class="sim">SIMULADO</span>' if "sim" in opts else ""
            title = f'<span class="ttl">{esc(opts.get("title", "").replace("_", " "))}</span>' if opts.get("title") else ""
            rows = []
            for n, b in enumerate(buf):
                if b.startswith("$ "):
                    rows.append(f'<span class="tl" style="--i:{n}"><span class="p">$</span> {esc(b[2:])}</span>')
                elif b.startswith("! "):
                    rows.append(f'<span class="tl warn" style="--i:{n}">{esc(b[2:])}</span>')
                elif b.startswith("+ "):
                    rows.append(f'<span class="tl ok" style="--i:{n}">{esc(b[2:])}</span>')
                else:
                    rows.append(f'<span class="tl" style="--i:{n}">{esc(b)}</span>')
            anim = opts.get("anim", "type")
            return f'<div class="term reveal a-{anim}"{attr}>{self.sticker(opts)}{sim}{title}{"".join(rows)}</div>'
        cls = " reveal" if st else ""
        return f'<pre class="snip{cls}"{attr}>{esc(chr(10).join(buf))}</pre>'

    def table(self, rows):
        cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows if not re.match(r"^\|[\s:|-]+\|$", r)]
        head, body = cells[0], cells[1:]
        hi = self.meta.get("highlight", "").lower()
        th = "".join(f"<th>{inline(c)}</th>" for c in head)
        trs = []
        for r in body:
            st = self.nxt()
            cls = "reveal" + (" hi" if hi and r[0].lower().startswith(hi) else "")
            tds = []
            for j, c in enumerate(r):
                k = "" if j == 0 else (" yes" if c.lower().startswith("sim") else " no" if c.lower() == "não" else "")
                tds.append(f'<td class="{k.strip()}">{inline(c)}</td>' if k else f"<td>{inline(c)}</td>")
            trs.append(f'<tr class="{cls}" data-step="{st}">' + "".join(tds) + "</tr>")
        return f'<table class="vt"><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table>'

    # ::: flow  -> nós em linha ligados por conectores que se desenham
    def blk_flow(self, opts, buf):
        nodes = []
        for n, b in enumerate(buf):
            m = re.match(r"^\[(\d+)\]\s*(.*)$", b.strip())
            st = self.nxt(m.group(1) if m else None)
            b = m.group(2) if m else b.strip()
            lab, _, sub = b.partition("|")
            ag = ""
            mm = re.match(r"^@([\w-]+)\s*(.*)$", lab.strip())
            if mm:
                if mm.group(1) == "argo":
                    ag = '<img class="argo-mark" src="assets/argo-events/argo-icon-color.svg" alt="Argo">'
                    lab = mm.group(2) or "Argo Events"
                else:
                    ag = agent_img(mm.group(1), "mini"); lab = mm.group(2) or AGENTS.get(ALIAS.get(mm.group(1).lower(), mm.group(1)), "")
            if n:
                nodes.append(f'<div class="edge reveal" data-step="{st}"><i></i></div>')
            nodes.append(f'<div class="node reveal" data-step="{st}">{ag}<b>{inline(lab.strip())}</b>'
                         + (f"<span>{inline(sub.strip())}</span>" if sub else "") + "</div>")
        d = "col" if opts.get("dir") == "col" else "row"
        d += (" sm" if "sm" in opts else "") + (" lg" if "lg" in opts else "")
        return f'<div class="flow {d} a-{opts.get("anim", "draw")}">' + "".join(nodes) + "</div>"

    # ::: stack -> camadas que pousam uma a uma
    def blk_stack(self, opts, buf):
        items = []
        for b in buf:
            m = re.match(r"^\[(\d+)\]\s*(.*)$", b.strip())
            st = self.nxt(m.group(1) if m else None)
            b = m.group(2) if m else b.strip()
            ind = (len(b) - len(b.lstrip())) // 2
            lab, _, sub = b.strip().partition("|")
            items.append(f'<div class="layer reveal" data-step="{st}" style="--d:{ind}"><b>{inline(lab.strip())}</b>'
                         + (f"<span>{inline(sub.strip())}</span>" if sub else "") + "</div>")
        return f'<div class="stack a-{opts.get("anim", "land")}">' + "".join(items) + "</div>"

    # ::: tree -> indentação = nível; cada linha um passo (ou [n])
    def blk_tree(self, opts, buf):
        items = []
        for raw in buf:
            ind = (len(raw) - len(raw.lstrip())) // 2
            b = raw.strip()
            m = re.match(r"^\[(\d+)\]\s*(.*)$", b)
            st = self.nxt(m.group(1) if m else None)
            b = m.group(2) if m else b
            lab, _, sub = b.partition("|")
            items.append(f'<div class="tn reveal" data-step="{st}" style="--d:{ind}"><b>{inline(lab.strip())}</b>'
                         + (f"<span>{inline(sub.strip())}</span>" if sub else "") + "</div>")
        return '<div class="tree a-draw">' + "".join(items) + "</div>"

    # ::: cards -> TÍTULO | texto
    def blk_cards(self, opts, buf):
        items = []
        for b in buf:
            m = re.match(r"^\[(\d+)\]\s*(.*)$", b.strip())
            st = self.nxt(m.group(1) if m else None)
            b = m.group(2) if m else b.strip()
            t, _, x = b.partition("|")
            items.append(f'<div class="card reveal" data-step="{st}"><b>{inline(t.strip())}</b><span>{inline(x.strip())}</span></div>')
        return f'<div class="cards n{opts.get("cols", len(items))}">' + "".join(items) + "</div>"

    # ::: chat -> quem: texto
    def blk_chat(self, opts, buf):
        items = []
        for b in buf:
            m = re.match(r"^\[(\d+)\]\s*(.*)$", b.strip())
            st = self.nxt(m.group(1) if m else None)
            b = m.group(2) if m else b.strip()
            who, _, txt = b.partition(":")
            w = ALIAS.get(who.strip().lower(), who.strip())
            me = w == "eu"
            av = "" if me else agent_img(w, "av")
            name = "gabs" if me else AGENTS.get(w, who.strip())
            items.append(f'<div class="msg reveal {"me" if me else "bot"}" data-step="{st}">{av}<div class="bubble">'
                         f'<em>{esc(name)}</em>{inline(txt.strip())}</div></div>')
        return '<div class="chat">' + "".join(items) + "</div>"

    # ::: lineup -> fila de agentes animados
    def blk_lineup(self, opts, buf):
        ids = " ".join(buf).split()
        cells = "".join(f'<figure>{agent_img(a, "lu")}<figcaption>{esc(AGENTS[ALIAS.get(a.lower(), a)])}'
                        f'<small>{esc(ALIAS.get(a.lower(), a))}</small></figcaption></figure>' for a in ids)
        return f'<div class="lineup">{cells}</div>'

    # ::: big -> número gigante com contagem
    def blk_big(self, opts, buf):
        items = []
        for b in buf:
            m = re.match(r"^\[(\d+)\]\s*(.*)$", b.strip())
            st = self.nxt(m.group(1) if m else None)
            b = m.group(2) if m else b.strip()
            n, _, lab = b.partition("|")
            num = re.sub(r"(\d+(?:[.,]\d+)?)", r'<span data-count="\1">\1</span>', esc(n.strip()), count=1)
            items.append(f'<div class="bn reveal" data-step="{st}"><b>{num}</b><span>{inline(lab.strip())}</span></div>')
        return f'<div class="bigs {opts.get("size", "")}">' + "".join(items) + "</div>"

    # ::: code -> arquivo real do repo (file=, lines=a-b); hl do frontmatter acende por passo
    def sticker(self, opts):
        k = opts.get("sticker")
        return f'<span class="stk {k}">{STICKERS[k]}</span>' if k in STICKERS else ""

    # ::: callout important|prereq [step=n]  -> adesivo + frase curta (Important! / Pre-req!)
    def blk_callout(self, opts, buf):
        kind = next((k for k in STICKERS if k in opts), "important")
        st = self.nxt(opts.get("step"))
        attr = f' data-step="{st}"' if st else ""
        return (f'<aside class="callout {kind}{" reveal" if st else ""}"{attr}><span class="stk {kind}">{STICKERS[kind]}</span>'
                f'<p>{inline(" ".join(buf))}</p></aside>')

    # ::: video [step=n] [src=x.mp4 | img=x.png]  -> linha 1 = legenda, linha 2 (opcional) = endereço na barra
    # Sem src/img vira placeholder (a talk usa vídeo gravado, não ▶ ao vivo).
    def blk_video(self, opts, buf):
        st = self.nxt(opts.get("step")) if "step" in opts else 0
        attr = f' data-step="{st}"' if st else ""
        cap = inline(buf[0]) if buf else ""
        addr = esc(buf[1]) if len(buf) > 1 else ""
        if opts.get("src"):
            inner = f'<video src="{esc(opts["src"])}" controls muted playsinline preload="metadata"></video>'
        elif opts.get("img"):
            inner = f'<img src="{esc(opts["img"])}" alt="">'
        else:
            inner = '<span class="vbadge">VÍDEO GRAVADO</span><span class="play" aria-hidden="true"></span>'
        bar = f'<div class="vbar"><i></i><i></i><i></i><span>{addr}</span></div>' if addr else ""
        return (f'<figure class="vframe{" reveal" if st else ""}"{attr}><div class="vscreen">{bar}{inner}</div>'
                f'<figcaption>{cap}</figcaption></figure>')

    # ::: qr  -> QR grande; linha: rótulo | url
    def blk_qr(self, opts, buf):
        self.has_qr = True
        lab, _, url = (buf[0] if buf else "").partition("|")
        return (f'<figure class="qr"><img src="assets/qr-deck.svg" alt="QR code: {esc(url.strip())}">'
                f'<figcaption><b>{inline(lab.strip())}</b><span>{esc(url.strip())}</span></figcaption></figure>')

    def blk_compare(self, opts, buf):
        rows = []
        for b in buf:
            raw = b.strip()
            if raw.startswith("! "):
                rows.append(f'<div class="row bad reveal" data-step="{self.nxt()}"><span class="mark">✗</span><code>{esc(raw[2:])}</code></div>')
            elif raw.startswith("+ "):
                rows.append(f'<div class="row good reveal" data-step="{self.nxt()}"><span class="mark">✓</span><code>{esc(raw[2:])}</code></div>')
            else:
                rows.append(f'<div class="row reveal" data-step="{self.nxt()}"><code>{esc(raw)}</code></div>')
        return '<div class="compare">' + "".join(rows) + "</div>"

    def blk_code(self, opts, buf):
        f = opts.get("file") or self.meta.get("file")
        src = (REPO / f).read_text(encoding="utf-8").splitlines()
        ranges = []
        for part in (opts.get("lines") or self.meta.get("lines") or "1-40").split(","):
            a, _, b = part.strip().partition("-")
            ranges.append((int(a), min(int(b or a), len(src))))
        rows, shown = [], []
        for i, (a, b) in enumerate(ranges):
            if i and a > ranges[i - 1][1] + 1:
                rows.append('<span class="ln gap"><i>…</i></span>')
            for n in range(a, b + 1):
                line = src[n - 1]
                shown.append(n)
                steps = [k + 1 for k, (x, y) in enumerate(self.hl) if x <= n <= y]
                m = re.match(r"^(\s*)(#.*)$", line)
                if m:
                    body = f'{m.group(1)}<span class="c">{esc(m.group(2))}</span>'
                else:
                    mm = re.match(r"^(\s*-?\s*)([\w.\-/]+:)(.*)$", line)
                    body = (f'{esc(mm.group(1))}<span class="k">{esc(mm.group(2))}</span><span class="v">{esc(mm.group(3))}</span>'
                            if mm else f'<span class="v">{esc(line)}</span>')
                hl = f' data-hl="{" ".join(map(str, steps))}"' if steps else ""
                rows.append(f'<span class="ln"{hl}><i>{n}</i>{body}</span>')
        span = ", ".join(f"{a}–{b}" if a != b else str(a) for a, b in ranges)
        return (f'<div class="file">{self.sticker(opts)}<div class="fname"><span class="path">{esc(f)}</span><span class="rng">linhas {span}</span></div>'
                f'<pre class="code">{"".join(rows)}</pre></div>')

    def render(self, idx, total):
        lay = self.meta.get("layout", "title")
        body = self.render_blocks(self.body)
        if "\x00SPLIT\x00" in body:
            l, r = body.split("\x00SPLIT\x00", 1)
            ratio = self.meta.get("split", "")
            head = []
            m = re.match(r'^\s*((?:<p class="eyebrow">.*?</p>|<h1 class="title[^"]*">.*?</h1>|<h2 class="sub">.*?</h2>)\s*)+', l, re.S)
            if m:
                head, l = m.group(0), l[m.end():]
            body = (f'<header class="hd">{"".join(head)}</header>' if head else "") + \
                f'<div class="split {ratio}"><div class="col-l">{l}</div><div class="col-r">{r}</div></div>'
        big = ""
        if self.spine and lay == "section":
            body += f'<div class="spine-big">{spine_big(self.spine)}</div>'
            big = " has-spine"
        mini = spine_mini(self.spine) if self.spine and lay != "section" else ""
        label = self.meta.get("label") or self.path.stem
        tag = '<span class="analogia" title="analogia: Gabs define">analogia · gabs define</span>' if self.analogia else ""
        foot = f'<div class="foot"><span>gd · <b>sre day 2026</b></span>{mini}<span>{idx + 1} / {total}</span></div>'
        runs = "".join(self.run_btn(c.strip()) for c in self.meta.get("run", "").split(",") if c.strip())
        runs = f'<div class="runs">{runs}</div>' if runs else ""
        ag = self.meta.get("agent")
        bot = f'<aside class="speaker-bot">{agent_img(ag, "corner")}</aside>' if ag else ""
        return (f'<section data-label="{esc(label)}" class="l-{lay}{big}{" has-qr" if self.has_qr else ""} anim-{self.anim}">\n'
                f'<div class="frame">{body}{bot}</div>{tag}{runs}{foot}\n</section>')


def build():
    files = sorted(p for p in SRC.glob("*.md") if not p.name.startswith("_"))
    slides = [Slide(p) for p in files]
    total = len(slides)
    secs = "\n\n".join(s.render(i, total) for i, s in enumerate(slides))
    notes = [s.notes for s in slides]
    tpl = (D / "template.html").read_text(encoding="utf-8")
    out = (tpl.replace("<!--SLIDES-->", secs)
              .replace("/*NOTES*/[]", json.dumps(notes, ensure_ascii=False).replace("</", "<\\/")))
    (D / "index.html").write_text(out, encoding="utf-8")
    print(f"index.html: {total} slides")


if __name__ == "__main__":
    build()
    if "--watch" in sys.argv:
        seen = {}
        while True:
            time.sleep(0.7)
            cur = {p: p.stat().st_mtime for p in list(SRC.glob("*.md")) + [D / "template.html"]}
            if seen and cur != seen:
                try:
                    build()
                except Exception as e:  # mantém o watch vivo
                    print("erro:", e)
            seen = cur
