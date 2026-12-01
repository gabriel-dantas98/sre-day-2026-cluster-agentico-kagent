# Identidade do SRE Day (oficial)

Assets puxados do site e do repositório públicos do evento, para a página que o `primeiro-agente` publica na demo.

- Evento: [SREday Campinas 2026 Q4](https://sreday.com/2026-campinas-q4/) (2–3/12/2026, Kyndryl Hortolândia)
- Código e tokens: [github.com/sreday/sreday](https://github.com/sreday/sreday) (`2026-campinas-q4/metadata.yml`)

## Tokens

| token | valor | origem |
| --- | --- | --- |
| Marca | SREday | `brand_name` |
| Cor da marca | `#713660` | `brand_color` |
| Azul do site | `#098dcf` | `--bs-primary` em `assets/css/theme.css` |
| Títulos | Montserrat 700/800 | `assets/css/fonts.css` / site |
| Texto | Roboto 400/500 | idem |

Ver também `tokens.css`.

## Arquivos

| arquivo | o que é |
| --- | --- |
| `logo-white.svg` | wordmark oficial outline branco (navbar do site: `/assets/images/logo-white.svg`) |
| `logo-white-372.png` | o mesmo wordmark rasterizado |
| `logo-stack.png` | marca empilhada oficial (900×900, `hello-deck/brands/sreday.png`) |
| `logo-stack-web.png` | a mesma marca, 480 px, para embutir no HTML |
| `apple-touch-icon.png` | ícone oficial 180×180 do site |
| `favicon-32x32.png` | favicon oficial |

A skill de página da palestra (`demo/talk-demo/skills/palestra-page/`) usa `logo-stack-web.png` embutido no `template.html`.
