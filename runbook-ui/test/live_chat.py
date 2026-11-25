# chat A2A pela UI, agente a agente; tira screenshot do painel
import sys, os
from playwright.sync_api import sync_playwright
OUT = os.path.dirname(os.path.abspath(__file__))
agent = sys.argv[1] if len(sys.argv) > 1 else 'sre-observability'
msg = sys.argv[2] if len(sys.argv) > 2 else 'quantos nodes tem no cluster? responda em uma frase.'
tag = sys.argv[3] if len(sys.argv) > 3 else agent
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': 1440, 'height': 1000})
    pg.goto('http://127.0.0.1:4747'); pg.wait_for_selector('.cell')
    sel = '[data-cell=chat]'
    pg.locator(sel).scroll_into_view_if_needed()
    pg.click(f'{sel} .agent-chip[data-agent={agent}]'); pg.fill(f'{sel} textarea', msg); pg.click(f'{sel} .chat-form button')
    pg.wait_for_selector(f'{sel} .msg-b:not(.me) summary', timeout=200000)
    pg.click(f'{sel} .msg-b:not(.me) summary')
    print(pg.inner_text(f'{sel} .chat-log')[:1500])
    pg.locator(sel).screenshot(path=f'{OUT}/chat-{tag}.png')
    b.close()
