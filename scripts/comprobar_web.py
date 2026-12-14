#!/usr/bin/env python3
"""Comprobador de la web de APDER (carpeta docs/).

Solo biblioteca estándar. Uso:
    python3 scripts/comprobar_web.py [carpeta_docs] [--json] [--excepciones ARCHIVO]

Sale con 0 si no hay errores y con 1 si los hay. Los avisos no hacen fallar.
Más información en scripts/COMPROBADOR.md.
"""
import argparse
import fnmatch
import json
import posixpath
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

DOMINIO = "apder.org"
PESO_AVISO = 60 * 1024  # bytes por página HTML
DESC_MIN, DESC_MAX = 120, 160
PREFIJOS_IGNORADOS = ("wp-content", "wp-includes")
REL_NO_RECURSO = {"canonical", "alternate", "author", "license", "me", "next", "prev",
                  "help", "search", "shortlink", "bookmark"}
INGLES_PIE = re.compile(
    r"\b(all rights reserved|subscribe|privacy(?: policy)?|terms (?:of use|and conditions)|"
    r"home|contact us|powered by|follow us|read more|copyright)\b", re.I)

REGLAS = {
    "a-enlaces": "Enlaces internos rotos (href/src)",
    "b-h1": "Exactamente un <h1> por página",
    "c-descripcion": f"<meta name=\"description\" presente y de {DESC_MIN} a {DESC_MAX} caracteres",
    "d-idioma": "<html lang=\"es\"> y og:locale es_ES (en docs/en/: lang \"en\" y og:locale en_GB)",
    "e-alt": "Imágenes sin alt (alt vacío = aviso)",
    "f-peso": f"Peso de las páginas HTML (aviso > {PESO_AVISO // 1024} KB) y peso total",
    "g-terceros": "Llamadas a recursos de terceros (css/js/img/fuentes/iframe)",
    "h-wp": "Referencias a wp-content / wp-includes",
    "i-ingles": "Texto en inglés residual en el pie",
    "j-noindex-sitemap": "Páginas noindex (o inexistentes) en sitemap.xml",
    "j-almohadilla": "Enlaces a \"#\" vacíos",
    "k-hilo": "Hilo de cada medicina presente y al día (scripts/hilo.py)",
    "l-anclas": "Enlaces a #anclas que no existen en la página de destino",
    "m-ids": "Atributos id repetidos en la misma página",
    "n-blank": "Enlaces target=\"_blank\" sin rel=\"noopener\" (o noreferrer)",
    "o-json": "Archivos .json de docs/ que no se pueden leer",
    "p-consola": "console.log / debugger olvidados en los .js de docs/",
    "q-enlace-vacio": "Enlaces sin texto ni nombre accesible (aria-label, title o imagen con alt)",
    "r-inyeccion": "Señales de spam o inyección: redirección a otro dominio, código ofuscado, enlaces externos ocultos",
    "s-datos-estructurados": "Datos estructurados (JSON-LD) que no se pueden leer o sin @context de schema.org",
}

# r) inyección o spam: patrones típicos de webs comprometidas
RE_OFUSCADO = re.compile(r"\b(eval|atob|unescape)\s*\(|String\.fromCharCode|document\.write\s*\(")
RE_OCULTO = re.compile(
    r'<(div|span|p|section|font)\b[^>]*style="[^"]*(display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0'
    r'|(left|top|text-indent)\s*:\s*-\d{3,})[^"]*"[^>]*>((?:(?!</\1>).){0,2000}?)</\1>', re.I | re.S)
RE_SCRIPT_EN_LINEA = re.compile(r"<script\b(?![^>]*\bsrc=)(?![^>]*application/ld\+json)[^>]*>(.*?)</script>", re.I | re.S)
RE_JSONLD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)

ATRIBUTOS_RECURSO = {
    "link": ("href",), "script": ("src",), "img": ("src", "srcset"),
    "source": ("src", "srcset"), "iframe": ("src",), "video": ("src", "poster"),
    "audio": ("src",), "embed": ("src",), "object": ("data",), "input": ("src",),
}
URL_CSS = re.compile(r"url\(\s*(['\"]?)(.*?)\1\s*\)|@import\s+(['\"])(.*?)\3", re.I)


