# Web de apder.org

Web estática de APDER (Association for Psychedelic Divulgation, Education and Research), servida con GitHub Pages desde la carpeta **`docs/`** (rama `main`). Empezó el 26-10-2026 como copia de la antigua web de WordPress; hoy todas las secciones están rehechas y ya no queda nada de WordPress.

- Cada página es un `index.html` dentro de una carpeta con el nombre de su dirección (`docs/index.html` es la portada). La versión inglesa está en `docs/en/` y la monta `scripts/ingles.py`: no se edita a mano.
- Estilos comunes: `docs/tierra.css` (paleta Tierra, cabecera, pie) y `docs/menu.js`. Cada sección tiene además su hoja propia.
- Cabecera, menú y pie: `python3 scripts/cabecera.py` los escribe en todas las páginas. Se lanza después de cualquier generador.
- Antes de publicar: `python3 scripts/comprobar_web.py` (0 errores) y, si cambió texto, `python3 scripts/construir_indice.py` (buscador).

## Qué genera cada sección

| Sección | Generador o fuente |
|---|---|
| Enciclopedia (`docs/enciclopedia/`) | `enciclopedia/generar.py` con `enciclopedia/fichas/*.json` |
| Psiconáutica (`docs/psiconautica/`) | `scripts/psiconautica/generar.py` |
| Biblioteca (`docs/biblioteca/`) | `scripts/biblioteca/` |
| Quién es quién | `scripts/quien_es_quien/generar.py` |
| Investigación terapéutica | `scripts/investigacion/generar.py` |
| Formaciones | `scripts/formaciones/` |
| Créditos | `scripts/creditos.py` |
| Portada, guías de medicinas, guías de terapia, La experiencia, El camino acompañado, Aviso legal, Privacidad | HTML escrito a mano en `docs/` |

`scripts/calcada/` y `contenido/` son de la primera copia de WordPress y ya no se usan.

## Regla de contenido: sin temas de legalidad

Precisión del 25-11-2026: lo que no se trata es la legalidad referida a la terapia (dónde es legal, requisitos legales de un tratamiento). La situación legal de cada sustancia sí puede aparecer en Psiconáutica, como en el original de PsychonautWiki. Lo de abajo sigue valiendo para el resto de la web.


Decisión de la dirección (21-11-2026), para toda la web:

- No se tratan temas de legalidad: ni la situación legal de las sustancias, ni leyes, sanciones o listas de fiscalización, ni «dónde es legal», ni avisos de «no es asesoramiento jurídico».
- Sí se habla de investigación y de uso clínico, en lenguaje clínico: ensayos clínicos, medicamentos aprobados y dónde la ofrecen psiquiatras acreditados o equipos sanitarios.
- Para la seguridad se habla de análisis de sustancias, pureza y contexto («fuera del ámbito médico»), no de «mercado ilegal».
- Se mantienen las páginas obligatorias: Aviso legal y Política de privacidad y cookies.
- La biblioteca puede describir libros cuyo tema sea la historia o la política de las drogas.

## Nombre de APDER: siempre en inglés

Decisión de la dirección (21-11-2026): el nombre completo va **siempre en inglés y nunca en español**: **Association for Psychedelic Divulgation, Education and Research** (de ahí la sigla APDER).

- Aparece bajo el logo de la cabecera (pantallas de 1240 px o más), sobre el titular de la portada con las iniciales marcadas, en el pie de todas las páginas, en el aviso legal y en el texto alternativo de las tarjetas para compartir.
- En el HTML va dentro de `lang="en"`. Estilos al final de `docs/tierra.css` (`.marca-txt`, `.portada-sigla`).
- Si se regeneran páginas con guiones que viven fuera del repo (por ejemplo, las fichas de la biblioteca), hay que mantener el nombre en inglés en el pie.

## Cabecera, menú y pie (25-11-2026)

- **La copia buena está en `scripts/cabecera.py`.** La cabecera y el pie siguen copiados dentro de cada página, pero ya no se tocan a mano: se cambia el guion y se lanza `python3 scripts/cabecera.py` (con `--mira` solo dice cuántas páginas cambiaría). Escribe las direcciones relativas a cada carpeta, marca la sección (`actual`) y pone `aria-current="page"` en el enlace de la propia página. También pone la misma versión de `tierra.css` en todas (`VERSION_CSS`).
- Menú por intención, cuatro puertas y «Quiénes somos»: **Medicinas** (las 19 guías, Todas las guías, Medicinas por familias y la Enciclopedia destacada) · **La experiencia** (desde el 27-11-2026, los seis apartados de la página propia `/experiencia/`, más Psiconáutica como atajo; Microdosis pasó al panel de Medicinas) · **Terapia** (guías de terapia, investigación, participar en un ensayo y dónde formarse; el desplegable dice que APDER no ofrece sesiones) · **Biblioteca** (libros, entradas por tema e idioma y Quién es quién). «Aprender» ya no existe. «Terapia asistida con MDMA» sigue fuera del menú.
- Qué sección se marca: `seccion()` en el guion (Enciclopedia y Microdosis → Medicinas; `/experiencia/` y Psiconáutica → La experiencia; Formaciones e Investigación → Terapia; Quién es quién → Biblioteca).
- El logo lleva las letras originales (`docs/img/apder-letras.webp`), no texto. El lema en inglés ya no va bajo el logo: sigue en el pie, en la portada y en el aviso legal.
- Pie: marca, texto y contacto una sola vez, y cinco columnas de navegación (`PIE_COLUMNAS`). Conserva el ancla `#contact`.
- Estilos: bloque «Menú por intención y pie con navegación», al final de `docs/tierra.css`. El desplegable nunca es más alto que la pantalla. Desde el 15-12-2026, lo que va dentro de los desplegables está en el bloque «Menú a todo el ancho» (ver ese apartado).
- **Desde el 28-11-2026, sin «Escríbenos» ni WhatsApp en la cabecera ni en el menú.** El contacto (WhatsApp, correo y teléfono) queda en el pie. En móvil y tableta (hasta 1000 px), «Buscar» y el selector de idioma van dentro del menú, en una fila al final (`.menu-pie`, con `.menu-buscar`); en la barra quedan solo el logo y «Menú». El selector de idioma está dos veces en el HTML (barra y menú, `IDIOMA` en el guion) y solo se ve uno a la vez. Sin el botón «Escríbenos», «Quiénes somos» cabe también entre 1001 y 1079 px.
- Los generadores de la Enciclopedia y de Quién es quién copian la cabecera de una página publicada y marcan su sección; después de lanzarlos conviene lanzar `scripts/cabecera.py`.
- Los párrafos más antiguos de este archivo que hablan del menú de cinco entradas con «Aprender» quedan como historia.

## Menú a todo el ancho (15-12-2026)

La dirección no quedó convencida del menú del 30-11-2026 («con la seña de cada puerta»: hoja flotante con caja, botones y círculos con icono) y pidió volver al de antes, mejorado. Desde el 15-12-2026 los desplegables vuelven a ser el del 25-11: **a todo el ancho, pegados a la barra, limpios y tipográficos**. Referencias de tono: ICEERS y MAPS (fácil y profesional).

- **Solo cambia la hoja de estilos.** El marcado de `scripts/cabecera.py` es el mismo del 30-11 (así la versión inglesa reutiliza sus traducciones): bloque «Menú a todo el ancho», al final de `docs/tierra.css`, que sustituye entero al bloque «Menú con la seña de cada puerta».
- **Desplegables:** a la izquierda, la entradilla (`.panel-intro`: título, texto y los atajos); a la derecha, tras una línea fina, los enlaces (`.panel-grupos`) en tres columnas con rótulo pequeño en versalitas.
  - **Atajos** (`.panel-atajos`): entradas en serif con una flecha fina del color de la puerta, separadas por líneas. Es la manera de que destaquen sin volverse botones.
  - **Medicinas:** cada guía con el **dibujo de su molécula** (la dirección las prefiere a las letras) y un punto del color de la familia en el rótulo; la Enciclopedia, en una tarjeta clara con tres fotos (`.pd-fotos`).
  - **La experiencia:** dos entradas grandes, una junto a otra (la página y Psiconáutica). Sin desglose por apartados: es una sola página.
  - **Terapia y Biblioteca:** tres columnas sin iconos.
- Mientras hay un desplegable abierto, la página queda bajo un velo suave (`.cabecera::after`).
- **Se conservan las decisiones de contenido del 30-11:** «Quiénes somos» sigue fuera del menú (está en el pie y en la portada, `#about`); «La experiencia», sin desglose; recuento «Más de 1.300 libros». Volver a poner «Quiénes somos» en la barra es una línea en `scripts/cabecera.py`.
- **Móvil y tableta:** la lista de siempre, sin caja: atajos con flecha, la tarjeta de la Enciclopedia y los grupos con su rótulo.
- **Dónde se toca:** marcado en `scripts/cabecera.py` (`FOTOS_ENCICLOPEDIA`; `SIMBOLOS` vive ahí pero el menú no lo usa: lo leen `scripts/guias/generar.py` y `plantilla.py`; la seña `pg-…` de cada grupo sigue en el marcado, sin estilo). La mecánica (abrir, cerrar, menú del móvil) sigue en el bloque «Cabecera y menú» y en `docs/menu.js`, que no cambia. Al tocar `tierra.css`, subir `VERSION_CSS` y lanzar `python3 scripts/cabecera.py` y `python3 scripts/ingles.py montar`.
- **Regla para no romper la versión inglesa: el menú no gana texto.** `scripts/ingles.py` traduce el menú por tramos (cada enlace, con sus etiquetas dentro) y los busca en `traduccion/memoria.json`; si a un tramo se le añade o se le quita una etiqueta, deja de encontrarse y sale en español. Lo que sea adorno va por CSS o con `translate="no"`.
- Comprobado: los cuatro desplegables en tres páginas (portada, una guía y la portada inglesa) a 320, 390, 768, 1000, 1001, 1100, 1180, 1280, 1440 y 1920 px, sin desbordes ni errores.
- Historia: el menú «con la seña de cada puerta» del 30-11-2026 (primero con láminas ilustradas, casillas de letras y emblemas en la barra; el mismo día, en versión sobria) está en el historial: commits `0a4dd2f1` y `645ea072`.

