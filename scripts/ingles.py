#!/usr/bin/env python3
"""Versión inglesa de apder.org (docs/en/).

Las páginas en español mandan. La versión inglesa se monta a partir de ellas (misma
estructura, mismas imágenes y estilos) sustituyendo el texto desde la memoria de
traducción, traduccion/memoria.json. Nadie edita docs/en/ a mano.

Cómo se trocea el texto
- Segmento = cada párrafo, título, elemento de lista, celda… con sus enlaces y negritas
  protegidos como marcas (<g1>…</g1>, <x2/>); y cada atributo visible (alt, title,
  aria-label, placeholder), el <title>, la descripción, las etiquetas og/twitter y los
  campos de texto de los datos estructurados.
- Un segmento se traduce una sola vez y se reutiliza en todas las páginas donde salga.
  Si cambia una frase, solo esa frase queda pendiente.
- Mientras una frase cambiada no se traduce, la página inglesa la enseña en español
  (marcada con lang="es").
- Psiconáutica no se traduce: en inglés, sus enlaces van al original de PsychonautWiki.

Regla de las 24 horas (para no traducir lo que aún no es definitivo)
- Una página solo se traduce cuando su texto lleva 24 horas sin cambiar: se compara con
  la versión que había en git hace 24 horas (quitar o reordenar texto no cuenta como cambio;
  añadir o reescribir, sí). El menú, el pie y los hilos («interfaz
  común») se miden aparte, para que un cambio en el menú no frene todas las páginas.
- `--todo` se salta la regla (solo si la dirección lo pide).

Órdenes
  python3 scripts/ingles.py estado [--json]          qué falta y qué está listo
  python3 scripts/ingles.py lotes [--todo]           lotes para traducir en el chat (traduccion/lotes/)
  python3 scripts/ingles.py importar ARCHIVOS…       mete en la memoria las traducciones de los lotes
  python3 scripts/ingles.py api [--todo] [--modelo M] [--esfuerzo E] [--max-peticiones N]
                                                     traduce lo listo con la API de lotes (APDER_API_KEY)
  python3 scripts/ingles.py api --recoger            recoge un lote de la API ya enviado
  python3 scripts/ingles.py montar [--solo CARPETA]  escribe docs/en/, el buscador inglés y el selector ES | EN

Después de importar o recoger: `montar` y `python3 scripts/comprobar_web.py`.
Solo necesita beautifulsoup4 (y requests para `api`).
"""
import hashlib
import html
import json
import os
import posixpath
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from bs4 import BeautifulSoup, NavigableString, Tag
from bs4.element import Script
from bs4.formatter import HTMLFormatter


class Formato(HTMLFormatter):
    """Salida parecida a la de las páginas españolas: atributos en su orden, <meta …> sin barra."""

    def __init__(self):
        super().__init__(entity_substitution=HTMLFormatter.REGISTRY["minimal"].entity_substitution,
                         void_element_close_prefix=None, empty_attributes_are_booleans=True)

    def attributes(self, tag):
        return list(tag.attrs.items())


FORMATO = Formato()

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"
DATOS = RAIZ / "traduccion"
MEMORIA = DATOS / "memoria.json"
GLOSARIO = DATOS / "glosario.md"
LOTES = DATOS / "lotes"
ESTADO_API = DATOS / "api-lote.json"

SITIO = "https://apder.org/"
LANG_EN, OG_EN = "en-GB", "en_GB"
HORAS = 24
UMBRAL_NUEVA = 0.6          # una página nueva sale en inglés cuando tiene traducido el 60 % de su texto
MODELO = "claude-sonnet-5-5"
ESFUERZO = "low"
PALABRAS_PETICION = 2500    # por petición a la API
PALABRAS_LOTE = 5000        # por lote del chat

# Fuera de la versión inglesa (además de las redirecciones, que se detectan solas)
FUERA = ("en/", "psiconautica/", "404.html")

# Lo que se deja tal cual (selectores CSS). Los elementos con lang que no sea español,
# translate="no" o class="notranslate" también se dejan.
NO_TRADUCIR = [
    ".idioma",                                  # el selector de idioma se pone aparte
    ".notranslate",
    # Biblioteca: título, subtítulo, autoría y cubiertas son los del libro
    ".lb-info h1", ".lb-sub", ".lb-autor", ".bx-pa", ".bx-pt", ".lb-rt", ".lb-ra", ".b-tit",
    ".bh-abanico a",
]
INTERFAZ = ["header.cabecera", "footer.pie", "nav.hilo"]

BLOQUE = frozenset("""address article aside blockquote body caption dd details dialog div dl dt fieldset
figcaption figure footer form h1 h2 h3 h4 h5 h6 header hgroup hr html legend li main menu nav noscript ol
optgroup option p section select summary table tbody td tfoot th thead tr ul search datalist""".split())
OPACO = frozenset("""svg math script style template img br wbr input iframe video audio canvas object embed
picture source track pre code kbd samp textarea map area meter progress""".split())
ATRIBUTOS = ("alt", "title", "aria-label", "placeholder")
METAS = {("name", "description"), ("property", "og:title"), ("property", "og:description"),
         ("property", "og:image:alt"), ("name", "twitter:title"), ("name", "twitter:description"),
         ("name", "twitter:image:alt")}
LD_TEXTO = ("headline", "description", "alternativeHeadline", "abstract")
LD_NOMBRE = {"ListItem", "WebPage", "CollectionPage", "ItemList"}
ENLACES = {"href", "src", "poster", "action", "data"}

LETRA = re.compile(r"[^\W\d_]")
MARCA = re.compile(r"</?g\d+>|<x\d+/>")
TROZOS = re.compile(r"(</?g\d+>|<x\d+/>)")
ESPACIO = re.compile(r"[ \t\n\r\f]+")
BORDES = re.compile(r"^([ \t\n\r\f]*)(.*?)([ \t\n\r\f]*)$", re.S)