def es_interno(host):
    host = (host or "").lower().split(":")[0]
    return host == DOMINIO or host.endswith("." + DOMINIO)


def partir_srcset(valor):
    return [p.strip().split()[0] for p in valor.split(",") if p.strip()]


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.h1 = 0
        self.descripcion = None
        self.og_locale = None
        self.robots = ""
        self.redireccion = False
        self.enlaces = []      # (linea, atributo, url) para comprobar existencia
        self.recursos = []     # (linea, etiqueta, url) para terceros
        self.imagenes = []     # (linea, alt) alt None = sin atributo
        self.almohadillas = []
        self.pie = []
        self.css_inline = []
        self.ids = set()
        self.ids_repetidos = []   # (linea, id)
        self.fragmentos = []      # (linea, url) de <a href> con #ancla
        self.blank = []           # (linea, href) de target=_blank sin noopener
        self.vacios = []          # (linea, href) de <a href> sin texto ni nombre accesible
        self._enlace = None       # [linea, href, tiene_nombre] mientras estamos dentro de un <a href>
        self._pie = 0
        self._oculto = None    # 'script' o 'style' mientras estamos dentro

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v if v is not None else "") for k, v in attrs}
        linea = self.getpos()[0]
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "footer":
            self._pie += 1
        elif tag == "meta":
            nombre = a.get("name", "").lower()
            prop = a.get("property", "").lower()
            if nombre == "description" and self.descripcion is None:
                self.descripcion = a.get("content", "")
            elif nombre == "robots":
                self.robots += " " + a.get("content", "").lower()
            elif prop == "og:locale":
                self.og_locale = a.get("content", "")
            elif (prop or nombre) in ("og:image", "og:url", "twitter:image") and a.get("content", "").strip():
                # tarjetas para compartir: la imagen y la dirección deben existir si son de apder.org
                self.enlaces.append((linea, prop or nombre, a["content"].strip()))
            elif a.get("http-equiv", "").lower() == "refresh":
                self.redireccion = True
                m = re.search(r"url\s*=\s*['\"]?([^'\"]+)", a.get("content", ""), re.I)
                if m:
                    self.enlaces.append((linea, "meta refresh", m.group(1).strip()))
        elif tag == "img":
            self.imagenes.append((linea, a.get("alt")))
        elif tag in ("script", "style"):
            self._oculto = tag
        if tag == "a" and "href" in a:
            con_nombre = any(a.get(k, "").strip() for k in ("aria-label", "aria-labelledby", "title")) \
                or a.get("aria-hidden") == "true"
            self._enlace = [linea, a["href"], con_nombre]
        elif self._enlace and ((tag == "img" and a.get("alt", "").strip())
                               or (tag == "svg" and a.get("aria-label", "").strip())):
            self._enlace[2] = True
        ident = a.get("id", "").strip()
        if tag == "a" and not ident:
            ident = a.get("name", "").strip()
        if ident:
            if ident in self.ids:
                self.ids_repetidos.append((linea, ident))
            self.ids.add(ident)
        if tag == "a" and a.get("target", "").strip().lower() == "_blank":
            rels_a = set(a.get("rel", "").lower().split())
            if not rels_a & {"noopener", "noreferrer"}:
                self.blank.append((linea, a.get("href", "")))
        if tag == "a" and "#" in a.get("href", "") and a["href"].strip() != "#":
            self.fragmentos.append((linea, a["href"].strip()))
        if tag == "a" and "href" in a:
            if a["href"].strip() == "#":
                self.almohadillas.append(linea)
            else:
                self.enlaces.append((linea, "href", a["href"]))
        if tag in ATRIBUTOS_RECURSO:
            rels = set(a.get("rel", "").lower().split())
            for atr in ATRIBUTOS_RECURSO[tag]:
                if atr not in a or (tag == "input" and a.get("type") != "image"):
                    continue
                urls = partir_srcset(a[atr]) if atr == "srcset" else [a[atr]]
                for u in urls:
                    if tag == "link" and rels & REL_NO_RECURSO:
                        # canonical, alternate...: no son recursos, pero sí deben existir si son locales
                        self.enlaces.append((linea, "href", u))
                        continue
                    self.recursos.append((linea, tag, u))
                    self.enlaces.append((linea, atr, u))
        if "style" in a:
            self.css_inline.append((linea, a["style"]))

    def handle_endtag(self, tag):
        if tag == "a" and self._enlace:
            if not self._enlace[2]:
                self.vacios.append((self._enlace[0], self._enlace[1]))
            self._enlace = None
        if tag == "footer" and self._pie:
            self._pie -= 1
        elif tag in ("script", "style") and self._oculto == tag:
            self._oculto = None

    def handle_data(self, data):
        if self._enlace and data.strip() and self._oculto is None:
            self._enlace[2] = True
        if self._oculto == "style":
            self.css_inline.append((self.getpos()[0], data))
        elif self._oculto is None and self._pie:
            self.pie.append((self.getpos()[0], data))