## Hilo de cada medicina (28-11-2026)

- Una misma medicina tiene páginas en varias secciones (guía, Enciclopedia, microdosis, «Medicinas por familias», Psiconáutica, terapia y Biblioteca). Bajo la cabecera de cada una de ellas va ahora una línea fina, el **hilo**, con las demás: el nombre de la medicina en cursiva y una cuenta por sección, en el orden del menú (Guía · Enciclopedia · Microdosis · Familia · Psiconáutica · Terapia · Libros). La cuenta de la página en la que se está va rellena; las demás, huecas. Cada cuenta lleva el color de la puerta a la que lleva. Familia dice el nombre de la familia y Libros, cuántos hay. En el móvil es una sola línea que se desliza de lado.
- Hoy lo llevan 169 páginas: las 19 guías, las 8 de terapia, las 6 de microdosis, 73 fichas de la Enciclopedia y 63 páginas de Psiconáutica. Sale solo cuando hay al menos otra página con la que enlazar.
- **Datos:** `MEDICINAS`, en `scripts/hilo.py`. En cada lista, la primera página es la principal: a ella lleva el hilo desde las demás secciones. `gemelas` une la ficha de la Enciclopedia con la página de Psiconáutica del mismo ser (el peyote con *Lophophora williamsii*): desde una se va a la otra. Una página pertenece a la primera medicina que la nombra. Lo que no existe no se enlaza (`python3 scripts/hilo.py --mira` lo dice; `--lista` enseña qué enlaza cada medicina).
- **Quién lo escribe:** `python3 scripts/hilo.py`, y también `scripts/cabecera.py` (en todas las páginas, igual que la cabecera). Los generadores de la Enciclopedia y de Psiconáutica reescriben sus páginas y se lo quitan: después de lanzarlos, lanzar `scripts/cabecera.py`. El comprobador (regla `k-hilo`) da error si falta y aviso si no está al día.
- **Libros:** se cuentan en la portada de la Biblioteca (`data-sust`) cada vez que se lanza el guion, y el enlace usa su filtro (`biblioteca/?sust=`). Ya están puestas las etiquetas que aún no tienen libros (tabaco, cacao, coca, kava, datura, opio, kratom, yopo): saldrán solas cuando los haya y se vuelva a lanzar.
- **Estilos:** `docs/hilo.css`, que el guion enlaza solo en esas páginas, justo después de `tierra.css` (si cambia la hoja, subir `VERSION` en `scripts/hilo.py`). No usa JavaScript.
- En Psiconáutica sustituye a los «puentes» que preparaban `scripts/psiconautica/puentes.py` y las funciones `tambien()` y `sigue()` de `ficha.py`: no conectarlos, para no repetir los mismos enlaces.

## Versión inglesa (docs/en/, desde el 28-11-2026)

- **Las páginas españolas mandan.** `docs/en/` no se edita a mano ni la toca ningún otro generador: la monta `python3 scripts/ingles.py montar` a partir de cada página española (misma estructura, imágenes y estilos) y de la memoria de traducción `traduccion/memoria.json`. Si una página española cambia, basta con volver a montar: lo ya traducido se reutiliza y solo queda pendiente lo nuevo, que mientras tanto sale en español (con `lang="es"`).
- **Regla de las 24 horas (decisión de la dirección).** No se traduce lo que aún no es definitivo: un texto entra en traducción cuando lleva 24 horas sin cambiar (`python3 scripts/ingles.py estado` lo compara con la versión de git de hace 24 horas; quitar o reordenar texto no cuenta como cambio). El menú, el pie y los hilos se miden aparte. Una tarea programada diaria mira el estado y, si hay algo listo, pregunta a la dirección antes de traducir.
- **Psiconáutica no se traduce:** ya existe el original en inglés. En inglés, sus enlaces van a PsychonautWiki y, en las páginas españolas de Psiconáutica, el EN del selector lleva a su original. Tampoco tienen versión inglesa las redirecciones ni `404.html`.
- **Selector ES | EN y hreflang:** `scripts/cabecera.py` activa el EN (y pone los `<link rel="alternate" hreflang>`) en cada página española que ya tiene copia en `docs/en/`; en las que no, sigue el EN apagado. El guion se salta `docs/en/`. Estilo del EN como enlace: final de `docs/tierra.css`.
- **Qué no se traduce** (`NO_TRADUCIR` en el guion): títulos, subtítulos, autoría y cubiertas de los libros de la Biblioteca, y todo lo que lleve `lang` de otro idioma, `translate="no"` o `class="notranslate"`. Términos fijos: `traduccion/glosario.md` (inglés británico).
- **Traducir:** con la API de lotes (`api`, necesita la variable `APDER_API_KEY` con la clave de la API; no usar el nombre `ANTHROPIC_API_KEY` en el entorno de Claude Code, porque haría que las sesiones se cobrasen por la API; Sonnet 5.5, esfuerzo bajo) o en el chat (`lotes` → cada `lote-NNN.json` se traduce en `lote-NNN.en.json` → `importar`). La importación rechaza las traducciones que rompen las marcas de enlaces y negritas; lo rechazado sigue pendiente. Después: `montar` y `python3 scripts/comprobar_web.py`.
- **Buscador inglés:** `montar` genera `docs/en/buscar/indice.json` con `scripts/construir_indice.py`. Los mensajes del buscador y los filtros de la Biblioteca (JS) siguen en español; `menu.js` y `tierra.js` ya hablan inglés cuando la página es `lang="en-GB"`.
- **Comprobador:** en `docs/en/` exige `lang="en"` y `og:locale` `en_GB`, la longitud de la descripción solo avisa y no mira el «inglés residual en el pie».

## Una seña por puerta del menú (25-11-2026, decisión de la dirección)

La dirección pidió que las secciones no se parezcan tanto entre sí. La cabecera, el pie, las letras y la paleta son comunes; cada puerta tiene su seña:

- **Guías de medicinas** (y «Medicinas por familias»): papel cuadriculado, claro, con la molécula y el **símbolo** de cada guía (Ps, LSD, K…) y un color por familia (teja, azul, verde). **Sin fotos**: en las tarjetas mezclar fotos y moléculas no quedaba bien.
- **Enciclopedia**: verde pino y fotos. Las fotos son cosa suya.
- **Biblioteca y Quién es quién**: lacre oscuro; cubiertas en una, nombres y monogramas en la otra.
- **Terapia** (guías de terapia e Investigación terapéutica): fondo claro con manchas e ilustración.
- **La experiencia** (`/experiencia/`): la noche y el alba; el arco del viaje, con la luna en lo alto, como portada e índice.
- **Psiconáutica**: aspecto de la wiki original (la lleva otro chat).

Si se rehace una página, que siga la seña de su puerta y no la de la vecina.

## Investigación terapéutica y Medicinas por familias (páginas enteras, 27-11-2026)

- Las dos páginas salen **enteras** de un guion (hasta el 26-11 solo salía la apertura y el resto se escribía a mano). El texto vive aparte, en HTML llano, y **ahí se corrige**; el guion le pone el diseño y no cambia ni una palabra. Después de tocar el texto se relanza el guion. Las páginas publicadas no se editan a mano: el guion las reescribe.
  - `python3 scripts/medicinas/generar.py` · texto en `scripts/medicinas/texto.html` · estilos en `docs/medicinas/medicinas.css` (todo bajo `.mf`). Seña de las Guías de medicinas: papel cuadriculado, símbolo y un color por grupo. Portada con la tabla de las nueve familias, índice lateral, «de un vistazo», una lámina por familia (con la molécula de una de sus guías) y una entrada por medicina con su casilla: rellena si tiene guía, punteada si no. Lo que no está en el texto (grupo de cada familia; símbolo, guía y fichas de Enciclopedia y de Psiconáutica de cada entrada) va en `FAMILIAS` y `ENTRADAS`, arriba del guion: si en el texto se añade, se quita o se renombra una entrada, el guion se para y dice cuál. Las seis figuras con fotos son recortes de fotos de la Enciclopedia (`FOTOS`); con `--fotos` se rehacen en `docs/medicinas/img/` (cada recorte, con su fila en `CREDITOS.md`).
  - `python3 scripts/investigacion/generar.py` · texto en `scripts/investigacion/texto.html` · estilos y guion propios: `docs/investigacion-terapeutica/investigacion.css` e `investigacion.js` (todo bajo `.iv`). Seña de Terapia (fondo claro, manchas e ilustración), pero **sin cargar las hojas de `docs/terapia/`**: la página se sostiene sola, para que un cambio en las guías de terapia no la rompa. La pirámide «De un vistazo», el medidor de cada línea (uno, dos o tres trazos), la pista de fases y la ficha de cada problema de salud se leen de la tabla «Cómo va la investigación en cada problema de salud» del texto. El gráfico de tamaños de muestra sale de `ESTUDIOS`: cada cifra va con la frase del texto de donde sale, y el guion se para si esa frase ya no está.
