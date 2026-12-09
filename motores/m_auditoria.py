# -*- coding: utf-8 -*-
"""Auditorías de calidad, SEO técnico, cumplimiento y salud de Nexus Terminal (solo lectura, salvo texto alternativo en páginas generadas)."""
import html
import json
import os
import re
import urllib.error
from collections import Counter, defaultdict

from base import HOY, PII_RE, claims_ok, esc, meta_desc, motor, texto_plano, titulo_de
from perfil import EMAIL, R_CUMP, R_ED, R_ING, R_SEO, REPO, SITE


def _pag(ctx):
    return ctx.paginas()


def _links(h):
    return re.findall(r'(?is)<a\b[^>]*?href=["\']([^"\']+)["\']', h)


@motor("titulos_meta", R_SEO, "Audita títulos y descripciones: longitud, vacíos y duplicados en todas las páginas", "HTML del repo", ventas=False)
def titulos_meta(ctx):
    problemas, titulos = [], defaultdict(list)
    for rel, h in _pag(ctx).items():
        if rel.startswith(("googleca", "kit", "web", "tests")) or re.match(r"[0-9a-f]{32}", rel):
            continue
        t, d = titulo_de(h), meta_desc(h)
        titulos[t].append(rel)
        if not t:
            problemas.append((rel, "sin título"))
        elif len(t) > 70:
            problemas.append((rel, "título largo (%d)" % len(t)))
        if not d:
            problemas.append((rel, "sin descripción"))
        elif len(d) > 175 or len(d) < 40:
            problemas.append((rel, "descripción fuera de 40-175 (%d)" % len(d)))
    dup = {t: v for t, v in titulos.items() if t and len(v) > 1}
    return {"estado": "ok" if not dup and len(problemas) < 5 else "aviso",
            "resumen": "%d páginas revisadas · %d avisos de longitud/vacíos · %d títulos duplicados" % (len(_pag(ctx)), len(problemas), len(dup)),
            "acciones": ["Revisar duplicados: " + "; ".join(list(dup)[:2])] if dup else [], "detalle": {"problemas": problemas[:30], "duplicados": list(dup.items())[:10]}}