INSTRUCCIONES = """You translate the website of APDER (Association for Psychedelic Divulgation, \
Education and Research), a non-profit that shares careful, accessible information about psychedelic \
medicines, from Spanish into British English.

You receive JSON: pages, each with its segments ({"id": "Spanish text"}). A segment is a piece of HTML \
text in which inline markup has been replaced by placeholders: <g1>…</g1> wrap a stretch of text (a link, \
bold, italics) and <x2/> stand for something that must stay in place (an image, a line break, an icon).

Rules:
1. Reply with ONE JSON object that maps every segment id you received to its English translation. Nothing \
else: no comments, no code fences.
2. Keep every placeholder exactly once, with the same number, and in the same order unless English grammar \
really needs another; never drop, add or renumber them, and never add HTML tags or text outside the \
placeholders that was not there. Keep &amp; &lt; &gt; as they are.
3. Write natural, clear, warm English for a general reader. Be faithful to the meaning: do not add, drop or \
soften information, warnings or nuances, and keep the tone (calm, informative, respectful of traditional and \
ceremonial uses). Do not make it sound more clinical or more promotional than the Spanish.
4. Leave as they are: proper names, APDER, scientific names, and titles of books, films and articles.
5. Numbers keep their value; use English formatting (0,5 mg → 0.5 mg; 1.359 → 1,359; 28 de noviembre de \
2026 → 28 November 2026).
6. If a segment is already in English or in another language that is not Spanish, return it unchanged.
   When the text says that APDER's own page or guide is "en español", write it neutrally for the English version (e.g. "Guía en español sobre el LSD" → "A guide to LSD"); when it gives the language of a book, source or event, keep it ("En español" → "In Spanish").
7. Follow the glossary below. Use the page title only as context.
"""


# ───────────────────────── utilidades

def ahora():
    return datetime.now(timezone.utc)


def clave(texto):
    return hashlib.sha1(texto.encode("utf-8")).hexdigest()[:16]


def palabras(texto):
    return len(html.unescape(MARCA.sub(" ", texto)).split())


def tiene_letras(texto):
    """¿Hay algo que traducir? Hace falta alguna minúscula: «LSD», «ISBN-10» o «C20H25N3O» se quedan igual."""
    t = html.unescape(MARCA.sub("", texto))
    return bool(LETRA.search(t)) and any(c.islower() for c in t)


def plano(valor):
    """Texto de un atributo, título o metadato tal como se guarda en la memoria (escapado, sin saltos)."""
    return html.escape(ESPACIO.sub(" ", valor.strip()), quote=False)


def leer_memoria():
    if MEMORIA.exists():
        return json.loads(MEMORIA.read_text(encoding="utf-8"))
    return {}


def guardar_memoria(mem):
    DATOS.mkdir(exist_ok=True)
    lineas = [json.dumps(k, ensure_ascii=False) + ": " + json.dumps(mem[k], ensure_ascii=False, sort_keys=True)
              for k in sorted(mem)]
    MEMORIA.write_text("{\n" + ",\n".join(lineas) + "\n}\n", encoding="utf-8")


def glosario():
    return GLOSARIO.read_text(encoding="utf-8") if GLOSARIO.exists() else ""


def es_redireccion(texto):
    return bool(re.search(r'<meta[^>]+http-equiv=["\']?refresh', texto[:5000], re.I))


def paginas_es():
    """Rutas (relativas a docs/) de las páginas en español que tienen versión inglesa."""
    out = []
    for f in sorted(DOCS.rglob("*.html")):
        rel = f.relative_to(DOCS).as_posix()
        if rel.startswith(FUERA) or rel in FUERA:
            continue
        if es_redireccion(f.read_text(encoding="utf-8", errors="replace")):
            continue
        out.append(rel)
    return out


def originales_psiconautica():
    """Página de Psiconáutica (ruta) → su original en PsychonautWiki."""
    mapa = {"psiconautica/index.html": "https://psychonautwiki.org/"}
    patron = re.compile(r'href="(https://psychonautwiki\.org/wiki/[^"#]+)"')
    for f in (DOCS / "psiconautica").rglob("index.html"):
        rel = f.relative_to(DOCS).as_posix()
        if rel in mapa:
            continue
        m = patron.search(f.read_text(encoding="utf-8", errors="replace"))
        if m:
            mapa[rel] = html.unescape(m.group(1))
    return mapa


def inicio_etiqueta(t):
    partes = [t.name]
    for k, v in t.attrs.items():
        if isinstance(v, list):
            v = " ".join(v)
        partes.append(f'{k}="{html.escape(str(v), quote=True)}"')
    return "<" + " ".join(partes) + ">"


def valida(es, en):
    """None si la traducción respeta las marcas; si no, el motivo."""
    if not isinstance(en, str) or not en.strip():
        return "traducción vacía"
    if sorted(MARCA.findall(es)) != sorted(MARCA.findall(en)):
        return "las marcas no coinciden"
    pila = []
    for t in MARCA.findall(en):
        m = re.fullmatch(r"<(/?)g(\d+)>", t)
        if not m:
            continue
        if m.group(1):
            if not pila or pila[-1] != m.group(2):
                return "marcas mal anidadas"
            pila.pop()
        else:
            pila.append(m.group(2))
    if pila:
        return "marcas sin cerrar"
    if re.search(r"<\s*/?\s*[a-zA-Z]", MARCA.sub("", en)):
        return "etiquetas añadidas"
    return None


def decodificar(texto, mapa):
    out = []
    for trozo in TROZOS.split(texto):
        if not trozo:
            continue
        m = re.fullmatch(r"<(/?)g(\d+)>", trozo)
        if m:
            ini, fin = mapa["g" + m.group(2)]
            out.append(fin if m.group(1) else ini)
            continue
        m = re.fullmatch(r"<x(\d+)/>", trozo)
        if m:
            out.append(mapa["x" + m.group(1)])
            continue
        out.append(html.escape(html.unescape(trozo), quote=False))
    return "".join(out)


# ───────────────────────── análisis de una página

class Seg:
    __slots__ = ("clave", "texto", "zona", "tipo", "ref")

    def __init__(self, texto, zona, tipo, ref=None):
        self.clave, self.texto, self.zona, self.tipo, self.ref = clave(texto), texto, zona, tipo, ref