- Ya no hay `apertura.py` ni marcas `<!-- apertura:… -->`.
- Anclas del menú que los guiones conservan: `/medicinas/#reduccion-de-riesgos` e `/investigacion-terapeutica/#participar`.
- Si se tocan los estilos o el guion de la página, subir `VERSION` en su `generar.py` (va en el `?v=`).
- En el móvil, el título de cada entrada de Medicinas **no** es `flex` a propósito: en `flex`, cada cursiva del título (*Ipomoea*, *Argyreia*) pasa a ser una pieza suelta y el título se rompe.

## Fotos, créditos y pie (25-11-2026, decisiones de la dirección)

- **Fotos, de cuando en cuando.** La dirección quiere que haya fotos repartidas por la web, sin saturar. Dónde van hoy fuera de la Enciclopedia: la portada; una franja en «Todas las guías» («Las plantas, de cerca»); una foto dentro del texto de 11 guías, tras el primer párrafo de «Qué es»; seis figuras en «Medicinas por familias», como láminas de cuaderno entre el texto (desde el 27/11/2026); el fondo de «Buscar» y el de la página no encontrada. Dónde no: en las tarjetas de las guías (ahí, solo molécula) ni en Quién es quién (sin fotos de personas).
- **Créditos en una sola página.** El párrafo de créditos de la portada saturaba. Ahora todos están en `docs/creditos/` (`python3 scripts/creditos.py`, que los lee de `CREDITOS.md`) y el pie de todas las páginas enlaza a ella («Créditos de las fotos»). Las licencias piden citar al autor: la página de créditos y la fila en `CREDITOS.md` no son opcionales. Al añadir una foto: su fila en `CREDITOS.md` y relanzar el guion. Las fichas de la Enciclopedia siguen llevando además sus créditos propios.
- **Pie rehecho:** oscuro, con el lema en grande, el contacto a la derecha, el mapa de la web en cinco columnas y una línea final con los enlaces legales y los créditos. Sale de `scripts/cabecera.py`; estilos al final de `docs/tierra.css` (`footer.pie.pie-2`). El logo del pie es el mismo archivo, aclarado con un filtro.
- **Buscar y página no encontrada:** apertura con foto de fondo y el buscador encima (`docs/buscar/buscar.css`, que también carga `docs/404.html`). Los recortes salen de `scripts/fotos_portada.py`.
- **Buscador en toda la web (29-11-2026).** La caja de la portada (`#pq`) enseña, al escribir, pocos resultados de cada sección (`docs/buscar/sugerir.js`, estilos `.i-sug` en `docs/inicio.css`) y enlaza a todos en `/buscar/`. La página de resultados (`buscar.js`) agrupa en este orden: Guías de medicinas · Guías de terapia · Enciclopedia · Psiconáutica (wiki) · Medicinas e investigación · Quién es quién · Formaciones · Libros · Otras páginas, con saltos rápidos arriba y «Mostrar más» en los grupos largos. Si se añade una sección nueva: carpeta en `SECCIONES` de `scripts/construir_indice.py` y grupo en `GRUPOS` de `buscar.js` y de `sugerir.js`. El índice ya no incluye `docs/en/` (la inglesa tiene el suyo), la portada ni las fichas de `biblioteca/<libro>/` (entran como libros): de 4 MB a 1,1 MB. Tras tocar contenido: `python3 scripts/construir_indice.py` y, para el inglés, `python3 scripts/construir_indice.py docs/en`.

## Todas las guías (rehecha el 25-11-2026)

- `docs/sustancias/index.html` ya no se edita a mano: sale de `python3 scripts/guias/generar.py`.
- Parte alta en `<div class="enc gui">` (estilos en `docs/sustancias/guias.css`, todo bajo `.gui`; de `enciclopedia.css` solo usa la rejilla y el buscador): apertura de cuaderno con buscador de guías (por nombre y por apodos) y la **tabla de símbolos** (una celda por guía, una fila por familia; `SIMBOLOS`, en `scripts/cabecera.py` desde el 30-11-2026), las 19 tarjetas por familias, el esquema «Cuánto dura cada una» y cuatro puertas. Debajo sigue el texto de siempre (`scripts/guias/texto.html`), con los estilos de lectura de `tierra.css`.
- Las familias y el orden son los del menú (`MEDICINAS`, en `scripts/cabecera.py`). Familia y duración de cada tarjeta se leen de la ficha de cada guía publicada; el esquema de duraciones usa la tabla `DURA` del guion, copiada a mano de esas fichas (si cambia una duración en una guía, hay que cambiarla ahí). El tabaco no tiene duración en su guía y no sale en el esquema.
- Cada tarjeta lleva la molécula y su símbolo, sin fotos. Las fotos van en la franja «Las plantas, de cerca» (`FRANJA`), que enlaza a la Enciclopedia.

## Plantilla de las guías (25-11-2026)

- Las 20 guías (`docs/sustancias/<guía>/`) abren como una hoja de cuaderno, con el color de su familia: título grande, apodos, aviso y, a la derecha, la ficha con el símbolo, la molécula y los datos en líneas (familia, vía, inicio, duración). «En pocas palabras» es una sola tarjeta con la pregunta a la izquierda. Los apartados van separados por una línea fina.
- Estilos en `docs/sustancias/guia.css` (apertura bajo `.s-cab-guia`, resumen bajo `.s-resumen`). El resto sigue en `tierra.css`.
- Las guías se siguen escribiendo a mano. `python3 scripts/guias/plantilla.py` pone al día el marcado de esas dos piezas sin tocar el texto y se puede lanzar las veces que haga falta. Guía nueva: copiar una carpeta, cambiar el texto y lanzarlo. El símbolo de cada guía está en `SIMBOLOS` (`scripts/cabecera.py` desde el 30-11-2026: el menú lo usa también en sus casillas; `scripts/guias/generar.py` y `plantilla.py` lo leen de ahí).

## Biblioteca (rehecha el 25-11-2026)

- **Estilos y código compartidos:** `docs/biblioteca/biblioteca.css` y `docs/biblioteca/biblioteca.js`. Antes iban copiados dentro de cada página (unos 7 KB por ficha); ya no. Arriba del CSS están los estilos de siempre y al final, el diseño nuevo.
- **Portada del catálogo** (`docs/biblioteca/index.html`): sale de `python3 scripts/biblioteca/portada.py`. Apertura con buscador y abanico de cubiertas (`ABANICO`), «Por dónde empezar» (cuatro rutas de tres libros, `RUTAS`), entradas por tema, medicina e idioma con recuentos, el catálogo con sus filtros y un enlace a Quién es quién. El guion conserva tal cual la lista de libros (`ul#b-lista`) y el árbol de filtros (`aside#b-filtros`) de la página publicada y vuelve a contar: los libros no se editan en el guion.
- El buscador de la apertura y las entradas mueven los filtros del catálogo sin recargar; si se llega con filtros en la dirección (`?idioma=`, `?cat=`, `?sust=`, `?autor=`, `?q=`, `?orden=`), la página baja sola al catálogo.
- **Ficha de cada libro** (`docs/biblioteca/<libro>/index.html`, 1359 desde el 28-11-2026): apertura en lacre con la cubierta, título, autoría y etiquetas; debajo, la descripción y los datos de edición a la izquierda y «Dónde encontrarlo» a la derecha; al final, lecturas relacionadas. `python3 scripts/biblioteca/plantilla.py` recoloca esas piezas sin tocar el texto (comprueba que las palabras de cada ficha son las mismas antes y después; si no, no la escribe) y se puede lanzar las veces que haga falta. Las fichas siguen siendo HTML publicado: un libro nuevo se añade copiando una ficha y su `<li>` en la portada, y lanzando los dos guiones.
- **Ficha bibliográfica con iconos (28-11-2026, rehecha el mismo día porque la primera, en casillas con iconos grandes, quedaba pesada):** `python3 scripts/biblioteca/ficha.py` cambia la tabla de datos antigua (`dl.lb-dl`) por una lista de filas finas (`dl.lb-det`, una fila `div.lb-d` por dato), con un icono pequeño (15 px) junto a la etiqueta y los nombres de campo de las librerías: Editorial, Fecha de publicación, Año de la obra (solo si no coincide con el de la edición), Edición, Idioma, Longitud de impresión, ISBN-10, ISBN-13, Colección, Volumen, Sustancias, Título de la edición y Otros títulos. Pone también un icono pequeño en las etiquetas de temática y de medicina de la apertura (13 iconos de temática, uno por temática). «Dónde encontrarlo» va en filas finas con su icono (por CSS, según la dirección del enlace; también el de Amazon, que lo añade `menu.js`). No inventa datos: recoloca los que ya había; el ISBN-10 se calcula del ISBN-13 (prefijo 978 y dígito de control correcto). No hay dimensiones ni peso porque el catálogo no los tiene. Comprueba que el resto del texto no cambia y que ningún dato se pierde; una ficha ya hecha no se vuelve a tocar. Iconos: `docs/biblioteca/iconos.svg`, dibujo propio, un `<symbol>` por icono (si se añade una temática, su icono va ahí y en `TEMATICAS` del guion). Estilos: bloque «Ficha bibliográfica con iconos», al final de `biblioteca.css`; una ficha que aún tenga la tabla antigua se ve con las mismas filas, sin iconos. Fichas nuevas: si llegan con la tabla antigua, basta lanzar `ficha.py`. Si se tocan los estilos, subir `VERSION` en `ficha.py` y en `plantilla.py` (la misma).
- Datos que faltan, a la vista en la portada: el idioma está anotado en 426 de las 807 fichas y hay 262 con imagen de portada; el resto lleva cubierta tipográfica.

## Portada (rehecha el 24-11-2026, simplificada el 17-12-2026)

