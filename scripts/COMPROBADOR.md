# Comprobador de la web (scripts/comprobar_web.py)
Guion de Python 3 sin dependencias que revisa `docs/` antes de publicar.

## Cómo se lanza
- `python3 scripts/comprobar_web.py` (revisa `../docs` respecto al guion); otra carpeta: `... RUTA/docs`; `--json` para máquina.
- Sale con 0 sin errores y con 1 si hay errores. Los avisos no fallan.
- En GitHub corre en cada pull request hacia main (`.github/workflows/comprobar.yml`).

## Qué revisa (un bloque de salida por regla)
a-enlaces: enlaces/recursos internos rotos (incluye los absolutos a apder.org y las tarjetas para compartir: `og:image`, `og:url`, `twitter:image`). b-h1: un solo `<h1>`.
c-descripcion: meta description de 120 a 160 caracteres. d-idioma: `<html lang="es">` y og:locale `es_ES`.
e-alt: `<img>` sin alt (error) o con alt vacío (aviso). f-peso: páginas de más de 60 KB (aviso) y peso total.
g-terceros: css/js/img/fuentes/iframe de otros dominios (los `<a>` externos no cuentan).
h-wp: referencias a wp-content/wp-includes. i-ingles: inglés en el `<footer>`.
j-noindex-sitemap: páginas noindex o inexistentes en sitemap.xml. j-almohadilla: `<a href="#">`.
k-hilo: el hilo de cada medicina (`scripts/hilo.py`). Error si falta en una página que lo lleva (pasa cuando un
generador reescribe sus páginas: se arregla lanzando `scripts/cabecera.py`); aviso si no está al día (por ejemplo,
cambió el número de libros).
l-anclas: enlaces `#ancla` (en la misma página o en otra de `docs/`) cuyo `id` no existe; `#top` no cuenta.
m-ids: `id` repetidos en una página. n-blank: `target="_blank"` sin `rel="noopener"` (o `noreferrer`).
q-enlace-vacio: enlaces sin texto ni nombre accesible (`aria-label`, `title` o imagen con `alt`).
o-json: `.json` de `docs/` que no se pueden leer. p-consola (aviso): `console.log`, `console.debug` o `debugger`
olvidados en los `.js` de `docs/` (los `.min.js` no se miran).
r-inyeccion: señales de una web comprometida o de spam: redirección (meta refresh) a otro dominio, código ofuscado
(`eval(`, `atob(`, `unescape(`, `String.fromCharCode`, `document.write(`) en guiones en línea o en `.js`, y enlaces
externos dentro de bloques ocultos (`display:none`, `visibility:hidden`, `font-size:0`, posiciones negativas).
s-datos-estructurados: cada `<script type="application/ld+json">` se puede leer y declara `@context` de schema.org.
`docs/wp-content` y `docs/wp-includes` no se analizan como páginas (sí pesan). Las redirecciones (meta refresh)
quedan fuera de b y c; las páginas noindex, de c y de og:locale.

## Cómo leer la salida
Cada `== regla` dice «OK» o cuántos errores/avisos tiene; debajo, `ERROR`/`AVISO` con `docs/ruta:línea — qué pasa`.
Al final, el resumen y el `Resultado`. Errores heredados iniciales: `revision/linea-base-comprobador.txt`.

## Excepciones
`revision/excepciones-comprobador.txt` (opcional): una línea `regla|ruta` (`a` o `a-enlaces`, `*`, comodines en
la ruta). Descuenta errores conocidos; cada bloque se justifica con un comentario `#`. Una excepción sin uso da aviso.

## Prueba en navegador (scripts/prueba_navegador.js)
Complemento opcional del comprobador: abre las páginas principales en Chromium, en escritorio (1280 px),
tableta (768 px) y móvil (360 px).
- `node scripts/prueba_navegador.js` (o con rutas: `node scripts/prueba_navegador.js biblioteca/ en/`). Necesita Node y el
  paquete `playwright`: la primera vez, en la raíz del repositorio, `npm i --no-save playwright` y
  `npx playwright install chromium` (la carpeta `node_modules/` queda fuera de git).
- Sirve `docs/` en `127.0.0.1` con un puerto libre al azar; no hace falta arrancar nada antes.
- Falla si hay errores de JavaScript o de consola, recursos locales que no cargan, saltos de maquetación al cargar
  (CLS mayor de 0,1), desplazamiento horizontal o texto cortado por el borde derecho en tableta y móvil, o si el
  botón «Menú» no abre y cierra el menú. Sale con 0 si todo está bien y con 1 si no.

## Propuesta de sitemap (scripts/sitemap.py)
`python3 scripts/sitemap.py` escribe `revision/sitemap-propuesta.xml` con todas las páginas indexables (también
`docs/en/`), sin tocar `docs/sitemap.xml`. Con `--publicar` sustituye el sitemap publicado (decisión de la dirección).