class Pagina:
    def __init__(self, texto, rel):
        self.rel = rel
        self.soup = BeautifulSoup(texto, "html.parser")
        self.segs = []
        self._marcar()
        cuerpo = self.soup.body or self.soup
        self._recorre(cuerpo, "contenido")
        self.segs.extend(self._atributos())
        self._cabeza()

    # marcas previas: qué se salta, qué es interfaz, qué etiquetas contienen bloques
    def _marcar(self):
        s = self.soup
        self.saltar = set()
        for sel in NO_TRADUCIR:
            for el in s.select(sel):
                self.saltar.add(id(el))
        for el in s.find_all(attrs={"lang": True}):
            if el.name != "html" and not str(el.get("lang", "")).lower().startswith("es"):
                self.saltar.add(id(el))
        for el in s.find_all(attrs={"translate": "no"}):
            self.saltar.add(id(el))
        self.interfaz = {id(el) for sel in INTERFAZ for el in s.select(sel)}
        self.con_bloque = set()
        for b in s.find_all(list(BLOQUE)):
            for p in b.parents:
                if id(p) in self.con_bloque:
                    break
                self.con_bloque.add(id(p))

    def _en_linea(self, t):
        return t.name not in BLOQUE and id(t) not in self.con_bloque

    def _recorre(self, el, zona):
        if id(el) in self.interfaz:
            zona = "interfaz"
        tramo = []

        def suelta():
            if tramo:
                self._tramo(el, list(tramo), zona)
                tramo.clear()

        for c in list(el.children):
            if isinstance(c, Tag):
                if c.name == "head":
                    suelta()
                elif id(c) in self.saltar:
                    if self._en_linea(c):
                        tramo.append(c)          # va como marca opaca
                    else:
                        suelta()
                elif c.name in OPACO:
                    tramo.append(c)
                elif c.name in BLOQUE or id(c) in self.con_bloque:
                    suelta()
                    self._recorre(c, zona)
                else:
                    tramo.append(c)
            else:
                tramo.append(c)
        suelta()

    def _codificar(self, nodos):
        partes, mapa, n = [], {}, [0]

        def enc(x):
            if isinstance(x, Tag):
                n[0] += 1
                k = n[0]
                if x.name in OPACO or id(x) in self.saltar:
                    mapa[f"x{k}"] = x.decode(formatter=FORMATO)
                    partes.append(f"<x{k}/>")
                else:
                    mapa[f"g{k}"] = (inicio_etiqueta(x), f"</{x.name}>")
                    partes.append(f"<g{k}>")
                    for c in x.children:
                        enc(c)
                    partes.append(f"</g{k}>")
            elif type(x) is NavigableString:
                partes.append(html.escape(str(x), quote=False))
            else:                                   # comentarios y similares
                n[0] += 1
                mapa[f"x{n[0]}"] = x.output_ready()
                partes.append(f"<x{n[0]}/>")

        for x in nodos:
            enc(x)
        m = BORDES.match("".join(partes))
        return m.group(1), ESPACIO.sub(" ", m.group(2)), m.group(3), mapa

    def _tramo(self, padre, nodos, zona):
        antes, texto, despues, mapa = self._codificar(nodos)
        if texto and tiene_letras(texto):
            self.segs.append(Seg(texto, zona, "tramo", (padre, nodos, antes, despues, mapa)))

    def _atributos(self):
        """Atributos visibles del cuerpo (se recalcula tras sustituir los tramos)."""
        out = []

        def baja(el, zona):
            for c in el.children:
                if not isinstance(c, Tag) or id(c) in self.saltar:
                    continue
                z = "interfaz" if id(c) in self.interfaz else zona
                for a in ATRIBUTOS:
                    v = c.get(a)
                    if isinstance(v, str) and tiene_letras(v):
                        out.append(Seg(plano(v), z, "atributo", (c, a)))
                if c.name not in ("svg", "math", "script", "style", "template"):
                    baja(c, z)

        baja(self.soup.body or self.soup, "contenido")
        return out

    def _cabeza(self):
        s = self.soup
        if s.title and s.title.string and tiene_letras(s.title.string):
            self.segs.append(Seg(plano(s.title.string), "contenido", "titulo", s.title))
        for m in s.find_all("meta"):
            for tipo_attr in ("name", "property"):
                if (tipo_attr, m.get(tipo_attr)) in METAS:
                    v = m.get("content", "")
                    if tiene_letras(v):
                        self.segs.append(Seg(plano(v), "contenido", "meta", m))
        for sc in s.find_all("script", attrs={"type": "application/ld+json"}):
            try:
                datos = json.loads(sc.string or "")
            except ValueError:
                continue
            for texto in self._textos_ld(datos):
                self.segs.append(Seg(texto, "contenido", "ld", None))

    @staticmethod
    def _textos_ld(d):
        if isinstance(d, list):
            for x in d:
                yield from Pagina._textos_ld(x)
        elif isinstance(d, dict):
            for k, v in d.items():
                if isinstance(v, str) and tiene_letras(v) and (
                        k in LD_TEXTO or (k == "name" and d.get("@type") in LD_NOMBRE)):
                    yield plano(v)
                elif isinstance(v, (dict, list)):
                    yield from Pagina._textos_ld(v)

    # regla de las 24 horas: ¿ha aparecido texto nuevo en esta zona desde la versión `vieja`?
    def claves(self, zona):
        return {s.clave for s in self.segs if s.zona == zona}

    def estable_desde(self, vieja, zona):
        """Estable si no hay ningún texto que no estuviera ya en la versión vieja (quitar o mover no cuenta)."""
        return vieja is not None and self.claves(zona) <= vieja.claves(zona)


# ───────────────────────── montaje de la página inglesa