- `docs/index.html` habla el mismo lenguaje que la Enciclopedia: `<main class="enc ini">` carga `tierra.css`, `enciclopedia/enciclopedia.css` y `inicio.css` (lo propio de la portada, todo bajo `.ini`). Si se cambia `enciclopedia.css`, hay que mirar también la portada.
- Orden: apertura con buscador y tres fotos en arcos; tira de seis puertas; Enciclopedia (tres fichas); Guías de medicinas (seis moléculas y el botón a las 19); La experiencia y Terapia e investigación; Biblioteca y Quién es quién; cita; Quiénes somos (`#about`), que termina con la línea de contacto (`#contacto`). Esas dos anclas se enlazan desde el pie de todas las páginas: no hay que cambiarlas.
- **Simplificada el 17-12-2026** (revisión de diseño): de 74 a 51 enlaces en el cuerpo. Fuera el rótulo en mayúsculas sobre cada título (el título habla solo), las chispas de la apertura, el índice de las 19 guías (sigue en `/sustancias/` y en el menú), las pastillas «También» y «Entrar por», los iconos de las tres vías de terapia, las iniciales de las personas y la banda «Hablemos» (repetía el pie). Lo que antes eran cajas blancas iguales (las cuatro ideas de La experiencia y las tres vías de terapia) son ahora listas llanas con filetes. Las siglas en inglés van dentro de la frase de la apertura, con las cinco iniciales en dorado (`.i-sigla`), no como línea suelta sobre el titular. En «Tres líneas de trabajo», la letra grande (D, E, R) enlaza cada línea con la sigla. En móvil el titular es más pequeño, no salen los atajos «Por ejemplo» y las fotos entran en la primera pantalla. Regla para lo que se añada: nada de rótulos en mayúsculas espaciadas sobre un título, ni cajas iguales de icono, título y texto.
- Fotos: recortes ligeros en `docs/img/inicio/*.webp`, hechos con `python3 scripts/fotos_portada.py` (necesita `pip install pillow`) a partir de `docs/enciclopedia/img/`. Autor y licencia de cada una, en `CREDITOS.md` y en la página de créditos (la portada ya no los lleva). El arco grande (`peyote.webp`) es la imagen principal de la página: se precarga en el `<head>` y no lleva animación de opacidad.
- Bajo la tira de seis puertas hay una línea de **extras** («Y además»: Quién es quién, Dónde formarse, Medicinas por familias y Microdosis), en pequeño y aparte, para lo que no es una de las seis secciones principales (25-11-2026). Lo nuevo que no sea principal va ahí, no como séptima puerta.
- **Quiénes somos, ampliado (30-11-2026):** presentación (asociación sin ánimo de lucro fundada en 2021), cuatro cifras (`.i-cifras`: 2021, 19 guías, +1.300 libros, 2 idiomas), las tres líneas de trabajo y «Cómo trabajamos» (`.i-principios`). Estilos en `docs/inicio.css`. Las cifras van escritas a mano.
- Recuentos escritos a mano: «19 guías» y «más de 1.300 libros» (portada, `formaciones/` y, desde el 30-11-2026, el desplegable Biblioteca del menú, en `scripts/cabecera.py`). Si cambian, hay que cambiarlos ahí (antes decía 425 libros cuando la Biblioteca ya tenía 807, y «más de 800» hasta el 28-11-2026). El 30-11-2026 seguía «más de 800 libros» en el cuerpo de tres páginas: la portada (apartado «Biblioteca»), Investigación terapéutica («Sigue leyendo») y La experiencia (pie del estante).
- La portada no regenera `docs/buscar/indice.json`: su resumen se actualiza la próxima vez que alguien lance `scripts/construir_indice.py`.

## Sustancias (nuevo)

- `docs/sustancias/index.html`: página general de sustancias psicodélicas (tarjetas, comparativa, riesgos, preguntas).
- `docs/sustancias/<sustancia>/index.html`: 19 guías (psilocibina, LSD, MDMA, ketamina, ayahuasca, DMT, 5-MeO-DMT, mescalina, ibogaína, 2C-B, 4-AcO-DMT, Amanita muscaria, Salvia divinorum, cannabis, kanna, kratom, datura, cacao, tabaco).
- En el menú, la sección se llama **«Medicinas»** (desde el 21/11/2026; antes «Sustancias»). Las direcciones no cambian: siguen en `/sustancias/`. El desplegable reúne las guías y los atajos «Todas las guías», «Medicinas por familias» (`/medicinas/`) y «Microdosis». «Terapia asistida con MDMA» (`/terapia-asistida-mdma/`) salió del menú el 23/11/2026: se llega desde la guía de MDMA (En pocas palabras y guías relacionadas). La cabecera está copiada en cada página: si se cambia, hay que cambiarla en todas.
- Desde el 23/11/2026 el menú tiene cinco entradas: **Medicinas ▾ · Aprender ▾ · Investigación · Biblioteca · Quiénes somos**. El desplegable «Aprender» (`#panel-aprender`) reúne Enciclopedia de medicinas, Psiconáutica, Quién es quién y Dónde formarse (`/formaciones/`); en esas secciones el botón «Aprender» lleva la clase `actual`. «Enciclopedia de medicinas» también está en los atajos del desplegable Medicinas. `menu.js` admite varios desplegables (al abrir uno se cierran los demás). Para que quepan las cinco entradas, entre 1001 y 1439 px «Buscar» queda solo con su icono y el lema bajo el logo aparece desde 1440 px (antes, 1240).
- `docs/sustancias/microdosis/index.html`: guía de microdosis (setas, LSD, ayahuasca, DMT e ibogaína) con la misma plantilla. A propósito **no da cifras de dosis ni pautas** (ni cantidades, ni calendarios, ni días de toma y descanso). Enlazada desde el megamenú («Microdosis», en los atajos), la cuadrícula, el mapa del sitio y los apartados de microdosis de psilocibina y LSD. Dibujo propio en `moleculas/microdosis.svg`.
- `docs/sustancias/sustancias.css`: estilos solo de estas páginas (títulos Libre Caslon, texto Inter, acento rojo, índice lateral).
- `docs/sustancias/moleculas/`: dibujos de las moléculas (SVG propios, hechos con RDKit).
- Textos propios en español, escritos para APDER. Para añadir otra sustancia, copia una carpeta de guía, cambia los textos y enlázala desde la cuadrícula de `docs/sustancias/index.html` y desde el megamenú.

## Enciclopedia de medicinas (nuevo, 23/11/2026)

- `docs/enciclopedia/`: portada con buscador, tarjetas, mapa e índice A–Z, y una página por ficha (`docs/enciclopedia/<slug>/`). Hoy: ayahuasca y matamoscas.
- No se edita el HTML a mano. Cada ficha es un archivo de datos, `enciclopedia/fichas/<slug>.json`; la portada sale de `enciclopedia/lista.json`. Se genera todo con `python3 enciclopedia/generar.py`, que copia la cabecera y el pie de `docs/sustancias/`.
- Estilos propios en `docs/enciclopedia/enciclopedia.css` (todo bajo `.enc`). Fotos en `docs/enciclopedia/img/`, cada una con su fila en `CREDITOS.md`.
- Cómo escribir una ficha nueva, reglas y lista de pendientes: `enciclopedia/LEEME.md`.
- En el menú desde el 23/11/2026: desplegable «Aprender» y atajo en el desplegable «Medicinas». `generar.py` copia la cabecera de `docs/sustancias/` y marca «Aprender» como sección actual.

## Psiconáutica (aspecto wiki desde el 26-11-2026)

- `docs/psiconautica/`: PsychonautWiki en español, aparte de la Enciclopedia de medicinas y enlazada en el menú. **Aspecto de la wiki original** (decisión de la dirección, 26-11-2026): panel lateral, pestañas, ficha a la derecha, índice «Contenido» y avisos arriba, sin el logo ni el nombre de PsychonautWiki. El rediseño propio sigue en `psiconautica.css` y sale con `--aspecto apder`.
- No se edita el HTML a mano. Todo sale de `scripts/psiconautica/generar.py` (solo biblioteca estándar):
  - `--wiki CARPETA`: lee el wikitexto traducido (la carpeta del Mac `Documentos/psychonautwiki-es`, con `traducido/` y `original/indice.json`) y lo convierte con `wiki.py`, que despliega las piezas compartidas de la wiki (listas de efectos, interacciones peligrosas, avisos; las 64 traducidas están en `plantillas_es.py`). Las direcciones salen de `generar_web_psiconautica.py` de esa carpeta, para no cambiar ninguna URL.
  - Sin argumentos rehace todo desde lo publicado (para cambiar la plantilla sin las traducciones). Regenerar dos veces da lo mismo.
  - `--excluidas ARCHIVO`: títulos que no se publican. `--sin-legalidad`: quita la situación legal (por defecto se publica: decisión de la dirección, 25-11-2026).
  - Títulos en español: `titulos_es.py`.
- Reglas que aplica siempre: fuera los apartados de dosis y administración; fuera cultivo, extracción, síntesis, recetas y calendarios de reducción; fuera las frases con cantidades («50 mg»); fuera los apartados vacíos; enlaces internos cuando la página existe. Informa de las piezas de la wiki que aún no sabe convertir.
- Orden completo: `python3 scripts/psiconautica/generar.py --wiki CARPETA --excluidas CARPETA/excluidas_web.txt`, después `python3 scripts/construir_indice.py` y `python3 scripts/comprobar_web.py`.
- Estilos: `wiki.css` (todo bajo `.wk`); código: `psiconautica.js` (buscador, filtros, índice lateral y «Página al azar»). Si se tocan, subir `VERSION` en `generar.py`.
- Licencia: CC BY-SA 4.0; cada página enlaza a su original y lo dice en la ficha y al pie.

