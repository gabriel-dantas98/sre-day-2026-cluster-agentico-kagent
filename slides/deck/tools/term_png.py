#!/usr/bin/env python3
"""Renderiza saídas reais de terminal (capturadas no EKS em 26/11/2026) como PNG no estilo Operator.
Uso: python3 slides/deck/tools/term_png.py   → assets/argo-events/*.png (playwright)
Linhas: '$ ' prompt · '+ ' ok · '! ' destaque · resto texto. Nada aqui é segredo."""
import glob, html, os, pathlib
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).resolve().parent.parent
OUT = D / "assets/argo-events"; OUT.mkdir(parents=True, exist_ok=True)
SHOTS = {
 "01-eventbus-eventsource-sensor": ("kubectl -n argo-events get eventbus,eventsource,sensor,pods", """$ kubectl -n argo-events get eventbus,eventsource,sensor
NAME                           AGE
eventbus.argoproj.io/default   2m23s

NAME                                       AGE
eventsource.argoproj.io/configmap-alerta   109s

NAME                           AGE
sensor.argoproj.io/vigia-a2a   108s

$ kubectl -n argo-events get pods
NAME                                                 READY   STATUS
argo-events-controller-manager-865d77dbf4-xc67w      1/1     Running
configmap-alerta-eventsource-7dpvv-986fc7cf7-xg9n5   1/1     Running
eventbus-default-js-0                                3/3     Running
eventbus-default-js-1                                3/3     Running
eventbus-default-js-2                                3/3     Running
vigia-a2a-sensor-64gxg-6b4478cd8c-mb86n              1/1     Running"""),
 "02-evento-e-sensor-disparando": ("o evento: um ConfigMap com label alerta=sre-day", """$ kubectl -n demo-events create configmap regra-alterada --from-literal=nota=teste
$ kubectl -n demo-events label cm regra-alterada alerta=sre-day

# log do EventSource (resource)
12:46:29  detected create event
+ 12:46:29  Succeeded to publish an event

# log do Sensor (trigger HTTP)
12:46:29  Triggering actions after receiving dependency cm
! 12:46:29  Making a http request... http://kagent-controller.kagent.svc.cluster.local:8083/agents/kagent/plantonista
+ 12:46:35  Successfully processed trigger 'a2a-plantonista'"""),
 "03-sessao-criada-pelo-evento": ("o agente recebeu a mensagem montada pelo Sensor", """$ kagent agent session list
| ID                                   | AGENT                | STATE | CREATED              |
| 01a215ae-b66d-7893-82cb-543cf439d0b7 | kagent/plantonista   | READY | 2026-11-26T02:28:21Z |
! | 01a217e4-a150-7b87-b0ff-bd3ff2ce0b97 | kagent/plantonista   | READY | 2026-11-26T12:46:29Z |   <- criada pelo evento

$ A2A ListTasks (contextId da sessão)
history[0].role  ROLE_USER
! history[0].parts[0].text  "O ConfigMap regra-alterada mudou em demo-events. Verifique o cluster."
status.state     TASK_STATE_COMPLETED"""),
 "04-resposta-do-agente": ("a resposta do plantonista (investigou sozinho)", """$ A2A GetTask  →  status TASK_STATE_COMPLETED
+ plantonista:
O ConfigMap "regra-alterada" no namespace demo-events foi encontrado,
com um dado chamado "nota" configurado como "teste". Não há eventos
recentes registrados no namespace demo-events. Deseja que eu verifique
algo específico ou faça alguma correção relacionada a esse ConfigMap?"""),
}
CSS = """body{margin:0;background:#09080d;font-family:'Martian Mono',ui-monospace,monospace}
@font-face{font-family:'Martian Mono';src:url(%s) format('woff2');font-weight:100 800}
.w{display:inline-block;padding:36px 40px;background:#07060a;border:1px solid rgba(244,242,248,.14);border-radius:12px;min-width:1100px;max-width:1500px}
.t{font-size:15px;letter-spacing:.12em;color:#8a8597;text-transform:uppercase;margin-bottom:18px;display:flex;gap:10px;align-items:center}
.t i{width:11px;height:11px;border-radius:50%%;background:#2c2936;display:inline-block}
pre{margin:0;font-size:22px;line-height:1.55;color:#a39fb0;white-space:pre-wrap;font-family:inherit}
.p{color:#dea627}.ok{color:#7fb886}.hl{color:#e05cbf}.c{color:#8a8597}"""
def render(lines):
    out = []
    for l in lines.split("\n"):
        e = html.escape(l)
        if l.startswith("$ "): e = f'<span class="p">$</span> {e[2:]}'
        elif l.startswith("+ "): e = f'<span class="ok">{e[2:]}</span>'
        elif l.startswith("! "): e = f'<span class="hl">{e[2:]}</span>'
        elif l.startswith("#"): e = f'<span class="c">{e}</span>'
        out.append(e)
    return "\n".join(out)
font = (D / "fonts/MartianMono-100-800.woff2").as_uri()
with sync_playwright() as p:
    exe = next(iter(sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))), None)
    b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    pg = b.new_page(viewport={"width": 1700, "height": 900}, device_scale_factor=1)
    for name, (title, body) in SHOTS.items():
        pg.set_content(f'<style>{CSS % font}</style><div style="padding:30px"><div class="w" id="w"><div class="t"><i></i><i></i><i></i>&nbsp;{html.escape(title)} · sre-day-kagent</div><pre>{render(body)}</pre></div></div>')
        pg.wait_for_timeout(300)
        pg.locator("#w").screenshot(path=str(OUT / f"{name}.png"))
        print(name)
    b.close()
