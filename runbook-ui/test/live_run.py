# roda as células read-only/idempotentes pela UI (Chromium headless) e tira screenshots
import json, sys, time, glob, os
from playwright.sync_api import sync_playwright
OUT = os.path.dirname(os.path.abspath(__file__))
URL = 'http://127.0.0.1:4747'
CELLS = sys.argv[1].split(',') if len(sys.argv) > 1 else None
results = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': 1440, 'height': 1000})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_selector('.cell'); pg.wait_for_timeout(600)
    live = pg.eval_on_selector_all('.cell', "els => els.map(e => e.dataset.cell)")
    defs = pg.evaluate("fetch('/api/runbook').then(r=>r.json()).then(d=>d.sections.flatMap(s=>s.cells.map(c=>({id:c.id,live:!!c.live,danger:c.danger||null,type:c.type,section:s.id}))))")
    todo = [d['id'] for d in defs if d['live'] and not d['danger']] if not CELLS else CELLS
    for cid in todo:
        sel = f'[data-cell={cid}]'
        pg.locator(sel).scroll_into_view_if_needed()
        t0 = time.time()
        pg.evaluate("s => document.querySelectorAll(s + ' .out-foot').forEach(e => e.remove())", sel)
        pg.click(f'{sel} .ibtn.run')
        pg.wait_for_selector(f'{sel} .out-foot', timeout=600000)
        st = pg.inner_text(f'{sel} .st-chip'); meta = pg.inner_text(f'{sel} .cell-meta')
        results[cid] = {'status': st, 'meta': meta, 'secs': round(time.time() - t0, 1)}
        print(cid, st, meta, flush=True)
        pg.locator(sel).screenshot(path=f'{OUT}/cell-{cid}.png')
    json.dump(results, open(f'{OUT}/live-results.json', 'w'), indent=1, ensure_ascii=False)
    pg.reload(); pg.wait_for_selector('.cell'); pg.wait_for_timeout(2500)
    for sec in ['s0','s1','s2','s3','s4','s5','s6','s7','s8']:
        pg.locator(f'#{sec}').screenshot(path=f'{OUT}/section-{sec}.png')
    pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
    pg.screenshot(path=f'{OUT}/00-overview-top.png')
    print('page errors', errs)
    b.close()
