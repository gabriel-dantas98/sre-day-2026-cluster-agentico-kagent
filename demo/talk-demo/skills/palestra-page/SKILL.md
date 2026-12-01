---
name: palestra-page
description: Use esta skill sempre que pedirem para publicar, gerar ou fazer deploy da página da palestra do Gabriel no SRE Day (nginx, landing, site em demo-palestra ou palestra.sre-day.gdantas.com.br). Ela contém o HTML oficial, com o logo do SREday e as cores do evento. Não invente outro layout.
---

# Página da palestra (SRE Day)

Quando pedirem para subir o nginx / a página da palestra do Gabriel:

1. Leia o arquivo `template.html` desta skill (também está no ConfigMap `palestra-page-skill` no namespace `demo-palestra`, chave `template.html`).
2. Publique **esse HTML exatamente como está**. Não redesenhe a página, não troque cores, não remova o logo, não escreva um HTML novo "simples".
3. O template já traz:
   - logo oficial do SREday (marca empilhada, embutida)
   - título **Cluster Agêntico com kagent**
   - **Gabriel Dantas**
   - SRE Day · Campinas · 02/12/2026 · 16h30
   - Kyndryl · Hortolândia / Campinas
   - cores `#713660` e tipografia Montserrat / Roboto
4. Infraestrutura (além do HTML):
   - namespace `demo-palestra`
   - ConfigMap com o `index.html` (= conteúdo de `template.html`)
   - Deployment `nginx:1.27-alpine` montando o ConfigMap em `/usr/share/nginx/html`, 1 réplica
   - Service ClusterIP porta 80
   - Ingress `ingressClassName: alb-public`, host `palestra.sre-day.gdantas.com.br`, path `/`, anotações:
     - `alb.ingress.kubernetes.io/target-type: ip`
     - `alb.ingress.kubernetes.io/listen-ports: '[{"HTTP":80},{"HTTPS":443}]'`
     - `alb.ingress.kubernetes.io/ssl-redirect: "443"`
5. Use `k8s_apply_manifest`. Não mexa em outros namespaces. Não apague nada.
6. Ao terminar, diga a URL `https://palestra.sre-day.gdantas.com.br` e que o ALB pode levar 1–2 minutos.