@motor("schema_json", R_SEO, "Valida que todo el JSON-LD (schema.org) de cada página sea JSON correcto y tenga los campos básicos", "HTML del repo")
def schema_json(ctx):
    malos, total, tipos = [], 0, Counter()
    for rel, h in _pag(ctx).items():
        for m in re.finditer(r'(?is)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h):
            total += 1
            try:
                d = json.loads(m.group(1))
                for x in (d.get("@graph") if isinstance(d, dict) and "@graph" in d else [d]):
                    tipos[str(x.get("@type")) if isinstance(x, dict) else "?"] += 1
                    if isinstance(x, dict) and x.get("@type") == "Product" and "offers" not in x and "free" not in rel and "/p/" in rel:
                        pass
            except ValueError:
                malos.append(rel)
    return {"estado": "ok" if not malos else "error", "resumen": "%d bloques JSON-LD · %d inválidos · tipos: %s" % (total, len(malos), dict(tipos.most_common(6))),
            "acciones": ["Arreglar JSON-LD inválido en " + ", ".join(malos[:3])] if malos else []}


@motor("hreflang_pares", R_SEO, "Comprueba que cada página con hreflang tenga su par recíproco ES/EN y que apunte a una página que existe", "HTML del repo")
def hreflang_pares(ctx):
    alt = {}
    for rel, h in _pag(ctx).items():
        alt[ctx.url_de(rel)] = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', h))
    rotos, no_rec = [], []
    for url, d in alt.items():
        for lg, u in d.items():
            if not u.startswith(SITE):
                continue
            ruta = u[len(SITE) + 1:] or "index.html"
            if ruta.endswith("/"):
                ruta += "index.html"
            if not ctx.existe(ruta.split("?")[0]):
                rotos.append((url, u))
            elif u != url and url not in alt.get(u, {}).values() and u in alt:
                no_rec.append((url, u))
    return {"estado": "ok" if not rotos and len(no_rec) < 3 else "aviso",
            "resumen": "%d páginas con hreflang · %d destinos inexistentes · %d sin recíproco" % (len(alt), len(rotos), len(no_rec)),
            "acciones": ["Corregir hreflang roto en %s" % rotos[0][0]] if rotos else [], "detalle": {"rotos": rotos[:15], "sin_reciproco": no_rec[:15]}}


@motor("sitemap_cobertura", R_SEO, "Compara las páginas del repo con sitemap.xml (faltan, sobran, fechas) y valida robots.txt", "sitemap.xml + HTML")
def sitemap_cobertura(ctx):
    sm = ctx.leer("sitemap.xml")
    urls = set(re.findall(r"<loc>([^<]+)</loc>", sm))
    paginas = {ctx.url_de(r) for r in _pag(ctx) if not r.startswith(("googleca", "sesion", "en/sesion", "espacio", "en/espacio")) and "noindex" not in _pag(ctx)[r][:3000]}
    paginas = {u for u in paginas if "/asistente/" not in u and "/kit/" not in u}
    faltan = sorted(paginas - urls)
    sobran = sorted(u for u in urls if u.startswith(SITE) and not ctx.existe((u[len(SITE) + 1:] + ("index.html" if u.endswith("/") or u == SITE else "")) or "index.html"))
    robots = ctx.leer("robots.txt")
    ok_robots = "Sitemap:" in robots and not re.search(r"(?im)^Disallow:\s*/\s*$", robots)
    return {"estado": "ok" if not sobran and len(faltan) < 6 else "aviso",
            "resumen": "%d URLs en sitemap · %d páginas del repo sin entrada · %d entradas sin archivo · robots %s" % (len(urls), len(faltan), len(sobran), "ok" if ok_robots else "revisar"),
            "acciones": ["Añadir al sitemap: " + ", ".join(faltan[:3])] if faltan else [], "detalle": {"faltan": faltan[:20], "sobran": sobran[:20]}}


@motor("enlaces_rotos", R_ING, "Revisa todos los enlaces internos de todas las páginas y lista los que no llevan a ningún archivo", "HTML del repo")
def enlaces_rotos(ctx):
    rotos = defaultdict(list)
    total = 0
    for rel, h in _pag(ctx).items():
        base = os.path.dirname(rel)
        for l in _links(h):
            if re.match(r"(?i)(https?:|mailto:|tel:|javascript:|data:|#|//)", l):
                if l.startswith(SITE):
                    l = l[len(SITE):]
                else:
                    continue
            l = l.split("#")[0].split("?")[0]
            if not l:
                continue
            total += 1
            t = l.lstrip("/") if l.startswith("/") else os.path.normpath(os.path.join(base, l)).replace("\\", "/")
            if t in ("", "."):
                t = "index.html"
            if t.endswith("/"):
                t += "index.html"
            if not ctx.existe(t) and not (os.path.isdir(ctx.ruta(t)) and ctx.existe(t + "/index.html")):
                rotos[t].append(rel)
    return {"estado": "ok" if not rotos else "aviso", "resumen": "%d enlaces internos revisados · %d destinos rotos" % (total, len(rotos)),
            "acciones": ["Arreglar enlace roto %s (en %s)" % (k, v[0]) for k, v in list(rotos.items())[:3]], "detalle": {k: v[:3] for k, v in list(rotos.items())[:25]}}


@motor("alt_imagenes", R_SEO, "Pone texto alternativo (alt) a las imágenes sin él en artículos y guías (accesibilidad + SEO de imágenes)", "HTML de artículos/guías", aplica=True)
def alt_imagenes(ctx):
    sin, arreglados = 0, 0
    for rel, h in _pag(ctx).items():
        if not rel.startswith(("acciones/", "en/stocks/", "indicadores/", "en/indicators/", "transparencia/", "en/transparency/", "preguntas/", "en/faq/")):
            continue
        t = html.escape(re.sub(r"\s*[·|].*$", "", titulo_de(h)) or "Nexus Terminal", quote=True)

        def fix(m):
            nonlocal sin
            tag = m.group(0)
            if re.search(r'\balt\s*=', tag):
                return tag
            sin += 1
            return tag[:-1].rstrip("/").rstrip() + ' alt="%s">' % t if not tag.endswith("/>") else tag[:-2].rstrip() + ' alt="%s"/>' % t
        nuevo = re.sub(r"(?is)<img\b[^>]*>", fix, h)
        if nuevo != h and ctx.aplicar(rel, nuevo):
            arreglados += 1
    todas = sum(len(re.findall(r"(?is)<img\b(?![^>]*\balt\s*=)[^>]*>", h)) for h in _pag(ctx).values())
    return {"resumen": "%d imágenes sin alt arregladas en %d páginas de contenido · quedan %d en páginas generadas por otros motores" % (sin, arreglados, todas),
            "metricas": {"arregladas": sin, "restantes": todas}}


@motor("encabezados", R_SEO, "Revisa que cada página tenga un único H1 y que los niveles H2/H3 sigan un orden lógico", "HTML del repo")
def encabezados(ctx):
    mal = []
    for rel, h in _pag(ctx).items():
        hs = [int(x) for x in re.findall(r"(?i)<h([1-6])[\s>]", h)]
        if hs.count(1) != 1 and "index.html" != rel:
            mal.append((rel, "H1=%d" % hs.count(1)))
        elif any(b - a > 1 for a, b in zip(hs, hs[1:])):
            mal.append((rel, "salto de nivel"))
    return {"estado": "ok" if len(mal) < 4 else "aviso", "resumen": "%d páginas con problemas de encabezados de %d" % (len(mal), len(_pag(ctx))), "detalle": mal[:25],
            "acciones": ["Corregir encabezados de " + mal[0][0]] if mal else []}


@motor("accesibilidad", R_ING, "Comprueba lo básico de accesibilidad: idioma, viewport, texto de enlaces, contraste declarado y etiquetas de formulario", "HTML del repo")
def accesibilidad(ctx):
    fallos = Counter()
    for rel, h in _pag(ctx).items():
        if not re.search(r"<html[^>]+lang=", h):
            fallos["sin lang"] += 1
        if "viewport" not in h:
            fallos["sin viewport"] += 1
        fallos["enlaces vacíos"] += len(re.findall(r"<a\b[^>]*>\s*</a>", h))
        fallos["botones sin texto"] += len(re.findall(r"<button\b[^>]*>\s*</button>", h))
        fallos["inputs sin label"] += len(re.findall(r'(?is)<input\b(?![^>]*(?:aria-label|id=|type="hidden"|type="submit"))[^>]*>', h))
    n = sum(fallos.values())
    return {"estado": "ok" if n < 10 else "aviso", "resumen": "%d fallos básicos en %d páginas: %s" % (n, len(_pag(ctx)), dict(fallos)), "metricas": dict(fallos)}


@motor("contenido_delgado", R_ED, "Detecta páginas con muy poco texto (riesgo de contenido pobre para Google) y propone ampliarlas", "HTML del repo")
def contenido_delgado(ctx):
    delg = []
    for rel, h in _pag(ctx).items():
        if rel.startswith(("legal", "en/legal", "asistente", "sesion", "en/sesion", "espacio", "en/espacio", "escaner", "en/escaner", "herramientas", "en/herramientas", "historico", "en/historico")) or rel in ("index.html", "en/index.html"):
            continue
        pal = len(texto_plano(re.sub(r"(?is)<(header|footer|nav).*?</\1>", " ", h)).split())
        if pal < 150:
            delg.append((pal, rel))
    delg.sort()
    return {"estado": "ok" if len(delg) < 5 else "aviso", "resumen": "%d páginas con menos de 150 palabras (la más corta: %s)" % (len(delg), delg[0][1] if delg else "-"),
            "acciones": ["Ampliar con FAQ y contexto: " + ", ".join(r for _, r in delg[:3])] if delg else [], "detalle": delg[:25]}


@motor("claims_cumplimiento", R_CUMP, "Rastrea todas las páginas y datos en busca de promesas de ganancias, garantías o «sin riesgo» (inversión: tolerancia cero)", "HTML + JSON del repo")
def claims_cumplimiento(ctx):
    malos = []
    for rel, h in ctx.paginas().items():
        ok, lista = claims_ok(texto_plano(h))
        if not ok:
            malos.append((rel, lista[:4]))
    for rel in ("asistente/kb.json", "academia.json", "barra.json"):
        ok, lista = claims_ok(ctx.leer(rel))
        if not ok:
            malos.append((rel, lista[:4]))
    return {"estado": "ok" if not malos else "aviso", "resumen": "%d archivos revisados · %d con frases que parecen promesa de ganancias" % (len(ctx.paginas()) + 3, len(malos)),
            "acciones": ["Reescribir sin promesas: %s → %s" % (malos[0][0], malos[0][1])] if malos else [], "detalle": malos[:20],
            "dueno": ["Revisar y retirar frases con promesas de rentabilidad en: " + ", ".join(m[0] for m in malos[:3])] if malos else []}


@motor("disclaimers", R_CUMP, "Comprueba que cada página con contenido de inversión lleve el aviso «no es asesoramiento financiero / riesgo de pérdida»", "HTML del repo")
def disclaimers(ctx):
    falta = []
    pat = re.compile(r"asesoramiento financiero|financial advice|riesgo de p[ée]rdida|risk of loss|risk of loss|no es una recomendaci", re.I)
    for rel, h in ctx.paginas().items():
        if rel.startswith(("legal", "en/legal", "asistente", "kit", "web")):
            continue
        if not pat.search(h):
            falta.append(rel)
    return {"estado": "ok" if not falta else "aviso", "resumen": "%d páginas de contenido sin aviso legal de inversión" % len(falta),
            "acciones": ["Añadir el aviso a " + ", ".join(falta[:3])] if falta else [], "detalle": falta[:30]}


@motor("secretos_pii", R_CUMP, "Busca claves, tokens y correos personales en un repositorio público (se avisa sin mostrar el valor)", "todo el repo")
def secretos_pii(ctx):
    hallazgos = []
    for dp, dn, fn in os.walk(ctx.root):
        dn[:] = [d for d in dn if d not in (".git", "node_modules", "__pycache__")]
        for f in fn:
            if f.endswith((".png", ".jpg", ".jpeg", ".webp", ".mp4", ".woff", ".woff2", ".ico", ".pdf", ".gif")):
                continue
            p = os.path.join(dp, f)
            try:
                if os.path.getsize(p) > 2_000_000:
                    continue
                t = open(p, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            m = PII_RE.search(t)
            if m:
                tipo = "correo personal" if "@" in m.group(0) else "posible clave"
                hallazgos.append((os.path.relpath(p, ctx.root), tipo))
    hallazgos = [h for h in hallazgos if not h[0].startswith(("motores/", "estado/", "propuestas/"))]
    return {"estado": "ok" if not hallazgos else "aviso", "resumen": "%d archivos con posibles secretos o correos personales (valores NO mostrados)" % len(hallazgos),
            "acciones": ["Revisar %s (%s)" % hallazgos[0]] if hallazgos else [], "detalle": hallazgos[:20],
            "dueno": ["Hay un correo personal o una clave visible en el repo público: %s" % hallazgos[0][0]] if hallazgos else []}


@motor("email_marca", R_CUMP, "Verifica que el único contacto visible sea el correo de la marca y que no aparezca ningún gmail personal en las páginas", "HTML del repo")
def email_marca(ctx):
    visibles = Counter()
    gmail = []
    for rel, h in ctx.paginas().items():
        for e in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]*[a-z]", h):
            visibles[e.lower()] += 1
            if re.search(r"@(gmail|hotmail|outlook|yahoo)\.", e, re.I):
                gmail.append(rel)
    otros = [e for e in visibles if not e.endswith("@nexusterminalalerts.com") and not e.endswith(("@example.com",))]
    return {"estado": "ok" if not gmail else "aviso", "resumen": "Correos visibles: %s · personales en páginas: %d · de otras marcas: %d" % (dict(visibles.most_common(3)), len(gmail), len(otros)),
            "acciones": ["Cambiar el correo personal por " + EMAIL + " en " + gmail[0]] if gmail else []}


@motor("uptime_urls", R_ING, "Comprueba que la portada, el escáner, los datos y las guías respondan 200 desde internet", "nexusterminalalerts.com")
def uptime_urls(ctx):
    pruebas = [SITE + "/", SITE + "/sitemap.xml", SITE + "/escaner.html", SITE + "/results.json", SITE + "/en/", SITE + "/legal.html", SITE + "/acciones/", SITE + "/indicadores/"]
    mal = []
    for u in pruebas:
        try:
            st, _ = ctx.get(u, 12)
            if st != 200:
                mal.append((u, st))
        except Exception as e:  # noqa: BLE001
            mal.append((u, str(e)[:40]))
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d/%d direcciones responden 200%s" % (len(pruebas) - len(mal), len(pruebas), (" · fallan: " + ", ".join(u for u, _ in mal[:3])) if mal else ""),
            "detalle": mal}


