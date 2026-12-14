#!/usr/bin/env python3
"""Propuesta de sitemap.xml con todas las páginas indexables de docs/ (también la versión inglesa).

    python3 scripts/sitemap.py              escribe la propuesta en revision/sitemap-propuesta.xml (no se publica)
    python3 scripts/sitemap.py --publicar   escribe docs/sitemap.xml (cambia lo que se pide indexar: lo decide la dirección)

Qué entra: cada página de docs/ con <link rel="canonical"> que apunta a sí misma, sin noindex y sin redirección.
Fecha (<lastmod>): la que ya tenía en docs/sitemap.xml; si es nueva, la del último commit que tocó el archivo.
Orden: primero las direcciones que ya estaban, en su orden, y después las nuevas, por orden alfabético.
Solo biblioteca estándar.
"""
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"
SITIO = "https://apder.org/"


def paginas_indexables():
    for f in sorted(DOCS.rglob("*.html")):
        t = f.read_text(encoding="utf-8", errors="replace")
        if 'http-equiv="refresh"' in t or re.search(r'<meta name="robots" content="[^"]*noindex', t):
            continue
        rel = f.relative_to(DOCS).as_posix()
        propia = SITIO + (rel[:-len("index.html")] if rel.endswith("index.html") else rel)
        m = re.search(r'<link rel="canonical" href="([^"]+)"', t)
        if m and m.group(1) == propia:
            yield propia, rel


def fechas_git():
    """Fecha (AAAA-MM-DD) del último commit que tocó cada archivo de docs/."""
    salida = subprocess.run(["git", "log", "--format=@%cs", "--name-only", "--", "docs"],
                            cwd=RAIZ, capture_output=True, text=True, check=True).stdout
    fechas, actual = {}, None
    for linea in salida.splitlines():
        if linea.startswith("@"):
            actual = linea[1:]
        elif linea.strip() and linea not in fechas:
            fechas[linea] = actual
    return fechas


def main(argv):
    publicar = "--publicar" in argv
    actual = (DOCS / "sitemap.xml").read_text(encoding="utf-8")
    previas = re.findall(r"<loc>\s*([^<]+?)\s*</loc>(?:\s*<lastmod>([^<]+)</lastmod>)?", actual)
    lastmod = {u: f for u, f in previas}
    indexables = dict(paginas_indexables())
    fechas = fechas_git()
    orden = [u for u, _ in previas if u in indexables] + sorted(u for u in indexables if u not in lastmod)
    filas = []
    for u in orden:
        fecha = lastmod.get(u) or fechas.get("docs/" + indexables[u])
        filas.append(f"  <url><loc>{u}</loc>" + (f"<lastmod>{fecha}</lastmod>" if fecha else "") + "</url>")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "\n".join(filas) + "\n</urlset>\n")
    destino = DOCS / "sitemap.xml" if publicar else RAIZ / "revision" / "sitemap-propuesta.xml"
    destino.write_text(xml, encoding="utf-8")
    quitadas = [u for u, _ in previas if u not in indexables]
    nuevas = [u for u in orden if u not in lastmod]
    print(f"{destino.relative_to(RAIZ)}: {len(orden)} direcciones ({len(previas)} en el sitemap actual, "
          f"{len(nuevas)} nuevas, {len(quitadas)} que ya no son indexables)")
    for u in nuevas:
        if "/en/" not in u:
            print("  nueva:", u)
    print(f"  nuevas de la versión inglesa: {sum('/en/' in u for u in nuevas)}")
    for u in quitadas:
        print("  fuera:", u)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
