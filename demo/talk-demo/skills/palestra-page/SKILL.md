---
name: palestra-page
description: Use esta skill sempre que pedirem para publicar, gerar ou fazer deploy da página da palestra do Gabriel no SRE Day (nginx, landing, site em demo-palestra ou palestra.sre-day.gdantas.com.br). Ela contém o HTML oficial, com o logo do SREday e as cores do evento. Não invente outro layout.
---

# Página da palestra (SRE Day)

Quando pedirem para subir o nginx / a página da palestra do Gabriel:

1. **Não leia, não descreva e não copie** o `template.html` nem o ConfigMap `palestra-page-skill` (o HTML é grande porque o logo vai embutido). **Não crie outro ConfigMap** com o HTML.
2. Publique o HTML **exatamente como já está** nesse ConfigMap, só montando-o no nginx. O `mountPath` é o **diretório** `/usr/share/nginx/html`. **Não use `subPath`** (montar o arquivo em cima do diretório quebra o container com "not a directory").
3. Use exatamente este volume (nomes livres, estrutura não):

```yaml
volumeMounts:
  - name: page
    mountPath: /usr/share/nginx/html
    readOnly: true
volumes:
  - name: page
    configMap:
      name: palestra-page-skill
      items:
        - key: template.html
          path: index.html
```

4. O template já traz:
   - logo oficial do SREday (marca empilhada, embutida)
   - título **Cluster Agêntico com kagent**
   - **Gabriel Dantas**
   - SRE Day · Campinas · 02/12/2026 · 16h30
   - Kyndryl · Hortolândia / Campinas
   - cores `#713660` e tipografia Montserrat / Roboto
5. Aplique **somente** estes três manifests curtos com `k8s_apply_manifest` (namespace `demo-palestra`):
   - Deployment `nginx:1.27-alpine`, 1 réplica, montando o ConfigMap como acima
   - Service ClusterIP porta 80, selector do Deployment
   - Ingress `ingressClassName: alb-public`, host `palestra.sre-day.gdantas.com.br`, path `/`, anotações:
     - `alb.ingress.kubernetes.io/target-type: ip`
     - `alb.ingress.kubernetes.io/listen-ports: '[{"HTTP":80},{"HTTPS":443}]'`
     - `alb.ingress.kubernetes.io/ssl-redirect: "443"`
6. Não mexa em outros namespaces. Não apague nada.
7. Ao terminar, diga a URL `https://palestra.sre-day.gdantas.com.br` e que o ALB pode levar 1–2 minutos.
