# Logos para o deck

Marcas oficiais das ferramentas da talk SRE Day, em `cncf/` (plataforma / landscape) e `ai/`.
Cada SVG vem com um PNG irmão de ~512 px (lado maior), gerado com `rsvg-convert`. O ExternalDNS é a exceção: só existe PNG oficial.

Use para identificar as ferramentas nos slides. Não redesenhe, não recorte, não recolorize e não dê a entender endosso, parceria ou certificação.

## O que entra

**CNCF artwork** ([cncf/artwork](https://github.com/cncf/artwork)): CNCF, Kubernetes, kagent, Argo (marca única para Argo CD e Argo Events), Prometheus, Helm, OpenTelemetry, cert-manager, External Secrets.

**Oficiais, mas não são projetos com pasta no cncf/artwork** (estão em `cncf/` porque fazem parte da plataforma da talk / landscape):

- Grafana — assets do repositório oficial [grafana/grafana](https://github.com/grafana/grafana/tree/main/public/img)
- Langfuse — [kit de marca](https://langfuse.com/brand) (o wordmark oficial atual é “Langfuse by ClickHouse”)
- Karpenter — logo do site do projeto em [aws/karpenter-provider-aws](https://github.com/aws/karpenter-provider-aws/blob/main/website/assets/icons/logo.svg) (EKS Auto Mode usa NodePools no estilo Karpenter)
- ExternalDNS — PNG do repositório [kubernetes-sigs/external-dns](https://github.com/kubernetes-sigs/external-dns/blob/master/docs/img/external-dns.png), redimensionado para ~512 px

**IA:** OpenAI, Claude / Anthropic, Cursor — kits oficiais de marca. Ver lacunas abaixo.

## Lacunas

- **OpenAI Codex:** o kit oficial da OpenAI ([openai-logos.zip](https://cdn.openai.com/brand/openai-logos.zip), guidelines em [openai.com/brand](https://openai.com/brand/)) não tem um logo distinto de Codex. Para identificar o Codex, use o Blossom ou o wordmark da OpenAI. Não inventamos marca.
- **ExternalDNS:** não há SVG oficial no repo do projeto nem em `cncf/landscape` `hosted_logos`. Só o PNG oficial.
- **Karpenter:** só um SVG oficial (não há variante branca no artwork do projeto).
- **Helm “horizontal” e cert-manager “stacked”:** no cncf/artwork esses arquivos são idênticos ao ícone; não copiamos o duplicado.
- **ingress-nginx:** não incluído. O cluster da talk usa IngressClass ALB, não ingress-nginx.

## Uso e marca

Todas as marcas pertencem aos respectivos donos. Este diretório só reproduz o artwork oficial, sem alteração de desenho, para uso identificatório no deck.

- CNCF / projetos CNCF: [CNCF Brand Guidelines](https://github.com/cncf/artwork) e [política de marcas da Linux Foundation](https://www.linuxfoundation.org/trademark-usage). Não usar marcas “Certified Kubernetes” fora do programa.
- Grafana Labs: [Trademark Usage Policy](https://grafana.com/trademark-policy/).
- Langfuse: termos em [langfuse.com/brand](https://langfuse.com/brand).
- OpenAI: [openai.com/brand](https://openai.com/brand/) — o Blossom não substitui o wordmark como marca principal.
- Anthropic / Claude: [press kit](https://www.anthropic.com/press-kit). Não misturar as marcas Anthropic e Claude num lockup.
- Cursor: [cursor.com/brand](https://cursor.com/brand). Referir como “Cursor”, não “Cursor AI”.
- Karpenter e ExternalDNS: artwork dos repositórios oficiais dos projetos; marcas dos respectivos projetos.

## Inventário

| arquivo | ferramenta | fonte | variante |
|---|---|---|---|
| `cncf/cncf-icon-color.svg` (+ `.png`) | CNCF | https://raw.githubusercontent.com/cncf/artwork/main/other/cncf/icon/color/cncf-icon-color.svg | icon color |
| `cncf/cncf-icon-white.svg` (+ `.png`) | CNCF | https://raw.githubusercontent.com/cncf/artwork/main/other/cncf/icon/white/cncf-icon-white.svg | icon white |
| `cncf/cncf-horizontal-color.svg` (+ `.png`) | CNCF | https://raw.githubusercontent.com/cncf/artwork/main/other/cncf/horizontal/color/cncf-color.svg | horizontal color (upstream: cncf-color.svg) |
| `cncf/cncf-horizontal-white.svg` (+ `.png`) | CNCF | https://raw.githubusercontent.com/cncf/artwork/main/other/cncf/horizontal/white/cncf-white.svg | horizontal white (upstream: cncf-white.svg) |
| `cncf/kubernetes-icon-color.svg` (+ `.png`) | Kubernetes | https://raw.githubusercontent.com/cncf/artwork/main/projects/kubernetes/icon/color/kubernetes-icon-color.svg | icon color |
| `cncf/kubernetes-icon-white.svg` (+ `.png`) | Kubernetes | https://raw.githubusercontent.com/cncf/artwork/main/projects/kubernetes/icon/white/kubernetes-icon-white.svg | icon white |
| `cncf/kubernetes-horizontal-color.svg` (+ `.png`) | Kubernetes | https://raw.githubusercontent.com/cncf/artwork/main/projects/kubernetes/horizontal/color/kubernetes-horizontal-color.svg | horizontal color |
| `cncf/kubernetes-horizontal-white.svg` (+ `.png`) | Kubernetes | https://raw.githubusercontent.com/cncf/artwork/main/projects/kubernetes/horizontal/white/kubernetes-horizontal-white.svg | horizontal white |
| `cncf/kagent-icon-color.svg` (+ `.png`) | kagent | https://raw.githubusercontent.com/cncf/artwork/main/projects/kagent/icon/color/kagent-icon-color.svg | icon color |
| `cncf/kagent-icon-white.svg` (+ `.png`) | kagent | https://raw.githubusercontent.com/cncf/artwork/main/projects/kagent/icon/white/kagent-icon-white.svg | icon white |
| `cncf/kagent-horizontal-color.svg` (+ `.png`) | kagent | https://raw.githubusercontent.com/cncf/artwork/main/projects/kagent/horizontal/color/kagent-horizontal-color.svg | horizontal color |
| `cncf/kagent-horizontal-white.svg` (+ `.png`) | kagent | https://raw.githubusercontent.com/cncf/artwork/main/projects/kagent/horizontal/white/kagent-horizontal-white.svg | horizontal white |
| `cncf/argo-icon-color.svg` (+ `.png`) | Argo (Argo CD / Argo Events) | https://raw.githubusercontent.com/cncf/artwork/main/projects/argo/icon/color/argo-icon-color.svg | icon color |
| `cncf/argo-icon-white.svg` (+ `.png`) | Argo (Argo CD / Argo Events) | https://raw.githubusercontent.com/cncf/artwork/main/projects/argo/icon/white/argo-icon-white.svg | icon white |
| `cncf/argo-horizontal-color.svg` (+ `.png`) | Argo (Argo CD / Argo Events) | https://raw.githubusercontent.com/cncf/artwork/main/projects/argo/horizontal/color/argo-horizontal-color.svg | horizontal color |
| `cncf/argo-horizontal-white.svg` (+ `.png`) | Argo (Argo CD / Argo Events) | https://raw.githubusercontent.com/cncf/artwork/main/projects/argo/horizontal/white/argo-horizontal-white.svg | horizontal white |
| `cncf/prometheus-icon-color.svg` (+ `.png`) | Prometheus | https://raw.githubusercontent.com/cncf/artwork/main/projects/prometheus/icon/color/prometheus-icon-color.svg | icon color |
| `cncf/prometheus-icon-white.svg` (+ `.png`) | Prometheus | https://raw.githubusercontent.com/cncf/artwork/main/projects/prometheus/icon/white/prometheus-icon-white.svg | icon white |
| `cncf/prometheus-horizontal-color.svg` (+ `.png`) | Prometheus | https://raw.githubusercontent.com/cncf/artwork/main/projects/prometheus/horizontal/color/prometheus-horizontal-color.svg | horizontal color |
| `cncf/prometheus-horizontal-white.svg` (+ `.png`) | Prometheus | https://raw.githubusercontent.com/cncf/artwork/main/projects/prometheus/horizontal/white/prometheus-horizontal-white.svg | horizontal white |
| `cncf/helm-icon-color.svg` (+ `.png`) | Helm | https://raw.githubusercontent.com/cncf/artwork/main/projects/helm/icon/color/helm-icon-color.svg | icon color |
| `cncf/helm-icon-white.svg` (+ `.png`) | Helm | https://raw.githubusercontent.com/cncf/artwork/main/projects/helm/icon/white/helm-icon-white.svg | icon white |
| `cncf/opentelemetry-icon-color.svg` (+ `.png`) | OpenTelemetry | https://raw.githubusercontent.com/cncf/artwork/main/projects/opentelemetry/icon/color/opentelemetry-icon-color.svg | icon color |
| `cncf/opentelemetry-icon-white.svg` (+ `.png`) | OpenTelemetry | https://raw.githubusercontent.com/cncf/artwork/main/projects/opentelemetry/icon/white/opentelemetry-icon-white.svg | icon white |
| `cncf/opentelemetry-horizontal-color.svg` (+ `.png`) | OpenTelemetry | https://raw.githubusercontent.com/cncf/artwork/main/projects/opentelemetry/horizontal/color/opentelemetry-horizontal-color.svg | horizontal color |
| `cncf/opentelemetry-horizontal-white.svg` (+ `.png`) | OpenTelemetry | https://raw.githubusercontent.com/cncf/artwork/main/projects/opentelemetry/horizontal/white/opentelemetry-horizontal-white.svg | horizontal white |
| `cncf/cert-manager-icon-color.svg` (+ `.png`) | cert-manager | https://raw.githubusercontent.com/cncf/artwork/main/projects/cert-manager/icon/color/cert-manager-icon-color.svg | icon color |
| `cncf/cert-manager-icon-white.svg` (+ `.png`) | cert-manager | https://raw.githubusercontent.com/cncf/artwork/main/projects/cert-manager/icon/white/cert-manager-icon-white.svg | icon white |
| `cncf/external-secrets-icon-color.svg` (+ `.png`) | External Secrets | https://raw.githubusercontent.com/cncf/artwork/main/projects/external-secrets-operator/icon/color/eso-icon-color.svg | icon color (upstream: eso-icon-color.svg) |
| `cncf/external-secrets-icon-white.svg` (+ `.png`) | External Secrets | https://raw.githubusercontent.com/cncf/artwork/main/projects/external-secrets-operator/icon/white/eso-icon-white.svg | icon white (upstream: eso-icon-white.svg) |
| `cncf/external-secrets-horizontal-color.svg` (+ `.png`) | External Secrets | https://raw.githubusercontent.com/cncf/artwork/main/projects/external-secrets-operator/horizontal/color/eso-horizontal-color.svg | horizontal color (upstream: eso-horizontal-color.svg) |
| `cncf/external-secrets-horizontal-white.svg` (+ `.png`) | External Secrets | https://raw.githubusercontent.com/cncf/artwork/main/projects/external-secrets-operator/horizontal/white/eso-horizontal-white.svg | horizontal white (upstream: eso-horizontal-white.svg) |
| `cncf/grafana-icon-color.svg` (+ `.png`) | Grafana | https://raw.githubusercontent.com/grafana/grafana/main/public/img/grafana_icon.svg | icon color (upstream: grafana_icon.svg) |
| `cncf/grafana-icon-white.svg` (+ `.png`) | Grafana | https://raw.githubusercontent.com/grafana/grafana/main/public/img/grafana_mask_icon_white.svg | icon white / mask (upstream: grafana_mask_icon_white.svg) |
| `cncf/grafana-wordmark-dark.svg` (+ `.png`) | Grafana | https://raw.githubusercontent.com/grafana/grafana/main/public/img/grafana_text_logo-dark.svg | wordmark dark-on-light (upstream: grafana_text_logo-dark.svg) |
| `cncf/grafana-wordmark-light.svg` (+ `.png`) | Grafana | https://raw.githubusercontent.com/grafana/grafana/main/public/img/grafana_text_logo-light.svg | wordmark light-on-dark (upstream: grafana_text_logo-light.svg) |
| `cncf/langfuse-icon-color.svg` (+ `.png`) | Langfuse | https://langfuse.com/brand-assets.zip (brand-assets/icon/color/langfuse-icon.svg) | icon color |
| `cncf/langfuse-icon-white.svg` (+ `.png`) | Langfuse | https://langfuse.com/brand-assets.zip (brand-assets/icon/monochrome/langfuse-icon-monochrome-white.svg) | icon monochrome white |
| `cncf/langfuse-wordmark-light.svg` (+ `.png`) | Langfuse | https://langfuse.com/brand-assets.zip (brand-assets/wordmark/light/langfuse-by-clickhouse.svg) | wordmark light (oficial atual: Langfuse by ClickHouse) |
| `cncf/langfuse-wordmark-dark.svg` (+ `.png`) | Langfuse | https://langfuse.com/brand-assets.zip (brand-assets/wordmark/dark/langfuse-by-clickhouse-white.svg) | wordmark white / dark bg (oficial atual: Langfuse by ClickHouse) |
| `cncf/karpenter-icon-color.svg` (+ `.png`) | Karpenter | https://raw.githubusercontent.com/aws/karpenter-provider-aws/main/website/assets/icons/logo.svg | icon color (logo oficial do site do projeto; não há no cncf/artwork) |
| `cncf/external-dns-icon-color.png` | ExternalDNS | https://raw.githubusercontent.com/kubernetes-sigs/external-dns/master/docs/img/external-dns.png | icon color · PNG ~512px (redimensionado do PNG oficial 1586×1587; não há SVG oficial) |
| `ai/openai-blossom-black.svg` (+ `.png`) | OpenAI | https://cdn.openai.com/brand/openai-logos.zip (OpenAI-logos/SVGs/OAI_OpenAI-Blossom_Black.svg) | Blossom black (para fundo claro) |
| `ai/openai-blossom-white.svg` (+ `.png`) | OpenAI | https://cdn.openai.com/brand/openai-logos.zip (OpenAI-logos/SVGs/OAI_OpenAI-Blossom_White.svg) | Blossom white (para fundo escuro) |
| `ai/openai-wordmark-black.svg` (+ `.png`) | OpenAI | https://cdn.openai.com/brand/openai-logos.zip (OpenAI-logos/SVGs/OAI_OpenAI_Wordmark_Black.svg) | wordmark black (para fundo claro) |
| `ai/openai-wordmark-white.svg` (+ `.png`) | OpenAI | https://cdn.openai.com/brand/openai-logos.zip (OpenAI-logos/SVGs/OAI_OpenAI_Wordmark_White.svg) | wordmark white (para fundo escuro) |
| `ai/claude-logo-slate.svg` (+ `.png`) | Claude / Anthropic | https://www.anthropic.com/press-kit (Anthropic media resources/Anthropic logos/Claude logos/1 Claude logo/SVG/Claude logo - Slate.svg) | Claude wordmark Slate (fundo claro) |
| `ai/claude-logo-ivory.svg` (+ `.png`) | Claude / Anthropic | https://www.anthropic.com/press-kit (Anthropic media resources/Anthropic logos/Claude logos/1 Claude logo/SVG/Claude logo - Ivory.svg) | Claude wordmark Ivory (fundo escuro) |
| `ai/claude-spark-clay.svg` (+ `.png`) | Claude / Anthropic | https://www.anthropic.com/press-kit (Anthropic media resources/Anthropic logos/Claude logos/3 Claude Spark/SVG/Claude Spark - Clay.svg) | Claude Spark Clay (símbolo do produto) |
| `ai/claude-icon-square.svg` (+ `.png`) | Claude / Anthropic | https://www.anthropic.com/press-kit (Anthropic media resources/Anthropic logos/Claude logos/4 Claude icon/SVG/ClaudeIcon-Square.svg) | Claude icon square |
| `ai/anthropic-logo-slate.svg` (+ `.png`) | Claude / Anthropic | https://www.anthropic.com/press-kit (Anthropic media resources/Anthropic logos/Anthropic logos/1 Anthropic logo/SVG/Anthropic logo - Slate.svg) | Anthropic wordmark Slate (fundo claro) |
| `ai/anthropic-logo-ivory.svg` (+ `.png`) | Claude / Anthropic | https://www.anthropic.com/press-kit (Anthropic media resources/Anthropic logos/Anthropic logos/1 Anthropic logo/SVG/Anthropic logo - Ivory.svg) | Anthropic wordmark Ivory (fundo escuro) |
| `ai/anthropic-symbol-slate.svg` (+ `.png`) | Claude / Anthropic | https://www.anthropic.com/press-kit (Anthropic media resources/Anthropic logos/Anthropic logos/2 Anthropic symbol/SVG/Anthropic symbol - Slate.svg) | Anthropic symbol A\ Slate |
| `ai/anthropic-symbol-ivory.svg` (+ `.png`) | Claude / Anthropic | https://www.anthropic.com/press-kit (Anthropic media resources/Anthropic logos/Anthropic logos/2 Anthropic symbol/SVG/Anthropic symbol - Ivory.svg) | Anthropic symbol A\ Ivory |
| `ai/cursor-lockup-horizontal-2d-light.svg` (+ `.png`) | Cursor | https://ptht05hbb1ssoooe.public.blob.vercel-storage.com/assets/brand/cursor-brand-assets.zip (General Logos/Lockup Horizontal/SVG/LOCKUP_HORIZONTAL_2D_LIGHT.svg) | horizontal 2D light (preferido; fundo claro) |
| `ai/cursor-lockup-horizontal-2d-dark.svg` (+ `.png`) | Cursor | https://ptht05hbb1ssoooe.public.blob.vercel-storage.com/assets/brand/cursor-brand-assets.zip (General Logos/Lockup Horizontal/SVG/LOCKUP_HORIZONTAL_2D_DARK.svg) | horizontal 2D dark (fundo escuro) |
| `ai/cursor-cube-2d-light.svg` (+ `.png`) | Cursor | https://ptht05hbb1ssoooe.public.blob.vercel-storage.com/assets/brand/cursor-brand-assets.zip (General Logos/Cube/SVG/CUBE_2D_LIGHT.svg) | cube 2D light (fundo claro) |
| `ai/cursor-cube-2d-dark.svg` (+ `.png`) | Cursor | https://ptht05hbb1ssoooe.public.blob.vercel-storage.com/assets/brand/cursor-brand-assets.zip (General Logos/Cube/SVG/CUBE_2D_DARK.svg) | cube 2D dark (fundo escuro) |
| `ai/cursor-wordmark-light.svg` (+ `.png`) | Cursor | https://ptht05hbb1ssoooe.public.blob.vercel-storage.com/assets/brand/cursor-brand-assets.zip (General Logos/Wordmark/SVG/WORDMARK_LIGHT.svg) | wordmark light (fundo claro) |
| `ai/cursor-wordmark-dark.svg` (+ `.png`) | Cursor | https://ptht05hbb1ssoooe.public.blob.vercel-storage.com/assets/brand/cursor-brand-assets.zip (General Logos/Wordmark/SVG/WORDMARK_DARK.svg) | wordmark dark (fundo escuro) |

