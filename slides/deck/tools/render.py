#!/usr/bin/env python3
"""PNG de cada slide (último passo, sem animação) + contact sheet em slides/deck/png/.
Uso: python3 slides/deck/build.py && python3 slides/deck/tools/render.py   (playwright + Pillow)
"""
import glob, os, pathlib, re, unicodedata
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

D = pathlib.Path(__file__).resolve().parent.parent
OUT = D / "png"; OUT.mkdir(exist_ok=True)
for f in OUT.glob("*.png"): f.unlink()
with sync_playwright() as p:
    exe = os.environ.get("CHROME") or next(iter(sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))), None)
    b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.goto((D / "index.html").as_uri() + "?still&clean=0"); pg.wait_for_timeout(900)
    pg.evaluate("document.fonts.ready")
    pg.evaluate("() => { const o=document.querySelector('deck-stage').shadowRoot.querySelector('.overlay'); if (o) o.style.display='none'; }")
    labels = pg.evaluate("() => [...document.querySelectorAll('deck-stage > section')].map(s => s.dataset.label)")
    report = []
    for i, lab in enumerate(labels):
        pg.evaluate(f"""() => {{ const d=document.querySelector('deck-stage'); d._go({i}, 'api');
            window.__deckSet(d.querySelectorAll(':scope > section')[{i}]); }}""")
        pg.wait_for_timeout(350)
        # overflow: algum elemento visível sai do frame 1920x1080 ou do próprio container com scroll?
        ov = pg.evaluate(f"""() => {{ const s=document.querySelectorAll('deck-stage > section')[{i}]; const R=s.getBoundingClientRect(); const k=R.width/1920; const bad=[];
            s.querySelectorAll('.frame *').forEach(e => {{ const r=e.getBoundingClientRect(); if (!r.width) return;
              if ((r.bottom-R.top)/k > 1030 || (r.right-R.left)/k > 1900) bad.push(e.className||e.tagName); }});
            s.querySelectorAll('pre.snip,.term,.bubble,.node,.card,.layer').forEach(e => {{ if (e.scrollWidth > e.clientWidth+2 || e.scrollHeight > e.clientHeight+2) bad.push('clip:'+(e.className||e.tagName)); }});
            return [...new Set(bad)].slice(0,6); }}""")
        name = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", lab.lower()).encode("ascii", "ignore").decode()).strip("-")[:40]
        pg.screenshot(path=str(OUT / f"{i+1:02d}-{name}.png"))
        if ov: report.append(f"{i+1:02d} {lab}: {ov}")
    b.close()
print("\n".join(report) or "sem overflow detectado")
files = sorted(OUT.glob("[0-9]*.png"))
cols, tw, th, gap, m, lh = 5, 560, 315, 22, 40, 34
rows = -(-len(files) // cols)
sheet = Image.new("RGB", (m*2 + cols*tw + (cols-1)*gap, m*2 + rows*(th+lh+gap)), (9, 8, 13))
d = ImageDraw.Draw(sheet)
try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 16)
except Exception: f = ImageFont.load_default()
for k, fp in enumerate(files):
    im = Image.open(fp).resize((tw, th), Image.LANCZOS)
    x = m + (k % cols) * (tw + gap); y = m + (k // cols) * (th + lh + gap)
    sheet.paste(im, (x, y)); d.rectangle((x-1, y-1, x+tw, y+th), outline=(44, 41, 54))
    d.text((x, y + th + 8), fp.stem, font=f, fill=(163, 159, 176))
sheet.save(OUT / "contact-sheet.png"); print("ok", len(files))