class Montador:
    def __init__(self, mem, en_paginas, psico):
        self.mem, self.en, self.psico = mem, en_paginas, psico

    def tr(self, texto):
        t = self.mem.get(clave(texto))
        return t["en"] if t else None

    def montar(self, rel, texto):
        p = Pagina(texto, rel)
        s = p.soup
        hechos = total = 0
        # 1) tramos
        for seg in p.segs:
            if seg.tipo != "tramo":
                continue
            padre, nodos, antes, despues, mapa = seg.ref
            n = palabras(seg.texto)
            total += n
            t = self.tr(seg.texto)
            if t is None:
                ids = {id(x) for x in nodos}
                if isinstance(padre, Tag) and padre.name not in ("body", "html") and all(
                        id(c) in ids or (type(c) is NavigableString and not c.strip()) for c in padre.children):
                    padre["lang"] = "es"
                continue
            hechos += n
            nuevos = list(BeautifulSoup(antes + decodificar(t, mapa) + despues, "html.parser").contents)
            for x in nuevos:
                nodos[0].insert_before(x)
            for x in nodos:
                x.extract()
        # 2) atributos (se recalculan sobre el árbol nuevo)
        p._marcar()
        for seg in p._atributos():
            el, a = seg.ref
            t = self.tr(seg.texto)
            if t is not None:
                el[a] = html.unescape(t)
        # 3) cabeza
        self._cabeza(p, rel)
        # 4) enlaces y selector de idioma
        self._enlaces(s, rel)
        self._selector(s, rel)
        salida = s.decode(formatter=FORMATO).replace("<!DOCTYPE html>\n\n", "<!DOCTYPE html>\n", 1)
        return salida, (hechos / total if total else 1.0)

    def _cabeza(self, p, rel):
        s = p.soup
        if s.html:
            s.html["lang"] = LANG_EN
        if s.title and s.title.string:
            t = self.tr(plano(s.title.string))
            if t:
                s.title.string = html.unescape(t)
        propia = rel[:-len("index.html")] if rel.endswith("index.html") else rel
        url_en, url_es = SITIO + "en/" + propia, SITIO + propia
        for m in s.find_all("meta"):
            if m.get("property") == "og:locale":
                m["content"] = OG_EN
            elif m.get("property") == "og:url":
                m["content"] = url_en
            else:
                for tipo_attr in ("name", "property"):
                    if (tipo_attr, m.get(tipo_attr)) in METAS:
                        t = self.tr(plano(m.get("content", "")))
                        if t:
                            m["content"] = html.unescape(t)
        for l in s.find_all("link", rel="alternate"):
            if l.get("hreflang"):
                sig = l.next_sibling
                if isinstance(sig, NavigableString) and not sig.strip():
                    sig.extract()
                l.decompose()
        canon = s.find("link", rel="canonical")
        if canon:
            canon["href"] = url_en
        ancla = canon or (s.head.contents[-1] if s.head and s.head.contents else None)
        if s.head is not None:
            nuevos = [("es", url_es), ("en", url_en), ("x-default", url_es)]
            for lang, url in reversed(nuevos):
                t = s.new_tag("link", rel="alternate", hreflang=lang, href=url)
                if ancla is not None:
                    ancla.insert_after(t)
                    ancla.insert_after("\n")
                else:
                    s.head.append(t)
        for sc in s.find_all("script", attrs={"type": "application/ld+json"}):
            try:
                datos = json.loads(sc.string or "")
            except ValueError:
                continue
            sc.string = Script("\n" + json.dumps(self._ld(datos), ensure_ascii=False, indent=2) + "\n")

    def _ld(self, d):
        if isinstance(d, list):
            return [self._ld(x) for x in d]
        if not isinstance(d, dict):
            return d
        out = {}
        for k, v in d.items():
            if isinstance(v, str):
                if k in LD_TEXTO or (k == "name" and d.get("@type") in LD_NOMBRE):
                    t = self.tr(plano(v)) if tiene_letras(v) else None
                    v = html.unescape(t) if t else v
                elif k == "inLanguage":
                    v = LANG_EN
                elif v.startswith(SITIO) and k in ("url", "@id", "item", "mainEntityOfPage"):
                    v = self._absoluta(v)
                out[k] = v
            else:
                out[k] = self._ld(v)
        return out

    def _absoluta(self, url):
        """https://apder.org/x/ → https://apder.org/en/x/ si esa página está en inglés."""
        partes = urlsplit(url)
        ruta = partes.path.lstrip("/")
        es = ruta + "index.html" if ruta == "" or ruta.endswith("/") else ruta
        if es in self.en:
            return urlunsplit((partes.scheme, partes.netloc, "/en/" + ruta, partes.query, partes.fragment))
        return url

    def _destino(self, rel, url):
        """Nueva dirección de un enlace de la página `rel` (española) para su copia en en/."""
        u = url.strip()
        if not u or u.startswith(("#", "mailto:", "tel:", "data:", "javascript:")):
            return url
        if u.startswith(SITIO):
            return self._absoluta(u)
        partes = urlsplit(u)
        if partes.scheme or u.startswith("//"):
            return url
        if partes.path == "":
            return url                                   # ?consulta o #ancla de la misma página
        base = posixpath.dirname(rel)
        if partes.path.startswith("/"):
            destino = posixpath.normpath(partes.path.lstrip("/") or ".")
        else:
            destino = posixpath.normpath(posixpath.join(base, partes.path))
        if destino == ".":
            destino = ""
        es_dir = partes.path.endswith("/") or partes.path in (".", "..") or (DOCS / destino / "index.html").is_file() \
            and not (DOCS / destino).is_file()
        if es_dir:
            pagina = (destino + "/" if destino else "") + "index.html"
        else:
            pagina = destino
        desde = posixpath.dirname("en/" + rel) or "."
        if pagina.endswith(".html") and (DOCS / pagina).is_file():
            if pagina in self.en:
                objetivo = "en/" + pagina
            elif pagina.startswith("psiconautica/") and pagina in self.psico:
                return self.psico[pagina]
            else:
                objetivo = pagina
            if es_dir:
                objetivo = posixpath.dirname(objetivo)
            nueva = posixpath.relpath(objetivo or ".", desde)
            if es_dir:
                nueva = "./" if nueva == "." else nueva + "/"
        else:
            nueva = posixpath.relpath(destino or ".", desde) + ("/" if es_dir else "")
        return urlunsplit(("", "", nueva, partes.query, partes.fragment))

    def _enlaces(self, s, rel):
        for t in s.find_all(True):
            if t.name == "link" and {"alternate", "canonical"} & set(t.get("rel") or []):
                continue                                 # ya puestos en _cabeza
            for a in ENLACES:
                v = t.get(a)
                if isinstance(v, str):
                    t[a] = self._destino(rel, v)
            v = t.get("srcset")
            if isinstance(v, str):
                trozos = []
                for parte in v.split(","):
                    bits = parte.strip().split()
                    if bits:
                        bits[0] = self._destino(rel, bits[0])
                        trozos.append(" ".join(bits))
                t["srcset"] = ", ".join(trozos)

    def _selector(self, s, rel):
        desde = posixpath.dirname("en/" + rel) or "."
        es = posixpath.dirname(rel) or "."
        href = posixpath.relpath(es, desde) + "/"
        nuevo = ('<div class="idioma" role="group" aria-label="Language">'
                 f'<a class="idioma-en" lang="es" hreflang="es" href="{href}" title="Versión en español">ES</a>'
                 '<span class="idioma-act" lang="en" aria-current="true">EN</span></div>')
        for d in s.select("div.idioma"):
            d.replace_with(BeautifulSoup(nuevo, "html.parser"))


