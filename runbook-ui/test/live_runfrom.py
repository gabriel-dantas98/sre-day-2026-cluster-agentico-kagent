# "rodar daqui" ao vivo (para na primeira falha), sessão no seletor e replay
import os
from playwright.sync_api import sync_playwright
OUT = os.path.dirname(os.path.abspath(__file__))
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': 1440, 'height': 1000})
    pg.goto('http://127.0.0.1:4747'); pg.wait_for_selector('.cell')
    pg.locator('[data-cell=nodes]').scroll_into_view_if_needed()
    pg.click('[data-cell=nodes] .ibtn:has-text("daqui")')
    pg.wait_for_selector('#runner-text:has-text("parou")', timeout=120000)
    pg.wait_for_timeout(300)
    pg.screenshot(path=f'{OUT}/run-from-here-stop-on-fail.png')
    print('runner:', pg.inner_text('#runner-text'))
    # sessão no seletor
    opts = pg.eval_on_selector_all('#session-sel option', 'o=>o.map(x=>[x.value,x.textContent])')
    print('sessions:', opts[:3])
    pg.select_option('#session-sel', opts[1][0]); pg.wait_for_timeout(1500)
    pg.locator('[data-cell=validate]').scroll_into_view_if_needed(); pg.screenshot(path=f'{OUT}/session-view.png')
    # replay
    pg.select_option('#session-sel', ''); pg.wait_for_timeout(1500)
    pg.locator('[data-cell=validate]').scroll_into_view_if_needed()
    pg.click('[data-cell=validate] .ibtn:has-text("replay")'); pg.wait_for_timeout(1200)
    print('replaying class:', pg.eval_on_selector('[data-cell=validate]', 'e=>e.className'))
    pg.locator('[data-cell=validate]').screenshot(path=f'{OUT}/replay-validate.png')
    b.close()