class Comprobador:
    def __init__(self, docs):
        self.docs = docs
        self.hallazgos = []
        self.total_bytes = 0
        self.wp_bytes = 0
        self.fragmentos = []   # (pagina, linea, url) para comprobar al final, con todos los id

    def anota(self, regla, sev, ruta, mensaje, linea=None):
        self.hallazgos.append({"regla": regla, "severidad": sev, "ruta": ruta,
                               "linea": linea, "mensaje": mensaje})

    def ruta(self, f):
        return f.relative_to(self.docs).as_posix()

    def es_wp(self, rel):
        return rel.split("/", 1)[0] in PREFIJOS_IGNORADOS

    def existe(self, destino):
        """destino: ruta POSIX relativa a docs. Carpeta -> index.html."""
        if destino in ("", "."):
            return (self.docs / "index.html").is_file()
        p = self.docs / destino
        if p.is_file():
            return True
        return p.is_dir() and (p / "index.html").is_file()

    def resolver(self, rel_pagina, url):
        """Devuelve ruta relativa a docs, None si no se comprueba, o False si no es resoluble."""
        url = url.strip()
        if not url or url.startswith("#"):
            return None
        partes = urlsplit(url)
        if partes.scheme and partes.scheme not in ("http", "https"):
            return None
        if partes.scheme or url.startswith("//"):
            if not es_interno(partes.hostname):
                return None
            ruta = partes.path or "/"
            base = ""
        elif url.startswith("/"):
            ruta, base = partes.path, ""
        else:
            ruta = partes.path
            base = "" if rel_pagina == "404.html" else posixpath.dirname(rel_pagina)
            if not ruta:
                return None
        ruta = unquote(ruta)
        destino = posixpath.normpath(posixpath.join(base, ruta.lstrip("/") if base == "" else ruta))
        if destino == ".":
            destino = ""
        if destino.startswith(".."):
            return False
        return destino

    def comprobar_html(self, f):
        rel = self.ruta(f)
        datos = f.read_bytes()
        texto = datos.decode("utf-8", errors="replace")
        p = Pagina()
        p.feed(texto)
        p.close()
        redir = p.redireccion
        noindex = "noindex" in p.robots
        ingles = rel.startswith("en/")   # versión inglesa (scripts/ingles.py): otro idioma y descripción solo avisa
        sin_seo = redir or noindex

        # a) enlaces rotos
        vistos = set()
        for linea, atr, url in p.enlaces:
            destino = self.resolver(rel, url)
            if destino is None or (destino, url) in vistos:
                continue
            vistos.add((destino, url))
            if destino is False or not self.existe(destino):
                self.anota("a-enlaces", "error", rel, f"enlace roto ({atr}): {url}", linea)

        # b) h1
        if not redir and p.h1 != 1:
            self.anota("b-h1", "error", rel, f"tiene {p.h1} etiquetas <h1> (debe haber exactamente 1)")

        # c) descripción
        if not sin_seo:
            if p.descripcion is None or not p.descripcion.strip():
                self.anota("c-descripcion", "error", rel, "falta <meta name=\"description\">")
            else:
                n = len(p.descripcion.strip())
                if not DESC_MIN <= n <= DESC_MAX:
                    self.anota("c-descripcion", "aviso" if ingles else "error", rel,
                               f"descripción de {n} caracteres (debe tener de {DESC_MIN} a {DESC_MAX})")

        # d) idioma
        lang = (p.lang or "").lower()
        idioma, locale = ("en", "en_GB") if ingles else ("es", "es_ES")
        if not (lang == idioma or lang.startswith(idioma + "-")):
            self.anota("d-idioma", "error", rel, f"<html lang> es {p.lang!r} (debe ser \"{idioma}\")")
        if not sin_seo and p.og_locale != locale:
            self.anota("d-idioma", "error", rel,
                       f"og:locale es {p.og_locale!r} (debe ser \"{locale}\")" if p.og_locale
                       else f"falta <meta property=\"og:locale\" content=\"{locale}\">")

        # e) alt
        for linea, alt in p.imagenes:
            if alt is None:
                self.anota("e-alt", "error", rel, "<img> sin atributo alt", linea)
            elif not alt.strip():
                self.anota("e-alt", "aviso", rel, "<img alt=\"\"> (válido solo si es decorativa)", linea)

        # f) peso de la página
        if len(datos) > PESO_AVISO:
            self.anota("f-peso", "aviso", rel, f"pesa {len(datos) / 1024:.0f} KB (aviso a partir de {PESO_AVISO // 1024} KB)")

        # g) terceros (recursos, no <a>) e inline CSS
        ext = set()
        for linea, tag, url in p.recursos:
            partes = urlsplit(url.strip())
            if (partes.scheme in ("http", "https") or url.strip().startswith("//")) and not es_interno(partes.hostname):
                clave = (tag, url)
                if clave not in ext:
                    ext.add(clave)
                    self.anota("g-terceros", "error", rel, f"<{tag}> carga {url}", linea)
        for linea, css in p.css_inline:
            for url in self.urls_css(css):
                if self.es_tercero(url) and ("css", url) not in ext:
                    ext.add(("css", url))
                    self.anota("g-terceros", "error", rel, f"CSS en línea carga {url}", linea)

        # h) wp-content / wp-includes
        coincid = [(i + 1, l) for i, l in enumerate(texto.splitlines()) if re.search(r"wp-(content|includes)", l)]
        if coincid:
            n = sum(len(re.findall(r"wp-(?:content|includes)", l)) for _, l in coincid)
            ejemplo = ", ".join(sorted(set(m.group(0) for _, l in coincid
                                         for m in re.finditer(r"wp-(?:content|includes)/[^\s\"'()<>,]{0,50}", l)))[:3])
            self.anota("h-wp", "error", rel, f"{n} referencias a wp-content/wp-includes (p. ej. {ejemplo})", coincid[0][0])

        # i) inglés residual en el pie
        frases = set()
        primera = None
        for linea, t in p.pie:
            for m in INGLES_PIE.finditer(t):
                frases.add(m.group(0).lower())
                primera = primera or linea
        if frases and not ingles:
            self.anota("i-ingles", "error", rel, "texto en inglés en el pie: " + ", ".join(sorted(frases)), primera)

        # j) almohadillas vacías
        for linea in p.almohadillas:
            self.anota("j-almohadilla", "error", rel, "enlace <a href=\"#\"> vacío", linea)

        # m) id repetidos
        for linea, ident in p.ids_repetidos:
            self.anota("m-ids", "error", rel, f"id=\"{ident}\" repetido", linea)

        # r) inyección o spam
        m = re.search(r'http-equiv="refresh"[^>]*content="[^"]*url\s*=\s*([^"\s]+)', texto, re.I)
        if m and urlsplit(m.group(1)).hostname and not es_interno(urlsplit(m.group(1)).hostname):
            self.anota("r-inyeccion", "error", rel, f"redirige a otro dominio: {m.group(1)}")
        for m in RE_SCRIPT_EN_LINEA.finditer(texto):
            o = RE_OFUSCADO.search(m.group(1))
            if o:
                self.anota("r-inyeccion", "error", rel, f"guion en línea con código ofuscado ({o.group(0)})",
                           texto.count("\n", 0, m.start()) + 1)
        for m in RE_OCULTO.finditer(texto):
            for u in re.findall(r'href="(https?://[^"]+)"', m.group(4)):
                if not es_interno(urlsplit(u).hostname):
                    self.anota("r-inyeccion", "error", rel, f"enlace externo dentro de un bloque oculto: {u}",
                               texto.count("\n", 0, m.start()) + 1)

        # s) datos estructurados
        for m in RE_JSONLD.finditer(texto):
            n = texto.count("\n", 0, m.start()) + 1
            try:
                d = json.loads(m.group(1))
            except ValueError as e:
                self.anota("s-datos-estructurados", "error", rel, f"JSON-LD no válido: {e}", n)
                continue
            if "schema.org" not in str(d.get("@context", "") if isinstance(d, dict) else ""):
                self.anota("s-datos-estructurados", "error", rel, "JSON-LD sin @context de schema.org", n)

        # q) enlaces vacíos
        for linea, href in p.vacios:
            self.anota("q-enlace-vacio", "error", rel, f"enlace sin texto ni nombre accesible: {href}", linea)

        # n) target=_blank sin noopener
        for linea, href in p.blank:
            self.anota("n-blank", "error", rel, f"target=\"_blank\" sin rel=\"noopener\": {href}", linea)

        # l) anclas: se guardan y se comprueban al final, cuando se conocen los id de todas las páginas
        if not redir:
            for linea, url in p.fragmentos:
                self.fragmentos.append((rel, linea, url))

        return {"noindex": noindex, "redir": redir, "ids": p.ids}

    @staticmethod
    def urls_css(css):
        for m in URL_CSS.finditer(css):
            yield (m.group(2) if m.group(2) is not None else m.group(4)).strip()

    @staticmethod
    def es_tercero(url):
        if url.startswith("//"):
            url = "https:" + url
        partes = urlsplit(url)
        return partes.scheme in ("http", "https") and not es_interno(partes.hostname)

    def comprobar_css(self, f):
        rel = self.ruta(f)
        texto = f.read_text(encoding="utf-8", errors="replace")
        vistos = set()
        for url in self.urls_css(texto):
            if self.es_tercero(url) and url not in vistos:
                vistos.add(url)
                self.anota("g-terceros", "error", rel, f"CSS carga {url}")
        n = len(re.findall(r"wp-(?:content|includes)", texto))
        if n:
            self.anota("h-wp", "error", rel, f"{n} referencias a wp-content/wp-includes")

    def comprobar_sitemap(self, info):
        sm = self.docs / "sitemap.xml"
        if not sm.is_file():
            self.anota("j-noindex-sitemap", "aviso", "sitemap.xml", "no existe sitemap.xml")
            return
        for loc in re.findall(r"<loc>\s*([^<]+?)\s*</loc>", sm.read_text(encoding="utf-8", errors="replace")):
            partes = urlsplit(loc)
            if not es_interno(partes.hostname):
                continue
            ruta = unquote(partes.path).strip("/")
            if not self.existe(ruta):
                self.anota("j-noindex-sitemap", "error", "sitemap.xml", f"{loc} no existe en docs/")
                continue
            pagina = (ruta + "/index.html") if (self.docs / ruta).is_dir() or ruta == "" else ruta
            pagina = pagina.lstrip("/")
            if info.get(pagina, {}).get("noindex"):
                self.anota("j-noindex-sitemap", "error", "sitemap.xml", f"{loc} es noindex ({pagina}) pero está en el sitemap")

    def pagina_de(self, destino):
        """Ruta relativa a docs -> ruta del archivo HTML que se sirve (carpeta -> index.html)."""
        if destino in ("", "."):
            return "index.html"
        if (self.docs / destino).is_dir():
            return destino.rstrip("/") + "/index.html"
        return destino

    def comprobar_anclas(self, info):
        vistos = set()
        for rel, linea, url in self.fragmentos:
            ancla = unquote(urlsplit(url).fragment)
            if not ancla or ancla == "top" or ancla.startswith(":~:"):
                continue  # #top y los fragmentos de texto los resuelve el navegador sin id
            if url.startswith("#"):
                pagina = rel
            else:
                destino = self.resolver(rel, url)
                if not destino and destino != "":
                    continue  # externo, no resoluble o ya avisado en a-enlaces
                pagina = self.pagina_de(destino)
            datos = info.get(pagina)
            if datos is None or datos.get("redir") or (rel, pagina, ancla) in vistos:
                continue
            vistos.add((rel, pagina, ancla))
            if ancla not in datos["ids"]:
                donde = "en la misma página" if pagina == rel else f"en {pagina}"
                self.anota("l-anclas", "error", rel, f"ancla #{ancla} no existe {donde} ({url})", linea)

    def comprobar_json(self, f):
        try:
            json.loads(f.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError) as e:
            self.anota("o-json", "error", self.ruta(f), f"JSON no válido: {e}")

    def comprobar_js(self, f):
        if f.name.endswith(".min.js"):
            return  # bibliotecas de terceros minimizadas
        o = RE_OFUSCADO.search(f.read_text(encoding="utf-8", errors="replace"))
        if o:
            self.anota("r-inyeccion", "error", self.ruta(f), f"código ofuscado ({o.group(0)})")
        for n, l in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if re.search(r"\bconsole\.(log|debug)\s*\(|^\s*debugger\s*;?\s*$", l):
                self.anota("p-consola", "aviso", self.ruta(f), f"depuración olvidada: {l.strip()[:80]}", n)

    def comprobar_hilo(self):
        """El hilo de cada medicina (scripts/hilo.py): que esté en las páginas que lo llevan y al día."""
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import hilo
            d = hilo.Datos(self.docs)
        except Exception as e:  # noqa: BLE001  el comprobador no se para por el hilo
            self.anota("k-hilo", "aviso", "(scripts/hilo.py)", f"no se pudo comprobar el hilo: {e}")
            return
        arreglo = "lanza python3 scripts/cabecera.py (o scripts/hilo.py)"
        for ruta in sorted(d.duenas):
            rel = ruta + "index.html"
            esperado = d.hilo(rel)
            if not esperado:
                continue
            texto = (self.docs / rel).read_text(encoding="utf-8")
            m = hilo.RE_HILO.search(texto)
            if not m:
                self.anota("k-hilo", "error", rel, f"falta el hilo de la medicina: {arreglo}")
            elif not hilo.RE_HOJA.search(texto):
                self.anota("k-hilo", "error", rel, f"el hilo está, pero falta su hoja hilo.css: {arreglo}")
            elif m.group(0).strip() != esperado.strip():
                self.anota("k-hilo", "aviso", rel, f"el hilo no está al día (enlaces o número de libros): {arreglo}")

    def ejecutar(self):
        info = {}
        for f in sorted(self.docs.rglob("*")):
            if not f.is_file():
                continue
            rel = self.ruta(f)
            tam = f.stat().st_size
            self.total_bytes += tam
            if self.es_wp(rel):
                self.wp_bytes += tam
                continue
            if f.suffix.lower() in (".html", ".htm"):
                info[rel] = self.comprobar_html(f)
            elif f.suffix.lower() == ".css":
                self.comprobar_css(f)
            elif f.suffix.lower() in (".json", ".webmanifest"):
                self.comprobar_json(f)
            elif f.suffix.lower() == ".js":
                self.comprobar_js(f)
        self.comprobar_sitemap(info)
        self.comprobar_anclas(info)
        self.comprobar_hilo()
        self.paginas = len(info)
        resto = self.total_bytes - self.wp_bytes
        self.anota("f-peso", "info", "(docs/)",
                   f"peso total {self.total_bytes / 1048576:.1f} MB "
                   f"(wp-content + wp-includes {self.wp_bytes / 1048576:.1f} MB, resto {resto / 1048576:.1f} MB); "
                   f"{self.paginas} páginas HTML analizadas")


