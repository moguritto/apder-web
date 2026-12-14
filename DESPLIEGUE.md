# Despliegue de apder.org

Este archivo no se publica en la web (está fuera de `docs/`). Explica cómo se publica la web y cómo comprobar el dominio en IONOS **sin cambiar nada**. Escrito el 14-12-2026; si algo de aquí no coincide con lo que se ve en GitHub o en IONOS, manda lo que se ve.

## 1. Cómo se publica hoy

- **Servicio:** GitHub Pages, desde la rama `main`, carpeta `docs/`.
- **Dominio:** `docs/CNAME` contiene `apder.org`. No se borra ni se cambia: si desaparece, GitHub deja de servir el dominio.
- **Publicar = fusionar en `main`.** Cada fusión vuelve a publicar la web en uno o dos minutos. No hay paso de compilación en GitHub: lo que está en `docs/` es exactamente lo que se sirve.
- **Antes de fusionar:** el flujo `.github/workflows/comprobar.yml` lanza `python3 scripts/comprobar_web.py` en cada PR. Tiene que salir en verde (0 errores).
- **Orden de trabajo:** rama nueva → cambios → `python3 scripts/cabecera.py` si se tocó cabecera, menú o pie → `python3 scripts/construir_indice.py` si cambió texto → `python3 scripts/comprobar_web.py` → PR → fusionar.

## 2. Comprobar la configuración de GitHub Pages (solo mirar)

En GitHub: repositorio `moguritto/apder-web` → **Settings** (Configuración) → **Pages** (Páginas).

Debe verse:

| Opción (en español) | Valor esperado |
|---|---|
| Origen (*Source*) | Implementar desde una rama (*Deploy from a branch*) |
| Rama (*Branch*) | `main` · carpeta `/docs` |
| Dominio personalizado (*Custom domain*) | `apder.org`, con la comprobación de DNS en verde |
| Exigir HTTPS (*Enforce HTTPS*) | marcado |

## 3. Comprobar el DNS en IONOS (solo mirar)

En IONOS: **Dominios y SSL** → `apder.org` → **DNS**. Para GitHub Pages, los registros deben ser estos (fuente: [documentación de GitHub Pages sobre dominios de vértice](https://docs.github.com/es/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site) · https://docs.github.com/es/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site):

| Tipo | Nombre de host | Valor |
|---|---|---|
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| AAAA (opcional) | `@` | `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153` |
| CNAME | `www` | `moguritto.github.io` |

- Si hay **otros registros A o AAAA en `@`** (por ejemplo, los del alojamiento antiguo de WordPress en IONOS), la web puede servirse a ratos desde el sitio viejo. Conviene anotarlo y decidirlo con calma; no se cambia desde una sesión de Claude.
- **No tocar** los registros MX, TXT (SPF, DKIM, verificación de Google) ni nada del correo: el correo `info@apder.org` depende de ellos.

### Comprobar desde el Mac, sin tocar nada

En Terminal:

```sh
dig +short apder.org A
dig +short www.apder.org CNAME
curl -sI https://apder.org | head -5
```

Lo esperado: las cuatro IP `185.199.10x.153`, `moguritto.github.io.` y una cabecera `server: GitHub.com`.

## 4. Si algún día se quiere pasar a Cloudflare Pages

No hace falta: GitHub Pages ya sirve la web con HTTPS y compresión. Solo tendría sentido si se quisieran redirecciones de servidor (301 reales en vez de las páginas `Redirigiendo…`) o cabeceras propias. En ese caso:

1. Crear el proyecto en Cloudflare Pages conectado a este repositorio, sin comando de compilación y con `docs` como carpeta de salida.
2. Probarlo en la dirección `*.pages.dev` que da Cloudflare.
3. Solo entonces cambiar el DNS (decisión de Mannu, no de una sesión).

## 5. Redirecciones de direcciones antiguas

Las direcciones de la antigua web de WordPress se mantienen con una carpeta que solo contiene un `index.html` de «Redirigiendo…» (`noindex`, `canonical` y `meta refresh`). Lista actual:

| Dirección antigua | Va a |
|---|---|
| `/home2/`, `/education/`, `/research/`, `/about/`, `/meditacion-de-corazon/`, `/meditacion-corazon-2026/`, `/protocolo-meditacion-agosto-2024/` | portada |
| `/mdma/`, `/terapia-mdma-4/` | `/terapia-asistida-mdma/` |
| `/participate/` | `/investigacion-terapeutica/#participar` |
| `/divulgation/` | `/sustancias/` |

Para añadir una: copiar una de estas carpetas, cambiar las tres direcciones del `index.html` y lanzar el comprobador.