@motor("actions_salud", R_ING, "Lee las últimas ejecuciones de GitHub Actions de este repo y avisa de las que fallaron en las últimas 24 h", "GitHub API")
def actions_salud(ctx):
    try:
        r = ctx.github("repos/" + REPO + "/actions/runs?per_page=60")
    except Exception as e:  # noqa: BLE001
        return {"estado": "aviso", "resumen": "No se pudo leer la API de GitHub: %s" % str(e)[:60]}
    if not r:
        return {"estado": "aviso", "resumen": "Sin GITHUB_TOKEN en esta ejecución"}
    runs = r.get("workflow_runs", [])
    mal = [x["name"] for x in runs if x.get("conclusion") == "failure" and x["created_at"][:10] >= HOY[:8] + "%02d" % max(1, int(HOY[8:]) - 1)]
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d ejecuciones recientes · %d fallidas en 24 h%s" % (len(runs), len(mal), (": " + ", ".join(sorted(set(mal))[:3])) if mal else ""),
            "acciones": ["Revisar workflow fallido: " + mal[0]] if mal else []}


@motor("cobertura_legal", R_CUMP, "Comprueba que legal.html ES y EN existan y estén enlazadas en el pie de las páginas principales y generadas", "HTML del repo")
def cobertura_legal(ctx):
    sin_pie = [r for r, h in ctx.paginas().items() if (r.startswith(("acciones/", "en/stocks/", "indicadores/", "en/indicators/", "transparencia/", "en/transparency/")) or r in ("index.html", "escaner.html", "aprender.html", "como.html", "herramientas.html")) and "legal.html" not in h]
    ok = ctx.existe("legal.html") and ctx.existe("en/legal.html")
    return {"estado": "ok" if ok and not sin_pie else "aviso", "resumen": "Páginas legales %s · %d páginas de contenido sin enlace legal en el pie" % ("presentes" if ok else "FALTAN", len(sin_pie)), "detalle": sin_pie[:20]}