def leer_excepciones(archivo):
    reglas = []
    if archivo and archivo.is_file():
        for n, l in enumerate(archivo.read_text(encoding="utf-8").splitlines(), 1):
            l = l.strip()
            if not l or l.startswith("#"):
                continue
            if "|" not in l:
                print(f"aviso: {archivo}:{n}: línea sin 'regla|ruta', ignorada", file=sys.stderr)
                continue
            r, ruta = (x.strip() for x in l.split("|", 1))
            reglas.append((r, ruta))
    return reglas


def coincide(exc, h):
    r, ruta = exc
    ok_regla = r == "*" or r == h["regla"] or r == h["regla"].split("-")[0]
    return ok_regla and fnmatch.fnmatch(h["ruta"], ruta)


def main(argv=None):
    aqui = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description="Comprueba la web estática de APDER (docs/).")
    ap.add_argument("docs", nargs="?", default=str(aqui.parent / "docs"),
                    help="carpeta a revisar (por defecto ../docs respecto al script)")
    ap.add_argument("--json", action="store_true", help="salida en JSON")
    ap.add_argument("--excepciones", help="archivo regla|ruta (por defecto revision/excepciones-comprobador.txt junto a docs/)")
    args = ap.parse_args(argv)

    docs = Path(args.docs).resolve()
    if not docs.is_dir():
        print(f"No existe la carpeta {docs}", file=sys.stderr)
        return 2
    exc_arch = Path(args.excepciones) if args.excepciones else docs.parent / "revision" / "excepciones-comprobador.txt"
    excepciones = leer_excepciones(exc_arch)

    c = Comprobador(docs)
    c.ejecutar()

    usadas = set()
    finales, descontados = [], []
    for h in c.hallazgos:
        hit = next((e for e in excepciones if h["severidad"] == "error" and coincide(e, h)), None)
        if hit:
            usadas.add(hit)
            descontados.append(h)
        else:
            finales.append(h)
    for e in excepciones:
        if e not in usadas:
            finales.append({"regla": "excepciones", "severidad": "aviso", "ruta": e[1], "linea": None,
                            "mensaje": f"excepción sin uso: {e[0]}|{e[1]}"})

    errores = [h for h in finales if h["severidad"] == "error"]
    avisos = [h for h in finales if h["severidad"] == "aviso"]
    nombre = docs.name

    if args.json:
        print(json.dumps({
            "docs": str(docs), "paginas": c.paginas,
            "peso_total_bytes": c.total_bytes, "peso_wp_bytes": c.wp_bytes,
            "errores": len(errores), "avisos": len(avisos), "descontados": len(descontados),
            "hallazgos": finales,
        }, ensure_ascii=False, indent=2))
        return 1 if errores else 0

    print(f"Comprobador de la web · carpeta {docs} · {c.paginas} páginas HTML analizadas")
    ids = list(REGLAS) + ["excepciones"]
    for rid in ids:
        hs = [h for h in finales if h["regla"] == rid]
        titulo = REGLAS.get(rid, "Excepciones")
        ne = sum(h["severidad"] == "error" for h in hs)
        na = sum(h["severidad"] == "aviso" for h in hs)
        if rid == "excepciones" and not hs:
            continue
        estado = "OK" if not ne and not na else f"{ne} errores, {na} avisos"
        print(f"\n== {rid} · {titulo} → {estado}")
        for h in hs:
            etiqueta = {"error": "ERROR", "aviso": "AVISO", "info": "INFO "}[h["severidad"]]
            donde = h["ruta"] if h["ruta"].startswith("(") else f"{nombre}/{h['ruta']}"
            if h["linea"]:
                donde += f":{h['linea']}"
            print(f"  {etiqueta} {donde} — {h['mensaje']}")
    print(f"\nResumen: {len(errores)} errores, {len(avisos)} avisos"
          + (f", {len(descontados)} errores descontados por {exc_arch.name}" if descontados else ""))
    print("Resultado: " + ("FALLA (hay errores)" if errores else "CORRECTO (sin errores)"))
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