## Otras secciones

- `docs/investigacion-terapeutica/`: orientación sobre la investigación por problema de salud y cómo participar en ensayos.
- `docs/medicinas/`: artículo con las medicinas psicodélicas y enteógenas por categorías.
- `docs/biblioteca/`: 1359 libros con buscador y filtros (807 hasta el 28-11-2026: 14 duplicados quitados y 566 fichas nuevas del barrido del 27-11-2026, con los datos de la edición tomados de la base de Alejandría); ver «Biblioteca (rehecha el 25-11-2026)».
- `AUDITORIA.md`: fallos encontrados, propuestas y cómo evitar problemas de derechos de autor.

## Revisión de diseño del 17-12-2026: que la web no parezca hecha por una máquina

Se hizo a partir de una revisión externa de la web y con las guías de oficio del skill de diseño Impeccable (su lanzador no arrancó en la sesión; se aplicaron a mano y se comprobó con capturas a 1440, 768 y 390 px).

- **Portada** simplificada: ver «Portada».
- **Quién es quién**: rol de nombres en lugar del muro de iniciales: ver su apartado.
- **Guías de medicinas** (`docs/sustancias/<guía>/`): bajo la nota de la apertura va una **ficha editorial** (`.s-editorial`, en `docs/sustancias/guia.css`) con el tiempo de lectura, la fecha de la última revisión, lo que falta de revisión experta y el número de referencias. Sale del propio texto de cada página: palabras del artículo a 200 por minuto, la línea `.s-revisado` del final y las entradas de «Referencias». Si una guía cambia mucho, hay que rehacer esos cuatro datos a mano. La línea `.s-revisado` del final se mantiene.
- **Ayudas de lectura** (`docs/tierra.js` y el bloque «Ayudas de lectura» de `docs/tierra.css`, para todas las páginas que cargan `tierra.js`): en el móvil, «Contenido» y «Arriba» ya no son dos pastillas flotando sobre el texto, sino una barra inferior que se retira al llegar al pie; en las guías con índice, su borde marca cuánto se lleva leído. En pantallas anchas, una línea de progreso arriba del todo y el apartado en curso del índice lateral marcado por posición (vale también al llegar a media página).
- **Detalles de toda la web** (`tierra.css`): la miga sobre el título (`.s-antetitulo`) y el rótulo «Contenido» del índice van en minúscula y sin espaciar; las notas (`.s-nota`) tienen filete entero en lugar de una barra de color a un lado; la selección de texto, el cursor de escritura, las casillas y la barra de desplazamiento llevan los colores de la casa; las tablas usan numerales tabulares.
- **Buscador** (`docs/buscar/`): los resultados van a todo el ancho, con las secciones a un lado en pantallas anchas, y son entradas con filete en lugar de cajas; la etiqueta de sección solo sale cuando en el grupo hay más de una; los libros con portada llevan su miniatura (campo `img` del índice). `scripts/construir_indice.py` ya no pega frases: separa los dos párrafos de descripción de un libro («revisión.Clasificación»), mete un espacio entre elementos seguidos (`</b><i>`, `</dt><dd>`) y deja fuera las llamadas a las fuentes (`<sup>`) y la ficha editorial.
- **Biblioteca**: en la apertura, «Todo el catálogo» es el primer atajo (salta a `#catalogo-libros`), y ya no hay rótulo sobre el título. Se cambia en `scripts/biblioteca/portada.py`.
- **Versión inglesa**: lo que solo cambió de orden o de etiquetas se reaprovechó de la memoria de traducción (sin traducir de nuevo), y las pocas frases nuevas de interfaz se tradujeron a mano. Las seis guías de terapia rehechas el 14 y 15-12 siguen pendientes de la decisión de la dirección.

Reglas para lo que se añada desde ahora (valen para cualquier página):

- Ningún rótulo en mayúsculas espaciadas encima de un título: el título habla solo. Las etiquetas, pies y cabeceras de tabla van en minúscula, un punto más pequeñas.
- Nada de cajas iguales de icono, título y texto como estructura de una página, ni cajas dentro de cajas: listas llanas con filetes, o una sola caja con peso.
- Ninguna barra de color a un lado de una caja redondeada. Filete entero, fondo teñido o nada.
- Sin chispas, emojis ni puntos de color de adorno. Un punto de color solo si dice algo (y nunca es lo único que lo dice).
- Cifras y fechas, con numerales tabulares. Datos que no se tienen, no se inventan: se deja el hueco.
- Un solo momento de animación con intención por página; todo con alternativa para quien pide menos movimiento.
- Lo que ya gustaba se conserva: verde bosque, lacre y crema; las cursivas doradas en los titulares; las fotos en arcos; las moléculas dibujadas.

## Quién es quién (nuevo, 23-11-2026)

- `docs/quien-es-quien/`: fichas de personas (30 desde el 24/11/2026: Hofmann, Grof, María Sabina, Huxley, Osmond, los Wasson, Schultes, Leary, Ram Dass, Watts, los Shulgin y Zeff; tanda 3, España y Latinoamérica: Naranjo, Roquet, Guzmán, Fericgla, Riba, Bouso, Mestre Irineu, Amaringo y Dobkin de Rios; tanda 4: Christina Grof, McKenna, Ott, Strassman, Doblin, Griffiths, Feilding, Carhart-Harris y Pollan. Sin fecha de nacimiento publicada con fuente no se pone `nacio_iso` (Fericgla, Amaringo); la ficha sin libros en la Biblioteca omite la lista; la portada las agrupa por tipo y año de nacimiento; las fichas conjuntas usan `ld_personas` y una sola inicial) y una portada con tarjetas. En el menú desde el 23/11/2026, dentro de «Aprender» (el generador marca «Aprender» como sección actual).
- Se generan con `python3 scripts/quien_es_quien/generar.py .` (desde la raíz). Los textos y las fuentes están en `scripts/quien_es_quien/contenido.py` (primeras tres) y `personas_tanda2a.py` / `personas_tanda2b.py` / `personas_tanda3.py` / `personas_tanda4.py`; la cabecera y el pie se copian de la guía del 2C-B. Para añadir a alguien: nueva entrada en `contenido.py`, su tarjeta en `scripts/tarjetas_og.py` (`persona-<slug>`), su dirección en `sitemap.xml` y volver a lanzar `construir_indice.py`.
- Sin fotos de personas: cada ficha lleva un monograma con las iniciales.
- **Portada desde el 17-12-2026:** el muro de iniciales (varias se repetían: AH, RS, RD) es ahora un rol de nombres por año de nacimiento (`.q-rol`), y las tarjetas con iniciales, un directorio de entradas con filete y años de vida (`.q-tarjetas`). El año solo sale si la ficha tiene fecha de nacimiento publicada (`nacio_iso`) y es de una sola persona; nunca se inventa. En el móvil el rol no sale: el directorio va justo debajo. Después de generar hay que pasar `python3 scripts/cabecera.py` (la cabecera y la versión de `tierra.css`) y `python3 scripts/ingles.py montar`: con eso las páginas quedan idénticas a las publicadas. Las fichas de cada persona conservan su monograma.
- Desde el 25-11-2026 lleva la seña de la Biblioteca (lacre): la portada abre con un muro de los 30 monogramas por año de nacimiento (el aro dice el grupo) y las fichas, con el nombre sobre lacre y los datos en líneas. Los estilos salieron del generador a `docs/quien-es-quien/quien.css`. Después de generar hay que lanzar `python3 scripts/cabecera.py`.

## Formaciones en el mundo (rehecha el 26-11-2026)