# ───────────────────────── git: la versión de hace 24 horas

def git(*args, entrada=None):
    r = subprocess.run(["git", "-C", str(RAIZ), *args], input=entrada, capture_output=True)
    return r.stdout.decode("utf-8", errors="replace") if r.returncode == 0 else None


def commit_de_hace(horas):
    limite = (ahora() - timedelta(hours=horas)).strftime("%Y-%m-%dT%H:%M:%SZ")
    c = (git("rev-list", "-1", f"--before={limite}", "HEAD") or "").strip()
    if not c and (git("rev-parse", "--is-shallow-repository") or "").strip() == "true":
        desde = (ahora() - timedelta(hours=horas + 72)).strftime("%Y-%m-%d")
        git("fetch", "--quiet", f"--shallow-since={desde}", "origin")
        c = (git("rev-list", "-1", f"--before={limite}", "HEAD") or "").strip()
    return c or None


def versiones_antiguas(commit, rutas):
    """{ruta: html de esa página en `commit`} (None si no existía)."""
    if not rutas:
        return {}
    peticion = "".join(f"{commit}:docs/{r}\n" for r in rutas).encode("utf-8")
    r = subprocess.run(["git", "-C", str(RAIZ), "cat-file", "--batch"], input=peticion, capture_output=True)
    salida, out, i = r.stdout, {}, 0
    for ruta in rutas:
        fin = salida.index(b"\n", i)
        cab = salida[i:fin].decode()
        i = fin + 1
        if cab.endswith("missing"):
            out[ruta] = None
            continue
        tam = int(cab.split()[2])
        out[ruta] = salida[i:i + tam].decode("utf-8", errors="replace")
        i += tam + 1
    return out


def ultimo_cambio(ruta):
    t = (git("log", "-1", "--format=%ct", "--", f"docs/{ruta}") or "").strip()
    return datetime.fromtimestamp(int(t), timezone.utc) if t else ahora()


# ───────────────────────── estado

PRIORIDAD = ["index.html", "experiencia/", "sustancias/", "medicinas/", "terapia/", "terapia-asistida-mdma/",
             "investigacion-terapeutica/", "formaciones/", "quien-es-quien/", "enciclopedia/",
             "biblioteca/index.html", "buscar/", "aviso-legal/", "politica-de-privacidad/", "creditos/",
             "biblioteca/"]


def prioridad(rel):
    for i, p in enumerate(PRIORIDAD):
        if rel == p or rel.startswith(p):
            return i
    return len(PRIORIDAD)


def calcular_estado(todo=False, horas=HORAS):
    mem = leer_memoria()
    rutas = paginas_es()
    commit = None if todo else commit_de_hace(horas)
    cambiadas = set()
    if not todo:
        if commit:
            diff = git("diff", "--name-only", commit, "--", "docs") or ""
            cambiadas = {l[len("docs/"):] for l in diff.splitlines() if l.startswith("docs/")}
            otros = git("ls-files", "--others", "--exclude-standard", "--", "docs") or ""
            cambiadas |= {l[len("docs/"):] for l in otros.splitlines() if l.startswith("docs/")}
        else:
            cambiadas = set(rutas)                       # no hay historia de hace 24 h: todo es reciente
    antiguas = versiones_antiguas(commit, [r for r in rutas if r in cambiadas]) if commit else {}
    paginas, listos, espera = [], {}, {}
    for rel in rutas:
        p = Pagina((DOCS / rel).read_text(encoding="utf-8"), rel)
        faltan = [s for s in p.segs if s.clave not in mem]
        info = {"ruta": rel, "segmentos": len({s.clave for s in p.segs}),
                "faltan": len({s.clave for s in faltan}),
                "palabras_faltan": sum(palabras(s.texto) for s in {s.clave: s for s in faltan}.values()),
                "en": (DOCS / "en" / rel).is_file()}
        if faltan:
            listo = {"contenido": True, "interfaz": True}
            if not todo and rel in cambiadas:
                viejo = antiguas.get(rel)
                pv = Pagina(viejo, rel) if viejo else None
                for z in listo:
                    listo[z] = p.estable_desde(pv, z)
            info["listo"] = listo
            if not all(listo.values()):
                info["listo_hacia"] = (ultimo_cambio(rel) + timedelta(hours=horas)).strftime("%Y-%m-%d %H:%M UTC")
            for s in faltan:
                destino = listos if listo[s.zona] else espera
                destino.setdefault(s.clave, {"es": s.texto, "zona": s.zona, "rutas": []})["rutas"].append(rel)
        paginas.append(info)
    for k in list(espera):
        if k in listos:                                  # si en alguna página ya es estable, está listo
            del espera[k]
    return {"fecha": ahora().strftime("%Y-%m-%d %H:%M UTC"), "commit_24h": commit, "todo": todo,
            "paginas": paginas, "listos": listos, "espera": espera}


def coste(palabras_es, segmentos):
    entrada = palabras_es * 1.7 + segmentos * 6 + 1300 * max(1, palabras_es / PALABRAS_PETICION)
    salida = palabras_es * 1.9 + segmentos * 6
    return {"Sonnet 5.5": (entrada * 1 + salida * 5) / 1e6, "Haiku 5.5": (entrada * 0.05 + salida * 0.25) / 1e6}


