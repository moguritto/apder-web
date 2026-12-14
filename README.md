# apder.org

Web de **APDER** (Association for Psychedelic Divulgation, Education and Research): guías de medicinas psicodélicas, enciclopedia de plantas y moléculas, Psiconáutica (PsychonautWiki en castellano), guías de terapia, investigación, formaciones y biblioteca. Es una web **estática**: HTML, CSS y JavaScript sin servidor ni base de datos, con versión inglesa en `docs/en/`.

Las decisiones de contenido y diseño, sección por sección, están en [`LEEME.md`](LEEME.md). Este archivo es solo la puerta de entrada.

## Verla en local

No hace falta instalar nada para verla: basta con Python 3.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Y abrir <http://127.0.0.1:8000/>. El puerto 8000 es solo un ejemplo; se puede usar cualquiera libre. Se sirve únicamente en `127.0.0.1`, así que no queda abierto a la red.

Diferencia con la web publicada: el servidor de Python enseña un listado de archivos en las carpetas sin `index.html` (por ejemplo, `docs/fuentes/`); GitHub Pages da ahí la página 404.

## Dependencias

| Para qué | Qué hace falta |
|---|---|
| Ver la web y pasar el comprobador | Python 3 (solo biblioteca estándar) |
| Generadores de secciones (`scripts/…`, `enciclopedia/generar.py`) | Python 3 y `pip install -r scripts/requirements.txt` (requests, beautifulsoup4, pillow, jinja2) |
| Prueba en navegador (opcional) | Node y el paquete `playwright`: `npm i --no-save playwright` y `npx playwright install chromium`, en la raíz del repositorio |

## Cómo se prueba

```sh
python3 scripts/comprobar_web.py        # comprobador de docs/: debe acabar en «CORRECTO (sin errores)»
node scripts/prueba_navegador.js        # opcional: páginas principales en Chromium, escritorio y móvil
```

- `comprobar_web.py` revisa enlaces e imágenes internas, anclas, `id` repetidos, un solo `<h1>`, descripciones, idioma (`lang="es"`), textos alternativos, enlaces vacíos, recursos de terceros, enlaces `target="_blank"` sin `noopener`, JSON, datos estructurados, señales de spam o inyección y restos de depuración. Sale con 1 si hay errores. Las reglas y las excepciones están en [`scripts/COMPROBADOR.md`](scripts/COMPROBADOR.md).
- `prueba_navegador.js` abre las páginas a 1280, 768 y 360 px y busca errores de JavaScript, recursos que no cargan, saltos de maquetación, desbordes y texto cortado en móvil y tableta, y comprueba que el menú abre y cierra.
- En GitHub, el comprobador y la prueba en navegador se ejecutan solos en cada pull request (`.github/workflows/comprobar.yml`).

## Cómo se publica

Con **GitHub Pages**, desde la carpeta `docs/` de la rama `main`, con el dominio de `docs/CNAME` (apder.org). Lo que entra en `main` se publica solo; no hay paso de compilación. `docs/.nojekyll` evita que GitHub procese la web con Jekyll.

Antes de llevar cambios a `main`:

1. Si se lanzó algún generador, después `python3 scripts/cabecera.py` (cabecera, menú y pie de todas las páginas).
2. Si cambió texto, `python3 scripts/construir_indice.py` (índice del buscador).
3. `python3 scripts/comprobar_web.py` sin errores.

## Estructura

```
docs/                 la web publicada (cada página es una carpeta con su index.html)
  index.html          portada
  tierra.css, menu.js, tierra.js, hilo.css   estilos y guiones comunes
  en/                 versión inglesa (la monta scripts/ingles.py; no se edita a mano)
  <sección>/          medicinas, sustancias, enciclopedia, psiconautica, terapia, biblioteca, buscar…
  fuentes/            letras alojadas en la propia web (sin Google Fonts)
  img/                logos, iconos e imágenes para compartir
scripts/              generadores de secciones, cabecera y pie, buscador, comprobador y pruebas
enciclopedia/         fichas JSON de la Enciclopedia y su generador
traduccion/           memoria de traducción y glosario de la versión inglesa
revision/             notas de revisión y excepciones del comprobador (no se publican)
contenido/            restos de la primera copia de WordPress (ya no se usan)
_old/                 archivos retirados, guardados como referencia (no se publican)
LEEME.md              decisiones de contenido y diseño, sección por sección
CREDITOS.md           origen y licencia de cada imagen
AUDITORIA.md          auditoría de noviembre de 2026
```