- `docs/formaciones/index.html`: directorio de formaciones de todo el mundo (terapia asistida, facilitación, integración, reducción de riesgos, investigación, introducción y saberes tradicionales).
- **Rehecha el 26-11-2026** con la seña de Terapia (fondo claro y manchas) y una propia: el globo. La página ya no lleva estilos ni código dentro: están en `docs/formaciones/formaciones.css` (todo bajo `.fm`, prefijo `fm-`) y `docs/formaciones/formaciones.js`. Partes: portada con buscador, atajos y globo; cifras; «¿Qué quieres aprender?»; «Empiezan pronto» (las cuatro fechas más cercanas; se esconde si no hay); directorio con filtros rápidos, filtros con recuentos, orden y enlace compartible; «Cómo elegir»; preguntas frecuentes (también en los datos estructurados de la cabecera: si se cambia una, se cambia en los dos sitios); método y fuentes.
- **Quien cambie datos solo toca `formaciones.json`**: la página lo lee al cargar y saca de ahí cifras, recuentos, fechas, regiones y puntos del globo. No hay que regenerar nada. Las etiquetas visibles de cada valor están en la tabla `T` de `formaciones.js`; un valor nuevo (otro tipo, otro reconocimiento…) se ve tal cual, con la primera letra en mayúscula, hasta que se añade ahí. Las regiones salen del país (tabla `REG`).
- El globo: `docs/formaciones/mundo.json` (países de Natural Earth 1:50 m, dominio público, simplificados y con más detalle en Europa y Norteamérica) y `docs/formaciones/geo.min.js` (la parte de d3-geo y topojson-client que hace falta; licencia ISC, citada en el propio archivo). Los dos salen de `scripts/formaciones/mapa.mjs` y solo hay que rehacerlos si se quiere otro nivel de detalle. Se gira arrastrando o con las flechas; las ciudades cercanas se juntan en un punto con su número y se separan al acercarse. Solo salen en el globo las formaciones presenciales o mixtas que traen `lat` y `lon`; las que no traen `ciudad` se rotulan con el país. Sin JavaScript queda la esfera vacía y el aviso.
- Direcciones que se pueden compartir: `?q=`, `?tipo=`, `?dest=`, `?modo=`, `?idioma=`, `?region=`, `?pais=`, `?sust=`, `?dur=`, `?precio=`, `?recon=`, `?entidad=`, `?fecha=1`, `?ciudad=` (p. ej. `portland-us`; se admite la forma antigua `lat,lon`), `?orden=` y `#f-<id>` para ir a una ficha.
- En el menú desde el 23/11/2026 como «Dónde formarse» (desplegable «Aprender»), pero desde el 24-11-2026 está indexable y en el `sitemap.xml` (se dio por cerrada la primera versión; las fichas `por_confirmar` salen con aviso): el 24-11-2026 tiene 61 formaciones (25-11: añadidas Memoru y Ceremonia Edu desde la lista oficial de Colorado; las otras 13 de esa lista ya estaban con el sello «Colorado»); antes 59 (13 más añadidas el mismo día: Emerald Valley, Hubbard, URV, Clínica Synaptica, ACPT Israel, Psychedelic Sitters School, Equanimity Academy, Beckley Academy, Zendo SIT, Fluence ×2, Harvard CME y NYU; las de «por_confirmar» salen de buscadores, sin leer su web entera). Antes eran 46 (las 6 últimas, de Suiza, Argentina, México, Chile y España, están `por_confirmar` desde resultados de búsqueda de sus webs oficiales): 20 de EE. UU. y Canadá más MIND Foundation, Mind Medicine Australia, Exeter, OPEN (2), IPI nivel I, ICEERS (2, Barcelona), Facultad de Medicina de Lisboa, Alma Viva (Brasil), Institute of Psychedelic Therapy (Reino Unido), Monash (2), Naropa, MAPS México, Tailandia, TheraPsil, Chacruna, Vital y Pacifica. Las de `estado: por_confirmar` salen con ese aviso hasta comprobarlas en su web. Siguen sin cubrirse África, Israel, Asia (salvo Tailandia) y gran parte de Europa; el directorio no es exhaustivo. Cuando esté completa: quitar `noindex` y añadirla al `sitemap.xml`.
- `docs/formaciones/formaciones.json`: una ficha por formación (`id`, `nombre`, `nombre_es`, `entidad`, `tipo_entidad`, `tipo`, `destinatarios`, `modalidad`, `idiomas`, `pais`, `ciudad`, `otros_lugares`, `sustancias`, `duracion_horas`, `duracion`, `precio`, `precio_eur` aproximado solo para el filtro, `reconocimiento`, `incluye`, `proxima`, `descripcion`, `url`, `estado`, `revisado`, `lat`, `lon`). Las fechas pasadas no se muestran; lo solo en línea no lleva `lat`/`lon`.
- APDER no imparte ni recomienda estas formaciones: la página lo dice arriba. Sin temas de legalidad: «Aprobada en Oregón / Colorado» solo como reconocimiento, si figura en la lista oficial.
- Tarjeta para compartir: `docs/img/og/formaciones.png` (dibujo `docs/img/formaciones.svg`).

## Imágenes para compartir (WhatsApp y redes)

- Cada página tiene su tarjeta de 1200×630 en `docs/img/og/`, a propósito sencilla: solo el título, el dibujo (la molécula en las guías) y la marca APDER. La portada, las páginas legales y la 404 usan `docs/img/og-apder.png`, hecha con el mismo guion.
- Se generan con `python3 scripts/tarjetas_og.py` (necesita `pip install pillow cairosvg fonttools brotli`). Para una página nueva: añade su línea en `TARJETAS`, genera y pon en su `<head>` `og:image` y `twitter:image` con la dirección absoluta `https://apder.org/img/og/<nombre>.png`.
- WhatsApp no enseña la imagen si pesa más de 300 KB: las tarjetas pesan entre 10 y 35 KB. WhatsApp guarda la vista previa de cada enlace; si un enlace ya se había enviado antes del cambio, puede tardar en verse la nueva.

## Guías de terapia (24-11-2026)

- `docs/terapia/index.html`: portada de la puerta Terapia, rehecha a mano el 26-11-2026 (ver «Portada de Guías de terapia» más abajo).
- `docs/terapia/<slug>/index.html`: las siete guías (`psilocibina`, `lsd`, `ketamina`, `ayahuasca`, `ibogaina`, `mescalina` y `5-meo-dmt`) tienen ya el diseño editorial de la guía de MDMA (clases `tg-`): ver «Terapia con psilocibina» y «Las otras seis guías de terapia» más abajo. Cada una con referencias numeradas, medios y libros de la Biblioteca enlazados a su ficha.
- La guía de MDMA es `/terapia-asistida-mdma/` (no se toca desde aquí). `/terapia/mdma/` redirige a ella y `/terapia/marco-comun/` redirige a la portada (el marco común está ahora en la portada).
- Cada guía de medicina (`/sustancias/<slug>/`) enlaza a su guía de terapia (tarjeta en «guías relacionadas» y una frase antes de «Integración»).
- Estilos: las ocho guías de terapia usan `docs/terapia/guia.css` y `docs/terapia/guia.js`; de la plantilla anterior solo conservan la clase `art-pagina` del `<body>`. `.tg-cards` y `.tg-tabla` (al final de `tierra.css`) eran de la portada antigua y ya no los usa ninguna página: se pueden borrar la próxima vez que se cambie la versión de `tierra.css`. Tarjetas para compartir: `terapia-guias` y `terapia-<slug>` en `scripts/tarjetas_og.py`.
- Reglas: sin dosis, horas ni número de sesiones; sin legalidad, requisitos ni costes; sin tono alarmista; APDER no ofrece terapias (lo dicen la portada de cada guía y la última pregunta). Pendiente de revisión experta.
- Se generaron con un guion que vive fuera del repo: los cambios futuros se hacen sobre el HTML publicado. Las cifras de ensayos recientes (psilocibina, LSD, 5-MeO-DMT) vienen de notas de las empresas y de prensa médica especializada; hay que revisarlas cuando se publiquen los artículos.
- Excepciones del comprobador (`revision/excepciones-comprobador.txt`): `h-wp` en ayahuasca e ibogaína, por dos PDF de ICEERS alojados en `wp-content`.
- Desde el 30-11-2026 la de psilocibina ya no usa esta plantilla: tiene el diseño editorial de la guía de MDMA (ver «Terapia asistida con psilocibina: diseño editorial»). Las otras seis siguen como se describe aquí.

## Portada de Guías de terapia (26-11-2026)

- `docs/terapia/index.html` se rehízo a mano (diseño y texto) con la seña de la puerta Terapia: fondo claro, manchas e ilustración. No carga `terapia.js` ni ningún guion propio.
- Orden: portada con un dibujo (el camino entre colinas hacia el sol, con los tres tiempos: preparar, la sesión e integrar) y tres datos; aviso; tira «En esta página»; **las ocho guías** (una mancha y un emblema dibujado por medicina, lema y duración en palabras, sin cajas); **De un vistazo** (los arcos de «Cuánto dura la experiencia» y la tabla «Cómo se vive y cómo se acompaña», de la más breve a la más larga); **Lo que tienen en común** (`#en-comun`, al que enlaza el menú: tres tiempos, disposición y contexto, acompañar sin dirigir y «Lo que cuida un buen acompañamiento»); **De dónde vienen** (cuatro fotos en forma de piedra que llevan a la Enciclopedia y una línea del tiempo); mirada humanista y transpersonal; «Lo que han visto los estudios» (un párrafo, en pequeño); siete preguntas frecuentes; «Para seguir leyendo»; referencias y descargo.
- Estilos: `docs/terapia/terapia.css` (las piezas comunes `tg-…`, sin tocar) y `docs/terapia/portada.css` (solo lo de la portada, con prefijo `tgp-`). Al cambiar `portada.css`, sube su versión en el `<link>` de la página.
- Dibujos: SVG escritos a mano dentro de la página, con la paleta Tierra. Los ocho emblemas llevan `id="e-<slug>"` y la tabla los reutiliza con `<use>`; sirven tal cual para rehacer las siete guías. No hay moléculas ni fotos en las tarjetas (regla de la dirección del 25-11: no mezclar).
- Fotos: cuatro recortes en `docs/terapia/img/portada-*.webp` (hongos, peyote, liana de ayahuasca e iboga), de fotos con licencia de la Enciclopedia, con su fila en `CREDITOS.md`.
- Enfoque del texto (decisiones de la dirección del 25 y 26-11-2026): desde la experiencia y las raíces; la ciencia es una voz más, en pequeño, y el detalle está en Investigación terapéutica. Fuera lo que había de requisitos y de marco médico-legal: «Lo que da seguridad» (evaluación médica, profesionales, calidad farmacéutica), «Antes de dar el paso», las fases de investigación en tarjetas y tabla, la pregunta sobre España y «dónde se ofrece». La duración va en palabras, sin horas ni número de sesiones. Se mantiene, con calma, lo que protege: «Lo que cuida un buen acompañamiento» y la pregunta «¿Son para todo el mundo?».
- Datos estructurados: `CollectionPage` con la lista de las ocho guías, migas y `FAQPage` con las siete preguntas (el mismo texto que se ve).
- Las siete guías de `docs/terapia/<slug>/` están ya en el diseño editorial: psilocibina (30-11-2026), LSD y ketamina (14-12-2026) y ayahuasca, ibogaína, mescalina y 5-MeO-DMT (15-12-2026).

## Terapia asistida con MDMA: diseño editorial (26-11-2026)