def orden_estado(argv):
    e = calcular_estado(todo="--todo" in argv)
    if "--json" in argv:
        print(json.dumps({k: v for k, v in e.items() if k not in ("listos", "espera")} | {
            "listos": len(e["listos"]), "espera": len(e["espera"])}, ensure_ascii=False, indent=1))
        return
    pags = e["paginas"]
    al_dia = [p for p in pags if not p["faltan"] and p["en"]]
    pend = [p for p in pags if p["faltan"]]
    listas = [p for p in pend if p["listo"]["contenido"]]
    esperan = [p for p in pend if not p["listo"]["contenido"]]
    pal_listas = sum(palabras(v["es"]) for v in e["listos"].values())
    pal_esp = sum(palabras(v["es"]) for v in e["espera"].values())
    int_listo = sum(1 for v in e["listos"].values() if v["zona"] == "interfaz")
    int_espera = sum(1 for v in e["espera"].values() if v["zona"] == "interfaz")
    miles = lambda n: f"{n:,}".replace(",", ".")
    print(f"Versión inglesa de apder.org · {e['fecha']} · regla de {HORAS} h"
          + (" (desactivada con --todo)" if e["todo"] else ""))
    print(f"- Páginas españolas que tendrán versión inglesa: {len(pags)} (Psiconáutica va al original)")
    print(f"- Al día en inglés: {len(al_dia)}")
    print(f"- Con texto por traducir: {len(pend)} → listas {len(listas)} · en espera {len(esperan)}")
    print(f"- LISTO para traducir: {miles(len(e['listos']))} segmentos, ~{miles(pal_listas)} palabras")
    print(f"- En espera (su texto cambió hace menos de {HORAS} h): {miles(len(e['espera']))} segmentos, "
          f"~{miles(pal_esp)} palabras")
    if int_listo or int_espera:
        print(f"- Menú, pie e hilos: {int_listo} segmentos listos · {int_espera} en espera")
    if pal_listas:
        c = coste(pal_listas, len(e["listos"]))
        print(f"- Coste aproximado de lo listo por la API de lotes: Sonnet 5.5 ~{c['Sonnet 5.5']:.2f} $ · "
              f"Haiku 5.5 ~{c['Haiku 5.5']:.2f} $")
    por_seccion = {}
    for p in listas:
        sec = p["ruta"].split("/")[0] if "/" in p["ruta"] else "(portada)"
        por_seccion.setdefault(sec, []).append(p)
    if por_seccion:
        print(f"\nListas ({HORAS} h sin cambios en su texto):")
        for sec, ps in sorted(por_seccion.items(), key=lambda x: min(prioridad(p["ruta"]) for p in x[1])):
            n = sum(p["palabras_faltan"] for p in ps)
            ej = ", ".join(p["ruta"].replace("index.html", "") or "/" for p in ps[:3])
            print(f"  {sec}: {len(ps)} páginas, ~{miles(n)} palabras ({ej}{'…' if len(ps) > 3 else ''})")
    if esperan:
        print("\nEn espera (fecha aproximada en que estarán listas):")
        grupos = {}
        for p in esperan:
            sec = p["ruta"].split("/")[0] if "/" in p["ruta"] else "(portada)"
            grupos.setdefault(sec, []).append(p)
        for sec, ps in sorted(grupos.items(), key=lambda x: min(prioridad(p["ruta"]) for p in x[1])):
            hacia = max(p["listo_hacia"] for p in ps)
            ej = ", ".join(p["ruta"].replace("index.html", "") or "/" for p in ps[:3])
            print(f"  {sec}: {len(ps)} páginas, hacia {hacia} ({ej}{'…' if len(ps) > 3 else ''})")


# ───────────────────────── lotes (chat) e importación

def agrupar(listos, max_palabras):
    """Lotes de segmentos agrupados por página, en orden de prioridad."""
    por_pagina = {}
    for k, v in listos.items():
        rel = "(interfaz común: menú, pie e hilos)" if v["zona"] == "interfaz" else min(v["rutas"], key=prioridad)
        por_pagina.setdefault(rel, {})[k] = v["es"]
    orden = sorted(por_pagina, key=lambda r: (-1, r) if r.startswith("(") else (prioridad(r), r))
    lotes, actual, n = [], [], 0
    for rel in orden:
        trozo = {}
        for k, t in por_pagina[rel].items():
            w = palabras(t)
            if n + w > max_palabras and (actual or trozo):
                if trozo:
                    actual.append({"ruta": rel, "segmentos": trozo})
                    trozo = {}
                lotes.append(actual)
                actual, n = [], 0
            trozo[k] = t
            n += w
        if trozo:
            actual.append({"ruta": rel, "segmentos": trozo})
    if actual:
        lotes.append(actual)
    for lote in lotes:
        for pag in lote:
            pag["titulo"] = titulo_de(pag["ruta"])
    return lotes


def titulo_de(rel):
    f = DOCS / rel
    if not f.is_file():
        return rel
    m = re.search(r"<title>(.*?)</title>", f.read_text(encoding="utf-8", errors="replace"), re.S)
    return html.unescape(m.group(1).strip()) if m else rel


