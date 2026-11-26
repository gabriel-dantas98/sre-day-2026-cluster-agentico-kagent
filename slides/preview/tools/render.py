# Renderiza cada slide do preview em PNG (1920x1080) + contact sheet. Uso: python3 tools/render.py
import pathlib
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
D = pathlib.Path(__file__).resolve().parent.parent
OUT = D / 'png'; OUT.mkdir(exist_ok=True)
# (índice do slide, passo, nome do arquivo)
SHOTS = [(0, 99, '01-quem-fala'), (1, 99, '02-vendors'), (2, 1, '03-conceitos'),
         (3, 5, '04a-bugadeiro-yaml'), (3, 99, '04b-bugadeiro-apply-simulado'), (4, 99, '05-vigia')]
with sync_playwright() as p:
    import glob, os
    exe = os.environ.get('CHROME') or next(iter(sorted(glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome')))), None)
    b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto((D / 'index.html').as_uri()); pg.wait_for_timeout(800)
    pg.evaluate('document.fonts.ready')
    pg.evaluate("() => { const o=document.querySelector('deck-stage').shadowRoot.querySelector('.overlay'); if (o) o.style.display='none'; }")
    for i, step, name in SHOTS:
        pg.evaluate(f'''() => {{ const d=document.querySelector('deck-stage'); d._go({i}, 'api');
            window.__deckSet(d.querySelectorAll(':scope > section')[{i}], {step}); }}''')
        pg.wait_for_timeout(600)
        pg.screenshot(path=str(OUT / f'{name}.png'))
    b.close()
files = [OUT / f'{n}.png' for _, _, n in SHOTS]
tw, th, gap, m = 760, 428, 28, 48
sheet = Image.new('RGB', (m*2 + 3*tw + 2*gap, m*2 + 2*th + gap + 2*44), (9, 8, 13))
d = ImageDraw.Draw(sheet)
try: f = ImageFont.truetype('/tmp/mb/MartianMono-100-800.ttf', 18)
except Exception: f = ImageFont.load_default()
for k, fp in enumerate(files):
    im = Image.open(fp).resize((tw, th), Image.LANCZOS)
    x = m + (k % 3) * (tw + gap); y = m + (k // 3) * (th + gap + 44)
    sheet.paste(im, (x, y)); d.rectangle((x-1, y-1, x+tw, y+th), outline=(44, 41, 54))
    d.text((x, y + th + 12), fp.stem, font=f, fill=(163, 159, 176))
sheet.save(OUT / 'contact-sheet.png'); print('ok', len(files))