- `docs/terapia-asistida-mdma/index.html` está hecha a mano (diseño y texto). Todo el cuerpo va en un `<main class="tg">`.
- Orden: portada con una escena dibujada (la sala con una ventana al valle, el antifaz y la música, quien acompaña); franja de cuatro datos (qué es, para qué, cómo es, qué se siente); tira «Lo han contado»; barra de capítulos que acompaña al leer (en el móvil, un índice plegable) y cinco capítulos con portadilla:
  1. **Conocer**: qué es y para qué se busca.
  2. **Vivirlo**: cómo se vive, «Lo que suele quedar» y «Voces».
  3. **Con cuidado**: «Si te da miedo», el proceso (con «Lo que cuida una sesión») y el cuerpo y los cuidados.
  4. **Comprender**: la mirada humanista y transpersonal (con «Un atisbo de la cumbre»), de dónde viene, los libros y los estudios.
  5. **Seguir**: en los medios, primeros pasos, preguntas frecuentes, «Sigue por aquí» y referencias.
- Se lee en una columna centrada, sin índice lateral. Dos bandas a todo el ancho rompen el ritmo: «Voces» (oscura) y «Si te da miedo» (clara).
- Enfoque: que quien lea salga informado, con ganas y sin desconfianza, pero sin que la página venda nada. Cuenta los beneficios con la voz de quienes lo han vivido y responde a los miedos uno a uno, siempre con su contrapeso («Con los pies en el suelo», «No todas las historias son redondas», «Nadie promete curas ni presiona»). No hay llamadas a la acción: APDER no ofrece terapias ni sesiones, y lo dice arriba y en las preguntas.
- No es cientificista: el texto sale de la experiencia acumulada (terapeutas desde 1977, relatos, libros) y la ciencia es «una voz más», con un párrafo y una cifra. Para el detalle científico ya están la guía de MDMA e Investigación terapéutica. Tampoco habla de requisitos, países, costes, permisos ni del estado regulatorio.
- Reglas que respeta el texto: sin número de sesiones, horas ni dosis; sin legalidad; sin tono alarmista; y los registros separados (experiencia, interpretación humanista y transpersonal, investigación).
- «Voces»: cada tarjeta enlaza a la entrevista, el reportaje o el artículo donde esa persona lo cuenta. Las citas literales son breves (menos de quince palabras), una por fuente y con su atribución; las de otros idiomas son traducción de APDER y la página lo dice. Antes de añadir una voz hay que abrir la fuente y comprobar la cita.
- «Lo que suele quedar»: seis cambios que se repiten en los relatos y dos recuentos (29 de 29 en el primero que se publicó, de 1986, y 19 de 19 en un seguimiento a un año), con el párrafo de realismo debajo. Si se tocan las cifras, hay que volver a las referencias 2 y 3.
- Lo que se mantiene a propósito, en tono sereno y sin lista de requisitos: un párrafo sobre a quién y cuándo no le conviene y sobre la medicación («El cuerpo y los cuidados»). Los titulares de prensa son los de cada medio; alguno habla de aprobaciones en otros países.
- Estilos y guion propios, pensados para llevarlos después a las otras siete guías: `docs/terapia/guia.css` (todo bajo `.tg`, con prefijo `tg-`) y `docs/terapia/guia.js` (barra de lectura, capítulo en curso, aparición suave al llegar y vídeos que solo conectan con YouTube al pulsar). Esta página no usa las clases `art-*`. Desde el 30-11-2026 los comparte la guía de psilocibina (`docs/terapia/psilocibina/`); las otras seis guías siguen con `art-*`. Si cambia cualquiera de los dos archivos, hay que subir el `?v=` en las dos páginas que los piden.
- Ojo con las dos hojas de Terapia: `docs/terapia/terapia.css` es ahora solo de la portada de Guías de terapia (junto a `portada.css`) y no se ha tocado; `guia.css` es la de esta página. Comparten el prefijo `tg-` con definiciones distintas, así que no deben cargarse juntas en una misma página. `docs/terapia/terapia.js` ya no lo pide ninguna página (era el guion anterior de esta); se puede borrar en la próxima limpieza.
- Las ilustraciones (portada, portadillas y «Un atisbo de la cumbre») son SVG escritos dentro de la página, sin archivos aparte.
- Fotos: cinco recortes en `docs/terapia/img/` (peregrinación wixárika, kené shipibo, monguis, loto azul y río), sacados de las fotos con licencia de la Enciclopedia; cada uno con su fila en `CREDITOS.md`. Las portadas de los libros son las de la Biblioteca (`docs/biblioteca/portadas/`); los libros sin portada buena llevan una tapa dibujada con CSS.
- La cabecera y el pie siguen saliendo de `scripts/cabecera.py`. El índice del móvil lleva también la clase `s-toc-movil` para que `tierra.js` ponga el botón «Contenido».
- Los datos estructurados (artículo, migas y preguntas frecuentes) van en el `<head>`. Si cambian las preguntas frecuentes, hay que rehacer ese bloque para que digan lo mismo.
- La selección de medios, voces y vídeos se revisa con la página, cada tres meses: los enlaces externos caducan.

## Terapia asistida con psilocibina: diseño editorial (30-11-2026)

- `docs/terapia/psilocibina/index.html` está hecha a mano con el mismo diseño y enfoque que la guía de MDMA: todo el cuerpo en un `<main class="tg">`, con `docs/terapia/guia.css` y `docs/terapia/guia.js` (los mismos archivos, sin cambios; se piden como `../guia.css` y `../guia.js`). Ya no usa las clases `art-*`.
- Mismo orden y mismas anclas que la de MDMA: portada con una escena dibujada (la persona tumbada con antifaz y auriculares, el cielo interior, los hongos y quien acompaña), franja de cuatro datos, tira «Lo han contado», barra de capítulos y cinco capítulos (Conocer, Vivirlo, Con cuidado, Comprender y Seguir).
- Propio de esta guía: el bloque «¿Seta, trufa o molécula?» (en «Qué es» y en las preguntas), con lo poco que se sabe: nadie ha comparado especies con personas, la única comparación de extracto y molécula no halló diferencias y lo que más cambia es la fuerza de una seta a otra. Sin cifras.
- En lugar de «Un atisbo de la cumbre», el bloque dibujado es «Islas en el mar» (la cita de William James que abre el estudio de Watts de 2017): dos islas unidas bajo el agua. Reutiliza la clase `tg-cumbre`.
- Lo que se quitó de la versión anterior: «En pocas palabras» con «Dónde», «Lo que da seguridad», «¿Una sesión o dos?», los enlaces a registros de ensayos, las fases y el estado regulatorio, «háblalo con tu médico» como requisito y las cifras de notas de empresa. Se mantiene, en tono sereno, el párrafo sobre a quién y cuándo no le conviene y sobre la medicación.
- Reglas del texto, las de la guía de MDMA: sin dosis, horas ni número de sesiones (la duración es «media jornada»); sin legalidad, requisitos ni costes; sin tono alarmista; la ciencia es «una voz más» (un párrafo, una cifra y su contrapeso); APDER no ofrece terapias ni sesiones.
- «Voces»: una cita grande (Nature, 2021), siete tarjetas y la nota «No todas las historias son redondas». Las citas literales tienen menos de quince palabras, una por fuente. Se abrieron y comprobaron Nature, VICE en español, ICEERS, BBC Mundo (en T13), Cáñamo y Quartz. Las tres que salen de CBS News (Kerry Pappas, Jon Kostakopoulos y Carine McLaughlin) se comprobaron solo con el titular y el extracto que devuelve el buscador, porque la página no se pudo abrir: hay que abrirla y confirmarlas en la próxima revisión.
- Vídeos (solo conectan con YouTube al pulsar): RTVE «La Semana» (2026), la charla de Rosalind Watts en TEDxOxford (2017) y la de Roland Griffiths en TEDMED. El nombre accesible de cada botón incluye el texto que se ve.
- Dibujos: SVG escritos dentro de la página (portada, cinco portadillas e «Islas en el mar»).
- Fotos: tres recortes en `docs/terapia/img/psilocibina-*.webp` (monguis, Jalapa de Díaz y el cerro Rabón), de fotos con licencia de la Enciclopedia, con su fila en `CREDITOS.md`.
- Libros: doce, con los españoles primero; portadas de la Biblioteca o tapa dibujada con CSS.
- Datos estructurados en el `<head>`: artículo, migas y diez preguntas frecuentes (el mismo texto que se ve). Si cambian las preguntas, hay que rehacer ese bloque.
- La cabecera, el hilo y el pie no se tocaron (siguen saliendo de `scripts/cabecera.py` y `scripts/hilo.py`).
- Versión inglesa: `docs/en/terapia/psilocibina/` se volvió a montar; el texto nuevo sale en español hasta que se traduzca (regla de las 24 horas).
- La selección de medios, voces y vídeos se revisa con la página, cada tres meses.

## Las otras seis guías de terapia: diseño editorial (14-12-2026)