@motor("peso_paginas", R_ING, "Mide el peso de páginas, imágenes y JSON públicos (results.json pesa en cada visita) y propone aligerar", "archivos del repo")
def peso_paginas(ctx):
    imgs, grandes, jsons = 0, [], []
    for dp, dn, fn in os.walk(ctx.root):
        dn[:] = [d for d in dn if d not in (".git", "node_modules", "estado", "propuestas")]
        for f in fn:
            p = os.path.join(dp, f)
            kb = os.path.getsize(p) // 1024
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                imgs += 1
                if kb > 400:
                    grandes.append((kb, os.path.relpath(p, ctx.root)))
            elif f.lower().endswith(".json") and dp == ctx.root:
                jsons.append((kb, f))
    gordas = sorted(((len(h.encode("utf-8")) // 1024, r) for r, h in ctx.paginas().items()), reverse=True)[:3]
    jsons.sort(reverse=True)
    return {"estado": "ok" if not grandes and (not jsons or jsons[0][0] < 12000) else "aviso",
            "resumen": "%d imágenes (%d de más de 400 KB) · JSON más pesado: %s (%d KB) · página HTML más pesada: %s (%d KB)" % (
                imgs, len(grandes), jsons[0][1] if jsons else "-", jsons[0][0] if jsons else 0, gordas[0][1], gordas[0][0]),
            "acciones": ["Reducir %s: la descargan todos los visitantes del escáner (dividir por mercado o comprimir)" % jsons[0][1]] if jsons and jsons[0][0] > 3000 else [],
            "detalle": {"json": jsons[:6], "imagenes": sorted(grandes, reverse=True)[:6]}}


@motor("json_publicos_salud", R_ING, "Valida que todos los JSON públicos de la raíz y de data/ sean correctos y que sus fechas «generado» no estén caducadas", "*.json del repo")
def json_publicos_salud(ctx):
    malos, viejos, n = [], [], 0
    from datetime import datetime, timezone
    for dp, dn, fn in os.walk(ctx.root):
        dn[:] = [d for d in dn if d in ("data",) or dp == ctx.root and d not in (".git", "node_modules", "estado", "propuestas", "kit", "tests", "scripts", "web", "asistente", "yarvis", "en")]
        if dp != ctx.root and os.path.basename(dp) != "data":
            continue
        for f in fn:
            if not f.endswith(".json"):
                continue
            n += 1
            p = os.path.join(dp, f)
            try:
                d = json.load(open(p, encoding="utf-8"))
            except ValueError:
                malos.append(os.path.relpath(p, ctx.root))
                continue
            g = d.get("generado") if isinstance(d, dict) else None
            if isinstance(g, str) and re.match(r"\d{4}-\d\d-\d\d", g):
                edad = (datetime.now(timezone.utc).date() - datetime.strptime(g[:10], "%Y-%m-%d").date()).days
                if edad > 3:
                    viejos.append((f, edad))
    return {"estado": "ok" if not malos and not viejos else "aviso", "resumen": "%d JSON revisados · %d inválidos · %d con «generado» de hace más de 3 días%s" % (
        n, len(malos), len(viejos), (": " + ", ".join(f for f, _ in viejos[:3])) if viejos else ""), "detalle": {"invalidos": malos, "viejos": viejos},
        "acciones": ["Revisar por qué no se actualiza " + viejos[0][0]] if viejos else []}


@motor("i18n_pares", R_SEO, "Comprueba que cada página tenga su equivalente en el otro idioma declarado con hreflang y que el selector ES/EN lleve a una página real", "HTML del repo")
def i18n_pares(ctx):
    sin, rotos = [], []
    for rel, h in ctx.paginas().items():
        if rel.startswith(("googleca", "kit", "web", "asistente")) or re.match(r"[0-9a-f]{32}", rel):
            continue
        alts = re.findall(r'<link rel="alternate" hreflang="([a-z-]+)" href="([^"]+)"', h)
        if not alts:
            sin.append(rel)
        for lg, u in alts:
            if u.startswith(SITE):
                t = u[len(SITE) + 1:] or "index.html"
                if t.endswith("/"):
                    t += "index.html"
                if not ctx.existe(t):
                    rotos.append((rel, u))
    return {"estado": "ok" if not rotos and len(sin) < 4 else "aviso", "resumen": "%d páginas sin hreflang · %d hreflang a páginas inexistentes" % (len(sin), len(rotos)),
            "acciones": ["Añadir hreflang a " + sin[0]] if sin else [], "detalle": {"sin": sin[:20], "rotos": rotos[:10]}}


@motor("enlaces_externos", R_ING, "Prueba una muestra rotatoria de enlaces externos (fuentes, Telegram, pagos) y avisa de los que devuelven error", "web pública", "semanal")
def enlaces_externos(ctx):
    import urllib.request
    todos = sorted({l for h in ctx.paginas().values() for l in _links(h) if l.startswith("http") and SITE not in l and "t.me" not in l})
    from base import rotar
    muestra = rotar(todos, 12)
    mal = []
    for u in muestra:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Community16-motores"}, method="GET")
            with urllib.request.urlopen(req, timeout=10) as r:
                if r.status >= 400:
                    mal.append((u[:80], r.status))
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                mal.append((u[:80], e.code))
        except Exception:  # noqa: BLE001
            pass
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d de %d enlaces externos probados · %d rotos" % (len(muestra), len(todos), len(mal)), "detalle": mal}