def orden_lotes(argv):
    e = calcular_estado(todo="--todo" in argv)
    if not e["listos"]:
        print("No hay nada listo para traducir.")
        return
    LOTES.mkdir(parents=True, exist_ok=True)
    for viejo in LOTES.glob("lote-*.json"):
        if not viejo.name.endswith(".en.json"):
            viejo.unlink()
    lotes = agrupar(e["listos"], PALABRAS_LOTE)
    for i, lote in enumerate(lotes, 1):
        paginas, claves = ids_cortos(lote)
        datos = {"lote": f"lote-{i:03d}",
                 "respuesta": f"Escribe la traducción en traduccion/lotes/lote-{i:03d}.en.json: un objeto JSON "
                              "{id: traducción} con todos los ids, siguiendo las instrucciones y el glosario.",
                 "instrucciones": INSTRUCCIONES, "glosario": glosario(), "paginas": paginas, "claves": claves}
        (LOTES / f"lote-{i:03d}.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(palabras(t) for lote in lotes for p in lote for t in p["segmentos"].values())
    print(f"{len(lotes)} lotes en traduccion/lotes/ (~{total:,} palabras). Cada uno se traduce en "
          f"lote-NNN.en.json y luego: python3 scripts/ingles.py importar traduccion/lotes/*.en.json".replace(",", "."))


def importar(traducciones, fuentes, modelo):
    """Valida y mete en la memoria. Devuelve (buenas, malas)."""
    mem = leer_memoria()
    buenas, malas = 0, []
    hoy = ahora().strftime("%Y-%m-%d")
    for k, en in traducciones.items():
        es = fuentes.get(k)
        if es is None:
            malas.append((k, "id desconocido"))
            continue
        motivo = valida(es, en)
        if motivo:
            malas.append((k, motivo))
            continue
        mem[k] = {"es": es, "en": ESPACIO.sub(" ", en.strip()), "modelo": modelo, "fecha": hoy}
        buenas += 1
    guardar_memoria(mem)
    return buenas, malas


def orden_importar(argv):
    modelo = "chat"
    if "--modelo" in argv:
        modelo = argv[argv.index("--modelo") + 1]
    archivos = [a for a in argv if a.endswith(".en.json")]
    total_b, total_m = 0, []
    for a in archivos:
        ruta = Path(a)
        fuente = ruta.with_name(ruta.name.replace(".en.json", ".json"))
        lote = json.loads(fuente.read_text(encoding="utf-8"))
        claves = lote["claves"]
        fuentes = {claves[k]: v for p in lote["paginas"] for k, v in p["segmentos"].items()}
        texto = ruta.read_text(encoding="utf-8")
        recibidas = json.loads(texto[texto.find("{"): texto.rfind("}") + 1])
        recibidas = {claves.get(str(k), str(k)): v for k, v in recibidas.items()}
        b, m = importar(recibidas, fuentes, modelo)
        faltan = set(fuentes) - set(recibidas)
        total_b += b
        total_m += m + [(k, "sin traducir") for k in faltan]
        print(f"{ruta.name}: {b} buenas, {len(m)} rechazadas, {len(faltan)} sin traducir")
    for k, motivo in total_m[:20]:
        print(f"  {k}: {motivo}")
    print(f"Total: {total_b} a la memoria. Lo rechazado sigue pendiente y saldrá en el próximo lote.")


# ───────────────────────── API de lotes

def ids_cortos(grupo):
    """Cambia las claves (16 caracteres) por 1, 2, 3… para gastar menos. Devuelve (páginas, {id: clave})."""
    paginas, claves, n = [], {}, 0
    for p in grupo:
        segs = {}
        for k, t in p["segmentos"].items():
            n += 1
            segs[str(n)] = t
            claves[str(n)] = k
        paginas.append({"titulo": p["titulo"], "segmentos": segs})
    return paginas, claves


def peticion_api(custom_id, paginas, modelo, esfuerzo):
    contenido = json.dumps({"paginas": paginas}, ensure_ascii=False)
    params = {
        "model": modelo,
        "max_tokens": 16000,
        "system": [{"type": "text", "text": INSTRUCCIONES + "\n\nGLOSSARY (Spanish → English; notes in Spanish):\n"
                    + glosario(), "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": contenido}],
        "output_config": {"effort": esfuerzo},
    }
    if "sonnet-5-5" in modelo:
        params["thinking"] = {"type": "between_tools"}   # responde sin pensar antes (documentación de Sonnet 5.5)
    elif "haiku-5-5" in modelo:
        params["thinking"] = {"type": "disabled"}
    return {"custom_id": custom_id, "params": params}


def api_cabeceras():
    # APDER_API_KEY: así no se llama ANTHROPIC_API_KEY, que en un entorno de Claude Code haría que
    # toda la sesión se cobrase por la API en vez de por la suscripción.
    clave_api = os.environ.get("APDER_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
    if not clave_api:
        sys.exit("Falta APDER_API_KEY en el entorno. Sin ella, usa `lotes` y traduce en el chat.")
    return {"x-api-key": clave_api, "anthropic-version": "2026-10-21", "content-type": "application/json"}


def orden_api(argv):
    import requests
    cab = api_cabeceras()
    if "--recoger" not in argv:
        if ESTADO_API.exists():
            sys.exit(f"Ya hay un lote enviado ({ESTADO_API.name}). Recógelo: python3 scripts/ingles.py api --recoger")
        modelo = argv[argv.index("--modelo") + 1] if "--modelo" in argv else MODELO
        esfuerzo = argv[argv.index("--esfuerzo") + 1] if "--esfuerzo" in argv else ESFUERZO
        tope = int(argv[argv.index("--max-peticiones") + 1]) if "--max-peticiones" in argv else None
        e = calcular_estado(todo="--todo" in argv)
        if not e["listos"]:
            print("No hay nada listo para traducir.")
            return
        grupos = agrupar(e["listos"], PALABRAS_PETICION)[:tope]
        peticiones, fuentes = [], {}
        for i, g in enumerate(grupos, 1):
            cid = f"p{i:04d}"
            paginas, claves = ids_cortos(g)
            peticiones.append(peticion_api(cid, paginas, modelo, esfuerzo))
            fuentes[cid] = {"claves": claves, "es": {k: v for p in g for k, v in p["segmentos"].items()}}
        r = requests.post("https://api.anthropic.com/v1/messages/batches", headers=cab,
                          json={"requests": peticiones}, timeout=300)
        if r.status_code >= 300:
            sys.exit(f"La API respondió {r.status_code}: {r.text[:500]}")
        lote = r.json()
        ESTADO_API.write_text(json.dumps({"id": lote["id"], "modelo": modelo, "esfuerzo": esfuerzo,
                                          "enviado": ahora().isoformat(), "fuentes": fuentes},
                                         ensure_ascii=False), encoding="utf-8")
        pal = sum(palabras(t) for f in fuentes.values() for t in f["es"].values())
        print(f"Lote enviado: {lote['id']} · {len(peticiones)} peticiones · ~{pal:,} palabras · {modelo} ({esfuerzo})"
              .replace(",", "."))
    estado = json.loads(ESTADO_API.read_text(encoding="utf-8"))
    espera = int(argv[argv.index("--espera") + 1]) if "--espera" in argv else 8
    limite = time.time() + espera * 60
    while True:
        r = requests.get(f"https://api.anthropic.com/v1/messages/batches/{estado['id']}", headers=cab, timeout=60)
        info = r.json()
        if info.get("processing_status") == "ended":
            break
        if time.time() > limite:
            print(f"Aún en proceso ({info.get('request_counts')}). Vuelve a lanzar: python3 scripts/ingles.py api --recoger")
            return
        time.sleep(30)
    r = requests.get(f"https://api.anthropic.com/v1/messages/batches/{estado['id']}/results", headers=cab, timeout=300)
    buenas, malas, fallidas, uso = 0, [], [], {"in": 0, "out": 0}
    for linea in r.text.splitlines():
        if not linea.strip():
            continue
        res = json.loads(linea)
        cid, resultado = res["custom_id"], res["result"]
        if resultado["type"] != "succeeded":
            fallidas.append((cid, resultado["type"]))
            continue
        msg = resultado["message"]
        u = msg.get("usage", {})
        uso["in"] += u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
        uso["out"] += u.get("output_tokens", 0)
        texto = "".join(b.get("text", "") for b in msg["content"] if b.get("type") == "text")
        try:
            datos = json.loads(texto[texto.find("{"): texto.rfind("}") + 1])
        except ValueError:
            fallidas.append((cid, "respuesta sin JSON válido"))
            continue
        f = estado["fuentes"].get(cid, {"claves": {}, "es": {}})
        datos = {f["claves"].get(str(k), str(k)): v for k, v in datos.items()}
        b, m = importar(datos, f["es"], estado["modelo"])
        buenas += b
        malas += m
    ESTADO_API.unlink()
    precio = (1, 5) if "sonnet" in estado["modelo"] else (0.05, 0.25) if "haiku" in estado["modelo"] else (2, 10)
    print(f"Recogido: {buenas} segmentos a la memoria · {len(malas)} rechazados · {len(fallidas)} peticiones fallidas")
    print(f"Uso: {uso['in']:,} tokens de entrada, {uso['out']:,} de salida (~{(uso['in'] * precio[0] + uso['out'] * precio[1]) / 1e6:.2f} $ como máximo)"
          .replace(",", "."))
    for cid, motivo in fallidas[:10]:
        print(f"  {cid}: {motivo}")
    print("Lo rechazado sigue pendiente. Siguiente paso: python3 scripts/ingles.py montar")


# ───────────────────────── montar

def orden_montar(argv):
    solo = argv[argv.index("--solo") + 1] if "--solo" in argv else None   # para pruebas: solo esa carpeta
    mem = leer_memoria()
    rutas = paginas_es()
    psico = originales_psiconautica()
    en_dir = DOCS / "en"
    # qué páginas tendrán versión inglesa: las que ya la tienen y las nuevas con el 60 % traducido
    en = set()
    for rel in rutas:
        if (en_dir / rel).is_file():
            en.add(rel)
            continue
        p = Pagina((DOCS / rel).read_text(encoding="utf-8"), rel)
        tot = sum(palabras(s.texto) for s in p.segs if s.tipo == "tramo" and s.zona == "contenido")
        hechas = sum(palabras(s.texto) for s in p.segs if s.tipo == "tramo" and s.zona == "contenido" and s.clave in mem)
        if tot and hechas / tot >= UMBRAL_NUEVA:
            en.add(rel)
    # Sin el menú y el pie en inglés no se crean páginas nuevas (saldrían con el menú en español)
    portada = Pagina((DOCS / "index.html").read_text(encoding="utf-8"), "index.html")
    menu_falta = [s for s in portada.segs if s.zona == "interfaz" and s.clave not in mem]
    if menu_falta:
        nuevas = {r for r in en if not (en_dir / r).is_file()}
        en -= nuevas
        if nuevas:
            print(f"El menú y el pie aún no están en inglés ({len(menu_falta)} segmentos): no se crean las "
                  f"{len(nuevas)} páginas nuevas hasta que lo estén.")
    montador = Montador(mem, en, psico)
    escritas, coberturas = 0, []
    for rel in sorted(en, key=prioridad):
        if solo and not rel.startswith(solo):
            continue
        salida, cob = montador.montar(rel, (DOCS / rel).read_text(encoding="utf-8"))
        destino = en_dir / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        if not destino.is_file() or destino.read_text(encoding="utf-8") != salida:
            destino.write_text(salida, encoding="utf-8")
            escritas += 1
        coberturas.append((cob, rel))
    borradas = 0
    if en_dir.is_dir() and not solo:
        for f in en_dir.rglob("*.html"):
            rel = f.relative_to(en_dir).as_posix()
            if rel not in en:
                f.unlink()
                borradas += 1
    # buscador inglés: su propio índice con las páginas de en/
    if (en_dir / "buscar" / "index.html").is_file():
        subprocess.run([sys.executable, str(RAIZ / "scripts" / "construir_indice.py"), str(en_dir)], check=False,
                       capture_output=True)
    # selector ES | EN y hreflang en las páginas españolas
    subprocess.run([sys.executable, str(RAIZ / "scripts" / "cabecera.py")], check=False)
    incompletas = sorted(c for c in coberturas if c[0] < 0.999)
    print(f"Páginas en inglés: {len(en)} · escritas o cambiadas: {escritas} · borradas: {borradas}")
    if incompletas:
        print(f"Con parte del texto aún en español: {len(incompletas)}; las que más:")
        for cob, rel in incompletas[:10]:
            print(f"  {rel}: {cob:.1%} en inglés")


def main(argv):
    ordenes = {"estado": orden_estado, "lotes": orden_lotes, "importar": orden_importar, "api": orden_api,
               "montar": orden_montar}
    if not argv or argv[0] not in ordenes:
        print(__doc__)
        sys.exit(1)
    ordenes[argv[0]](argv[1:])


if __name__ == "__main__":
    main(sys.argv[1:])