- Desde el 14-12-2026 pasan al diseño y al enfoque de las guías de MDMA y de psilocibina: todo el cuerpo en un `<main class="tg">`, con `docs/terapia/guia.css` y `docs/terapia/guia.js` (los mismos archivos, sin cambios; se piden como `../guia.css` y `../guia.js`). Ya no usan las clases `art-*` (solo queda `art-pagina` en el `<body>`, como en las otras dos). Hechas las seis: LSD y ketamina el 14-12-2026; ayahuasca, ibogaína, mescalina y 5-MeO-DMT el 15-12-2026.
- Mismo orden y mismas anclas que las otras dos: portada con una escena dibujada, franja de cuatro datos, tira «Lo han contado», barra de capítulos y cinco capítulos (Conocer, Vivirlo, Con cuidado, Comprender y Seguir).
- Se montaron con un guion de la sesión (fuera del repositorio) que conserva la cabecera, el hilo y el pie de la página publicada y reutiliza las referencias, los medios y los libros que ya estaban contrastados. Desde ahora se corrigen sobre el HTML publicado, como las de MDMA y psilocibina.
- Lo que se quitó de la versión anterior: «En pocas palabras» con «Dónde», «Lo que da seguridad», las fases y el estado regulatorio, los registros de ensayos, «háblalo con tu médico» como requisito y las cifras de notas de empresa. Reglas del texto, las de siempre: sin dosis, horas ni número de sesiones; sin legalidad, requisitos ni costes; sin tono alarmista; la ciencia es «una voz más»; APDER no ofrece terapias ni sesiones.
- «Voces»: citas literales de menos de quince palabras, una por fuente, con su enlace; las de otros idiomas son traducción de APDER. Antes de añadir una voz hay que abrir la fuente y comprobar la cita.
- Fuentes que se abrieron y comprobaron al escribirlas (diciembre de 2026). LSD: el estudio de Gasser, Kirchner y Passie de 2015 (PDF alojado por MAPS), The Guardian de 2017 por su copia en inkl (theguardian.com no deja leerse desde aquí; la tarjeta enlaza a inkl), Inverse y, solo por el resumen del buscador, Swissinfo de 2007 y VICE. Ketamina: Mollaahmetoglu y otros, 2021 (PMC8415567). Ayahuasca: nota de prensa de ICEERS y El Salto de 2019. Ibogaína: Brown, Noller y Denenberg, 2019 (PDF alojado por MAPS), nota de ICEERS de 2025 y PsyPost de 2024. 5-MeO-DMT: Ragnhildstveit y otros, 2023 (PMC10710141), nota de Johns Hopkins Medicine de 2019, Uthaug y otros, 2019 (PMC6695371) y Barsuglia y otros, 2018 (Frontiers in Psychology).
- Sin cotejar con el original (pendiente): la cita de Aldous Huxley de la guía de mescalina, que es de *Las puertas de la percepción* y se puso de memoria, y las tarjetas sin cita literal que enlazan a una ficha de la Biblioteca (Claudio Naranjo, Rachel Harris, Howard Lotsof, la Iglesia Nativa Americana, el pueblo wixárika y Ralph Metzner), que resumen el libro de memoria. Si se revisan con el libro delante, se corrigen sobre el HTML.
- En la guía de 5-MeO-DMT no entran, a propósito, las noticias cuyo titular habla de fases de ensayos (Psychiatric Times y STAT, que estaban en la versión anterior) ni el libro *The Toad of Dawn*, por las denuncias públicas contra su autor; sigue teniendo su ficha en la Biblioteca.
- Fotos: se reutilizan las que ya estaban en el repositorio con su crédito (`portada-liana`, `mdma-rio`, `portada-iboga`, `portada-peyote`, `mdma-peregrinacion` y `medicinas/img/sapo.webp`). La única nueva es `docs/terapia/img/lsd-cornezuelo.webp`, recorte de la foto de la ficha del cornezuelo, con su fila en `CREDITOS.md` y el crédito en el pie.
- Dibujos: SVG escritos dentro de cada página. La portadilla del capítulo 1 lleva el emblema de esa medicina de la portada de Guías de terapia; las otras cuatro son las de la guía de psilocibina.
- Datos estructurados en el `<head>`: artículo, migas y preguntas frecuentes (el mismo texto que se ve). Si cambian las preguntas, hay que rehacer ese bloque.
- Versión inglesa: cada página se volvió a montar; el texto nuevo sale en español hasta que se traduzca (regla de las 24 horas).
- La selección de medios y voces se revisa con la página, cada tres meses.

## La experiencia (página propia, 27-11-2026)

- Por qué: el desplegable «La experiencia» llevaba a tres sitios con aspectos distintos (cuatro páginas de Psiconáutica, un apartado de Medicinas por familias y la guía de Microdosis). La dirección eligió una página propia: ahora los seis enlaces del menú van a los apartados de `/experiencia/` y desde ahí a Psiconáutica, la Biblioteca, Terapia y las guías.
- `docs/experiencia/index.html` está hecha a mano (diseño y texto); estilos en `docs/experiencia/experiencia.css` (todo bajo `.ex`, prefijo `ex-`). Sin JavaScript propio. Si cambia la hoja, sube su `?v=`.
- Seña de la puerta: la noche y el alba. La portada es un arco punteado (de la noche al alba, con la luna en lo alto y el arco de «quien acompaña» debajo) y sus seis paradas son el índice de la página; en el móvil pasan a una lista vertical. Cada apartado repite el arco pequeño con su punto marcado.
- Apartados y anclas (las que usa el menú): Preparar `#preparar`, Cuidarse `#cuidarse`, Acompañar `#acompanar`, Experiencias difíciles `#atravesar` (banda de noche), Integrar `#integrar` y Profundizar `#profundizar`. Después: Para leer despacio (estante de diez libros de la Biblioteca; en el móvil, una pila), Preguntas frecuentes, Sigue por aquí y Referencias.
- Enfoque: desde la experiencia y las tradiciones, con notas al margen que dicen desde dónde hablan (psicología humanista, Gestalt, psicología transpersonal, la tradición, la investigación). Sin dosis, sin legalidad y sin tono alarmista; lo que protege va con calma («Cuidarse», «Cuándo pedir ayuda», «Si cuesta volver», con el 112 y el 024). Dice que APDER no ofrece sesiones.
- Foto: `docs/experiencia/img/peregrinacion.webp` (recorte de la peregrinación wixárika de la Enciclopedia), con su fila en `CREDITOS.md`. Tarjeta para compartir: `docs/img/og/experiencia.png`, dibujo `docs/img/experiencia.svg`.
- Las preguntas frecuentes están también en los datos estructurados del `<head>`: si cambian, hay que cambiar los dos.

## El camino acompañado (página propia, 30-11-2026)

- Qué es: una página que explica el camino de la reducción de riesgos (un lugar preparado y un equipo que evalúa, acompaña e integra) y reúne toda la web en el orden en que se recorre. `docs/camino-acompanado/index.html` está hecha a mano (diseño y texto); estilos en `docs/camino-acompanado/camino.css` (todo bajo `.ca`, prefijo `ca-`). Sin JavaScript propio. Si cambia la hoja, sube su `?v=`.
- Seña de la página: el río y la barca. La orilla, la travesía y la otra orilla son los tres tiempos (antes, durante y después). Bajo el dibujo, sobre la arena, van el lema del barquero y el índice. La barca es un `<symbol>` (`#ca-barca`) que se reutiliza en la portada y en los tres dibujos de «Por dentro».
- Apartados y anclas: Qué es `#que-es` (cuatro maneras de llegar), Por dentro `#por-dentro` (tres tiempos, el relato «Un día así» y «Contado desde dentro», tres libros de la Biblioteca con tapa tipográfica), Qué mirar `#que-mirar` (señales y ocho preguntas), Ejemplos `#ejemplo` (tres), Para quién `#para-quien`, La mirada `#mirada` (foto del río y banda honda) y Toda la web `#mapa` (seis paradas con enlaces a todas las secciones). Después, Preguntas frecuentes (4) y Referencias (8).
- Reglas que respeta: informa, no ofrece (sin llamadas a la acción; lleva el descargo «APDER divulga: no ofrece sesiones ni terapias»); sin legalidad, sin dosis y sin tono alarmista; dice en lenguaje clínico que no es un ensayo clínico ni un tratamiento aprobado.
- Los tres ejemplos (Mokxa, en Barcelona; el programa público de Oregón; El Faro de ICEERS) van sin enlace y recogen solo lo que cada uno cuenta en su web, consultadas el 30-11-2026; si esas webs cambian, hay que revisarlo. No son recomendaciones y la página lo dice. Oregón se cuenta en lenguaje clínico (centros y facilitadores acreditados), sin entrar en legalidad.
- Entradas: no está en el menú (lo decide la dirección). Se llega desde «Para seguir» de Acompañar en `/experiencia/`, desde `sitemap.xml` y desde el buscador. Sin versión inglesa todavía.
- Foto: reutiliza `docs/terapia/img/mdma-rio.webp` (ya tiene su fila en `CREDITOS.md`). Tarjeta para compartir: `docs/img/og/camino-acompanado.png`, dibujo `docs/img/camino-acompanado.svg`.
- Las preguntas frecuentes están también en los datos estructurados del `<head>`: si cambian, hay que cambiar los dos.

## Ayudas de lectura (tierra.js)

- `docs/tierra.js` (se carga en guías, medicinas, investigación, biblioteca y terapia asistida): cabecera fija que se encoge al bajar, botón «Contenido» en móvil y botón «Volver arriba».
- Las 19 guías siguen la misma plantilla (desde el 23/11/2026): En pocas palabras, Qué es, Cómo actúa, La experiencia, Dosis, Interacciones, Quién no debería, Cómo reducir riesgos, Si algo va mal, Investigación, Integración, Mitos, Historia, Preguntas frecuentes, Para leer más y Referencias. Todas se titulan «Guía completa». En 5-MeO-DMT, ibogaína, kratom y tabaco el apartado Dosis no da cifras a propósito; en el resto, las cifras de dosis no se han tocado y siguen pendientes de revisión experta.
- El esquema «Cuándo empieza y cuánto dura» (`.s-tiempos`) está en 9 guías, hecho a mano a partir de su tabla resumen: si cambian esos valores, hay que cambiar también el esquema.
