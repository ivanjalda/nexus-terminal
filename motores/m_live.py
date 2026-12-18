# -*- coding: utf-8 -*-
"""Oleada 150 · cambios que se aplican en vivo en Nexus Terminal (solo contenido informativo, nunca precios ni pagos).
Todo pasa por el filtro de afirmaciones (claims_ok) y lleva el aviso de que no es asesoramiento financiero."""
import email.utils
import json
import re
import statistics
from datetime import datetime, timezone

from base import HOY, claims_ok, esc, motor, texto_plano, titulo_de
from ayudas import corto
from m_contenido import AVISO, TREND, _txt_simbolo, cta_bloque, pagina, sitemap
from perfil import EMAIL, R_CONV, R_ED, R_ING, R_RED, R_SEO, SITE

import m_datos


def _publica(ctx, lang, ruta_es, ruta_en, h1, desc, cuerpo, ld=None):
    p = pagina(ctx, lang, ruta_es, ruta_en, h1, desc, cuerpo, ld)
    if not p:
        return 0
    if not claims_ok(texto_plano(p))[0]:
        return 0
    return ctx.aplicar(ruta_es if lang == "es" else ruta_en, p)


def _art(ld_type, h1, desc, lang):
    return {"@context": "https://schema.org", "@type": ld_type, "headline": h1, "description": desc, "inLanguage": lang, "dateModified": HOY,
            "author": {"@type": "Organization", "name": "Nexus Terminal"}, "publisher": {"@type": "Organization", "name": "Nexus Terminal"}}


def _fresco(ctx, m):
    r = m_datos._res(ctx).get(m) or {}
    return r, m_datos._dias(r.get("dataDate")) <= 5


def _ajusta(t, x, moneda):
    """Cripto: USD tal cual. Divisas: sin moneda (los datos del escáner van redondeados a 2 decimales)."""
    return t if moneda else t.replace(" USD", "")


def _paginas_activo(ctx, mercado, carpeta_es, carpeta_en, titulo_es, titulo_en, moneda, patron, n):
    r, ok = _fresco(ctx, mercado)
    if not ok:
        return {"estado": "aviso", "resumen": "Datos de %s con más de 5 días: no se publican páginas" % mercado}
    lista = [x for x in sorted(r.get("all", []), key=lambda x: -(x.get("avgDollarVolume") or 0))
             if all(x.get(k) is not None for k in ("price", "rsi", "sma20", "sma50", "high20", "low20", "distToHigh", "distToLow", "atrPct", "stopSuggested")) and re.fullmatch(patron, x["symbol"].split(":")[-1])][:n]
    cambios, urls = 0, []
    for lang, carpeta, plural in (("es", carpeta_es, titulo_es), ("en", carpeta_en, titulo_en)):
        filas = []
        for x in lista:
            s = x["symbol"].split(":")[-1]
            a, b, c = _txt_simbolo(x, lang)
            a, b, c = (_ajusta(t, x, moneda) for t in (a, b, c))
            re_es, re_en = "%s/%s.html" % (carpeta_es, s), "%s/%s.html" % (carpeta_en, s)
            if lang == "es":
                h1 = "%s: lectura técnica del último cierre" % s
                desc = "Lectura técnica de %s tras el cierre del %s: tendencia, RSI, medias, máximos, mínimos y volatilidad. Informativo; no es una recomendación." % (s, r.get("dataDate"))
                cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">Datos del cierre del %s. Lectura automática de %s.</p></section><h2>Tendencia y medias</h2><p>%s</p><h2>Impulso (RSI)</h2><p>%s</p>'
                          '<h2>Máximos, mínimos y volatilidad</h2><p>%s</p><h2>Cómo usar esta página</h2><p>Es una descripción automática del último cierre; ningún indicador predice el futuro y por ahora no hemos demostrado que las señales superen al mercado. '
                          'Mira cómo medimos los resultados en la <a href="/transparencia/">página de transparencia</a>.</p><div class="xl"><a href="/escaner.html">Abrir el escáner</a><a href="/indicadores/rsi.html">Qué es el RSI</a>'
                          '<a href="/empezar/">Por dónde empezar</a></div><div class="fine">%s</div>') % (esc(h1), esc(r.get("dataDate")), esc(s), esc(a), esc(b), esc(c), esc(AVISO["es"]))
            else:
                h1 = "%s: technical reading of the latest close" % s
                desc = "Technical reading of %s after the %s close: trend, RSI, averages, highs, lows and volatility. Informational only; not a recommendation." % (s, r.get("dataDate"))
                cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">Data from the %s close. Automatic reading of %s.</p></section><h2>Trend and averages</h2><p>%s</p><h2>Momentum (RSI)</h2><p>%s</p>'
                          '<h2>Highs, lows and volatility</h2><p>%s</p><h2>How to use this page</h2><p>This is an automatic description of the latest close; no indicator predicts the future and so far we have not shown that our signals beat the market. '
                          'See how we measure results on the <a href="/en/transparency/">transparency page</a>.</p><div class="xl"><a href="/en/escaner.html">Open the scanner</a><a href="/en/indicators/rsi.html">What is the RSI</a>'
                          '<a href="/en/start/">Where to start</a></div><div class="fine">%s</div>') % (esc(h1), esc(r.get("dataDate")), esc(s), esc(a), esc(b), esc(c), esc(AVISO["en"]))
            if not moneda:
                cuerpo = cuerpo.replace("Es una descripción automática", "Las cotizaciones del escáner van redondeadas a 2 decimales, así que en pares con precios cercanos a 1 las cifras son aproximadas. Es una descripción automática", 1)
                cuerpo = cuerpo.replace("This is an automatic description", "Scanner quotes are rounded to 2 decimals, so for pairs priced near 1 the figures are approximate. This is an automatic description", 1)
            cambios += _publica(ctx, lang, re_es, re_en, h1, desc, cuerpo, _art("Article", h1, desc, lang))
            urls.append(SITE + "/" + (re_es if lang == "es" else re_en))
            filas.append('<li><a href="/%s">%s</a> · RSI %.0f · %s</li>' % (re_es if lang == "es" else re_en, esc(s), x["rsi"], TREND.get(x.get("trend"), ("—", "—"))[0 if lang == "es" else 1]))
        t = plural
        d = "Lectura técnica automática tras cada cierre. Informativo; no es asesoramiento financiero." if lang == "es" else "Automatic technical reading after each close. Informational; not financial advice."
        cuerpo = '<section class="hero"><h1>%s</h1><p class="lead">%s</p></section><ul>%s</ul><div class="fine">%s</div>' % (esc(t), esc(d), "".join(filas), esc(AVISO[lang]))
        cambios += _publica(ctx, lang, carpeta_es + "/index.html", carpeta_en + "/index.html", t, d, cuerpo)
        urls.append(SITE + "/" + (carpeta_es if lang == "es" else carpeta_en) + "/")
    sitemap(ctx, urls)
    return {"resumen": "%d páginas escritas/actualizadas (%d activos × 2 idiomas + hubs) con el cierre del %s" % (cambios, len(lista), r.get("dataDate")), "metricas": {"activos": len(lista), "paginas": len(urls)}}


@motor("paginas_cripto", R_SEO, "Publica una página (ES/EN) por cada una de las 25 criptomonedas más negociadas del escáner con su lectura técnica del último cierre en USD, solo si los datos están frescos", "results.json", ventas=True, aplica=True)
def paginas_cripto(ctx):
    return _paginas_activo(ctx, "crypto", "cripto", "en/crypto", "Criptomonedas: lectura técnica diaria", "Cryptocurrencies: daily technical reading", "USD", r"[A-Z0-9]{2,8}USD", 25)


@motor("paginas_forex", R_SEO, "Publica una página (ES/EN) por cada uno de los 28 pares de divisas del escáner con su lectura técnica del último cierre, solo si los datos están frescos", "results.json", ventas=True, aplica=True)
def paginas_forex(ctx):
    return _paginas_activo(ctx, "fx", "divisas", "en/forex", "Divisas: lectura técnica diaria de los pares", "Forex: daily technical reading of currency pairs", "", r"[A-Z]{6}", 28)


GLOS = [
    ("Soporte", "Support", "Nivel de precio donde, en el pasado, la bajada se ha frenado. No garantiza que vuelva a hacerlo.", "A price level where declines have stalled in the past. It does not guarantee it will happen again."),
    ("Resistencia", "Resistance", "Nivel donde la subida se ha frenado antes. Puede romperse o respetarse: es una referencia, no una predicción.", "A level where rallies have stalled before. A reference, not a prediction."),
    ("RSI", "RSI", "Indicador de impulso de 0 a 100 que resume las últimas 14 sesiones.", "A 0-100 momentum indicator summarizing the last 14 sessions."),
    ("Media móvil", "Moving average", "Media del precio de cierre de las últimas N sesiones; suaviza el ruido y muestra la tendencia.", "Average closing price of the last N sessions; smooths noise and shows the trend."),
    ("ATR", "ATR", "Rango medio verdadero: cuánto se mueve de media un activo cada día. Mide volatilidad, no dirección.", "Average true range: how much an asset moves on average per day. Measures volatility, not direction."),
    ("Volatilidad", "Volatility", "Cuánto varía el precio. A más volatilidad, más posibilidad de ganar o perder en poco tiempo.", "How much price varies. Higher volatility means bigger swings in both directions."),
    ("Tendencia", "Trend", "Dirección dominante del precio (alcista, bajista o lateral) según sus medias.", "Dominant direction of price (up, down or sideways) based on its averages."),
    ("Stop de referencia", "Reference stop", "Distancia a la que una pérdida se consideraría fuera de lo normal según la volatilidad. Es una referencia educativa, no una orden.", "Distance beyond which a loss would be unusual given volatility. An educational reference, not an order."),
    ("Largo y corto", "Long and short", "Largo: apostar a que sube. Corto: apostar a que baja. Ambos pueden perder dinero.", "Long: positioned for a rise. Short: positioned for a fall. Both can lose money."),
    ("Drawdown", "Drawdown", "Caída desde un máximo hasta el mínimo posterior. Mide cuánto duele lo peor del camino.", "Fall from a peak to the following low. Measures how bad the worst stretch was."),
    ("Exceso sobre el mercado", "Excess over the market", "Diferencia entre lo que rindió una señal y lo que habría rendido el mercado en el mismo periodo.", "Difference between a signal's return and what the market did in the same period."),
    ("Cartera de prueba", "Paper portfolio", "Cartera con dinero ficticio que sigue señales para medir qué habría pasado. No es dinero real.", "A portfolio of fictional money following signals to measure what would have happened. Not real money."),
    ("Amplitud de mercado", "Market breadth", "Cuántos valores suben frente a cuántos bajan. Un índice puede subir con pocos valores tirando.", "How many stocks rise versus fall. An index can rise with only a few stocks pulling."),
    ("Máximo de 20 sesiones", "20-session high", "El precio más alto de las últimas 20 sesiones; referencia de impulso.", "Highest price in the last 20 sessions; a momentum reference."),
    ("Sobrecompra", "Overbought", "Zona de RSI por encima de 70. No significa que vaya a bajar.", "RSI above 70. It does not mean price will fall."),
    ("Sobreventa", "Oversold", "Zona de RSI por debajo de 30. No significa que vaya a subir.", "RSI below 30. It does not mean price will rise."),
    ("Liquidez", "Liquidity", "Facilidad para comprar o vender sin mover el precio. Se mide por volumen negociado.", "How easily you can buy or sell without moving price. Measured by traded volume."),
    ("Apalancamiento", "Leverage", "Operar con más dinero del propio. Multiplica ganancias y pérdidas y puede perder más que lo invertido.", "Trading with more money than your own. Magnifies gains and losses and can lose more than invested."),
    ("Divisa fuerte o débil", "Strong or weak currency", "Divisa que sube o baja frente a la mayoría de las demás en un periodo.", "A currency rising or falling against most others in a period."),
    ("Dato de último cierre", "Latest-close data", "Los datos de Nexus no son en directo: son del último cierre de cada mercado.", "Nexus data is not live: it comes from each market's latest close."),
]


@motor("glosario_trading", R_ED, "Publica /glosario/ y /en/glossary/: 20 términos de análisis técnico explicados sin jerga y con sus límites, con datos estructurados DefinedTermSet (capta búsquedas de principiantes)", "contenido propio", "semanal", ventas=True, aplica=True)
def glosario_trading(ctx):
    n = 0
    for lang in ("es", "en"):
        i = 0 if lang == "es" else 1
        h1 = "Glosario de análisis técnico" if lang == "es" else "Technical analysis glossary"
        desc = "20 términos del análisis técnico explicados con palabras sencillas y con sus límites. Educativo; no es asesoramiento financiero." if lang == "es" else "20 technical analysis terms explained in plain words with their limits. Educational; not financial advice."
        dl = "".join("<dt><b>%s</b></dt><dd>%s</dd>" % (esc(g[i]), esc(g[2 + i])) for g in sorted(GLOS, key=lambda g: g[i].lower()))
        cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">%s</p></section><dl>%s</dl><div class="xl"><a href="%s">%s</a><a href="%s">%s</a></div><div class="fine">%s</div>') % (
            esc(h1), esc(desc), dl, "/escaner.html" if lang == "es" else "/en/escaner.html", "Probar el escáner gratis" if lang == "es" else "Try the free scanner", "/empezar/" if lang == "es" else "/en/start/", "Por dónde empezar" if lang == "es" else "Where to start", esc(AVISO[lang]))
        ld = {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": h1, "inLanguage": lang, "hasDefinedTerm": [{"@type": "DefinedTerm", "name": g[i], "description": g[2 + i]} for g in GLOS]}
        n += _publica(ctx, lang, "glosario/index.html", "en/glossary/index.html", h1, desc, cuerpo, ld)
    sitemap(ctx, [SITE + "/glosario/", SITE + "/en/glossary/"])
    return {"resumen": "Glosario ES/EN %s (%d términos)" % ("actualizado" if n else "al día", len(GLOS)), "metricas": {"terminos": len(GLOS)}}


@motor("mercado_hoy_pagina", R_ED, "Publica /mercado-hoy/ (ES/EN): resumen diario descriptivo de la amplitud de los mercados con el cierre real de cada uno y un historial de los últimos días (contenido que se renueva y se enlaza)", "mercado_hoy.json", ventas=True, aplica=True)
def mercado_hoy_pagina(ctx):
    mh = (ctx.json("mercado_hoy.json", {}) or {}).get("mercados", {})
    if not mh:
        return {"estado": "aviso", "resumen": "Sin mercado_hoy.json"}
    nombres = {"stocks": ("EE. UU.", "U.S."), "es": ("España", "Spain"), "gb": ("Reino Unido", "United Kingdom"), "de": ("Alemania", "Germany"), "fr": ("Francia", "France"), "jp": ("Japón", "Japan")}
    hoy = {}
    for k, v in mh.items():
        a = v.get("amplitud") or {}
        t = (a.get("suben") or 0) + (a.get("bajan") or 0) + (a.get("igual") or 0)
        if t:
            hoy[k] = {"suben_pct": round(100 * a["suben"] / t, 1), "sobre50_pct": round(100 * a["sobre50"] / max(1, a.get("de50") or t), 1), "valores": t, "fecha": v.get("dataDate") or v.get("fecha")}
    if not hoy:
        return {"estado": "aviso", "resumen": "Sin amplitud de mercado utilizable"}
    hist = ctx.json("data/mercado_hoy_historial.json", {}) or {}
    hist[HOY] = hoy
    for f in sorted(hist)[:-30]:
        hist.pop(f)
    ctx.aplicar("data/mercado_hoy_historial.json", json.dumps(hist, ensure_ascii=False, indent=1, sort_keys=True))
    n = 0
    for lang in ("es", "en"):
        i = 0 if lang == "es" else 1
        filas = "".join("<tr><td>%s</td><td>%.0f %%</td><td>%.0f %%</td><td>%d</td></tr>" % (esc(nombres.get(k, (k, k))[i]), d["suben_pct"], d["sobre50_pct"], d["valores"]) for k, d in hoy.items())
        h1 = "Mercado hoy: cuántos valores suben y cuántos bajan" if lang == "es" else "Market today: how many stocks rise and how many fall"
        desc = "Resumen descriptivo de la amplitud de los principales mercados tras el último cierre. Informativo; no es asesoramiento financiero." if lang == "es" else "Descriptive summary of the breadth of the main markets after the latest close. Informational; not financial advice."
        cab = ["Mercado", "Suben", "Sobre su media de 50", "Valores"] if lang == "es" else ["Market", "Rising", "Above 50-session average", "Stocks"]
        previo = sorted(f for f in hist if f != HOY)[-7:]
        histo = "".join("<li>%s: %s</li>" % (f, ", ".join("%s %.0f %%" % (nombres.get(k, (k, k))[i], d["suben_pct"]) for k, d in hist[f].items())) for f in reversed(previo))
        cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">%s</p></section><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>'
                  '<h2>%s</h2><ul>%s</ul><p>%s</p><div class="xl"><a href="%s">%s</a></div><div class="fine">%s</div>') % (
            esc(h1), esc(desc), "".join("<th>%s</th>" % esc(c) for c in cab), filas, "Últimos días" if lang == "es" else "Previous days", histo or "<li>-</li>",
            "Los datos son del último cierre de cada mercado y pueden tener retraso. Que muchos valores suban un día no dice nada sobre el siguiente." if lang == "es" else "Data is from each market's latest close and may be delayed. Many stocks rising one day says nothing about the next.",
            "/escaner.html" if lang == "es" else "/en/escaner.html", "Abrir el escáner" if lang == "es" else "Open the scanner", esc(AVISO[lang]))
        n += _publica(ctx, lang, "mercado-hoy/index.html", "en/market-today/index.html", h1, desc, cuerpo, _art("WebPage", h1, desc, lang))
    sitemap(ctx, [SITE + "/mercado-hoy/", SITE + "/en/market-today/"])
    return {"resumen": "Mercado hoy: %d mercados, historial de %d días" % (len(hoy), len(hist)), "metricas": {"mercados": len(hoy), "dias_historial": len(hist)}}


@motor("ruta_aprendizaje", R_CONV, "Publica /empezar/ y /en/start/: ruta de 5 pasos para principiantes (glosario, RSI, escáner, transparencia, plan Gratis) que convierte visitas nuevas en usuarios del escáner sin prometer resultados", "contenido propio", "semanal", ventas=True, aplica=True)
def ruta_aprendizaje(ctx):
    n = 0
    for lang in ("es", "en"):
        if lang == "es":
            h1, desc = "Por dónde empezar con Nexus Terminal", "Ruta de 5 pasos para aprender a leer un gráfico y probar el escáner gratis. Educativo; no es asesoramiento financiero."
            pasos = [("1. Aprende el vocabulario", "/glosario/", "Glosario de análisis técnico", "Veinte términos en palabras sencillas."), ("2. Entiende el RSI y las medias", "/indicadores/rsi.html", "Qué es el RSI", "Qué mide cada indicador y cuáles son sus límites."),
                     ("3. Abre el escáner", "/escaner.html", "Escáner gratis", "Miles de activos leídos tras cada cierre, sin registro para empezar."), ("4. Mira cómo medimos los resultados", "/transparencia/", "Transparencia", "Aciertos y fallos publicados tal cual, y por ahora no hemos demostrado que superen al mercado."),
                     ("5. Si te sirve, sigue por Telegram", "https://t.me/nexus_terminal_Alerts", "Canal de Telegram", "Aviso diario gratuito. El plan Pro (5 € al mes, sin permanencia) es opcional.")]
        else:
            h1, desc = "Where to start with Nexus Terminal", "A 5-step path to learn to read a chart and try the free scanner. Educational; not financial advice."
            pasos = [("1. Learn the vocabulary", "/en/glossary/", "Technical analysis glossary", "Twenty terms in plain words."), ("2. Understand RSI and averages", "/en/indicators/rsi.html", "What is the RSI", "What each indicator measures and its limits."),
                     ("3. Open the scanner", "/en/escaner.html", "Free scanner", "Thousands of assets read after each close; no sign-up to start."), ("4. See how we measure results", "/en/transparency/", "Transparency", "Hits and misses published as they are; so far we have not shown that they beat the market."),
                     ("5. If it helps, follow on Telegram", "https://t.me/nexus_terminal_Alerts", "Telegram channel", "Free daily notice. The Pro plan (5 EUR per month, no lock-in) is optional.")]
        lis = "".join('<li><h2>%s</h2><p>%s <a href="%s">%s</a></p></li>' % (esc(a), esc(d), b, esc(c)) for a, b, c, d in pasos)
        cuerpo = '<section class="hero"><h1>%s</h1><p class="lead">%s</p></section><ol>%s</ol><div class="fine">%s</div>' % (esc(h1), esc(desc), lis, esc(AVISO[lang]))
        ld = {"@context": "https://schema.org", "@type": "HowTo", "name": h1, "inLanguage": lang, "step": [{"@type": "HowToStep", "name": a, "text": d, "url": SITE + b if b.startswith("/") else b} for a, b, c, d in pasos]}
        n += _publica(ctx, lang, "empezar/index.html", "en/start/index.html", h1, desc, cuerpo, ld)
    sitemap(ctx, [SITE + "/empezar/", SITE + "/en/start/"])
    return {"resumen": "Ruta de aprendizaje ES/EN %s" % ("publicada" if n else "al día")}


@motor("llms_txt", R_SEO, "Publica /llms.txt: mapa corto y veraz de Nexus Terminal para asistentes de IA y buscadores con IA, con sus límites (datos del último cierre, sin ventaja demostrada)", "páginas del repo", "semanal", ventas=True, aplica=True)
def llms_txt(ctx):
    L = ["# Nexus Terminal", "", "> Escáner de análisis técnico de acciones, criptomonedas y divisas con lectura en palabras sencillas y resultados medidos en público. Datos del último cierre, no en directo. Solo informativo: no es asesoramiento financiero y por ahora no hemos demostrado que las señales superen al mercado.", "",
         "Idiomas: español e inglés. Contacto: %s." % EMAIL, "", "## Páginas clave", "- [Escáner gratis](%s/escaner.html)" % SITE, "- [Transparencia: resultados medidos](%s/transparencia/)" % SITE, "- [Preguntas frecuentes](%s/preguntas/)" % SITE,
         "- [Glosario](%s/glosario/)" % SITE, "- [Por dónde empezar](%s/empezar/)" % SITE, "- [Mercado hoy](%s/mercado-hoy/)" % SITE, "- [Prensa](%s/prensa/)" % SITE, "",
         "## Indicadores"]
    for r, h in sorted(ctx.paginas().items()):
        if r.startswith("indicadores/") and r.endswith(".html"):
            L.append("- [%s](%s)" % (re.sub(r"\s*\|.*$", "", titulo_de(h)), ctx.url_de(r)))
    L += ["", "## English", "- [Free scanner](%s/en/escaner.html)" % SITE, "- [Transparency](%s/en/transparency/)" % SITE, "- [FAQ](%s/en/faq/)" % SITE, "- [Glossary](%s/en/glossary/)" % SITE, "- [Where to start](%s/en/start/)" % SITE, "- [Press](%s/en/press/)" % SITE, "",
          "## Más", "- [Mapa del sitio](%s/sitemap.xml)" % SITE, "- [Feed Mercado hoy](%s/feeds/mercado-hoy.xml)" % SITE, ""]
    cambio = ctx.aplicar("llms.txt", "\n".join(L))
    return {"resumen": "llms.txt %s (%d líneas)" % ("actualizado" if cambio else "al día", len(L))}


@motor("pagina_404_recupera", R_ING, "Crea la página 404 de la marca (hoy GitHub muestra una genérica): recupera al visitante perdido con el escáner, la ruta de inicio y el glosario", "repo", "diaria", ventas=True, aplica=True)
def pagina_404_recupera(ctx):
    actual = ctx.leer("404.html", None)
    if actual and "<!--nx:404-->" not in actual:
        return {"estado": "ok", "resumen": "Ya existe una 404 propia; no se toca"}
    cuerpo = ('<section class="hero"><h1>Esta página no existe · Page not found</h1><p class="lead">Puede que el enlace haya cambiado. Estas páginas sí existen. · The link may have changed. These pages do exist.</p></section>'
              '<div class="xl"><a href="/escaner.html">Escáner gratis</a><a href="/empezar/">Por dónde empezar</a><a href="/glosario/">Glosario</a><a href="/transparencia/">Transparencia</a>'
              '<a href="/en/escaner.html">Free scanner</a><a href="/en/start/">Where to start</a><a href="/en/glossary/">Glossary</a></div><div class="fine">%s</div>') % esc(AVISO["es"])
    h = pagina(ctx, "es", "404.html", "en/404.html", "Página no encontrada · Page not found", "Esta página no existe. Escáner gratis, ruta de inicio y glosario de Nexus Terminal.", cuerpo)
    if not h:
        return {"estado": "aviso", "resumen": "No se pudo construir el marco de página"}
    h = re.sub(r'<link rel="canonical"[^>]*>', '<meta name="robots" content="noindex,follow">', h, 1)
    h = re.sub(r'<link rel="alternate" hreflang[^>]*>', "", h)
    h = h.replace("<!DOCTYPE html>", "<!DOCTYPE html><!--nx:404-->", 1)
    cambio = ctx.aplicar("404.html", h)
    return {"resumen": "Página 404 de la marca %s" % ("publicada" if cambio else "al día")}


@motor("rss_mercado_hoy", R_ED, "Publica el feed RSS «Mercado hoy» (feeds/mercado-hoy.xml) a partir del historial diario de amplitud, para lectores RSS, agregadores y buscadores de IA", "data/mercado_hoy_historial.json", ventas=True, aplica=True)
def rss_mercado_hoy(ctx):
    hist = ctx.json("data/mercado_hoy_historial.json", {}) or {}
    items = []
    for f in sorted(hist, reverse=True)[:30]:
        us = (hist[f].get("stocks") or {})
        txt = "Amplitud del cierre: %s %% de los valores de EE. UU. subieron. Descriptivo; no es asesoramiento financiero." % us.get("suben_pct", "-")
        try:
            pub = email.utils.format_datetime(datetime.strptime(f, "%Y-%m-%d").replace(tzinfo=timezone.utc))
        except ValueError:
            pub = ""
        items.append("<item><title>Mercado hoy %s</title><link>%s/mercado-hoy/</link><guid isPermaLink=\"false\">mh-%s</guid><pubDate>%s</pubDate><description>%s</description></item>" % (f, SITE, f, pub, esc(txt)))
    if not items:
        return {"estado": "aviso", "resumen": "Aún sin historial de mercado (se crea con mercado_hoy_pagina)"}
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Nexus Terminal · Mercado hoy</title><link>%s/mercado-hoy/</link>'
           '<description>Resumen diario descriptivo de la amplitud de mercado. Informativo; no es asesoramiento financiero.</description><language>es</language>%s</channel></rss>\n') % (SITE, "".join(items))
    cambio = ctx.aplicar("feeds/mercado-hoy.xml", xml)
    return {"resumen": "Feed RSS con %d entradas %s" % (len(items), "actualizado" if cambio else "al día")}


@motor("pagina_links_bio", R_RED, "Publica /links/ y /en/links/: la página «enlace en la bio» de redes con escáner, transparencia, glosario y Telegram, con UTM por canal (noindex)", "contenido propio", "semanal", ventas=True, aplica=True)
def pagina_links_bio(ctx):
    n = 0
    for lang in ("es", "en"):
        p = "" if lang == "es" else "/en"
        L = [(p + "/escaner.html", "Escáner gratis" if lang == "es" else "Free scanner"), (p + ("/empezar/" if lang == "es" else "/start/"), "Por dónde empezar" if lang == "es" else "Where to start"),
             (p + ("/transparencia/" if lang == "es" else "/transparency/"), "Resultados medidos (transparencia)" if lang == "es" else "Measured results (transparency)"), (p + ("/glosario/" if lang == "es" else "/glossary/"), "Glosario" if lang == "es" else "Glossary"),
             ("https://t.me/nexus_terminal_Alerts", "Canal de Telegram" if lang == "es" else "Telegram channel")]
        DESC = (["Consulta acciones, criptomonedas y divisas con tendencia, RSI y niveles explicados en palabras sencillas.", "Una guía corta para empezar sin experiencia previa, paso a paso.",
                 "Cuántas señales hemos medido y cuántas acertaron, también cuando el resultado es negativo.", "Los términos de análisis técnico en palabras sencillas.", "Avisos y novedades del mercado en el canal público de Telegram."] if lang == "es" else
                ["Check stocks, cryptocurrencies and currencies with trend, RSI and levels explained in plain words.", "A short guide to get started with no prior experience, step by step.",
                 "How many signals we have measured and how many hit, including when the result is negative.", "Technical analysis terms in plain words.", "Alerts and market news on the public Telegram channel."])
        lis = "".join('<li style="margin:14px 0"><a class="btn" href="%s">%s</a><br><span style="color:var(--muted);font-size:.9rem">%s</span></li>' % (
            esc(u + ("?utm_source=bio&utm_medium=social&utm_campaign=links" if u.startswith("/") else "")), esc(t), esc(d)) for (u, t), d in zip(L, DESC))
        h1 = "Nexus Terminal: enlaces" if lang == "es" else "Nexus Terminal: links"
        intro = ("Nexus Terminal es un escáner de análisis técnico que explica cada lectura en palabras sencillas. Aquí tienes los enlaces más útiles para empezar. Es contenido informativo: no recomendamos comprar ni vender."
                 if lang == "es" else "Nexus Terminal is a technical analysis scanner that explains each reading in plain words. Here are the most useful links to get started. It is informational content: we do not recommend buying or selling.")
        pl = "/#planes" if lang == "es" else "/en/#planes"
        pasos_h = "Cómo empezar en tres pasos" if lang == "es" else "Getting started in three steps"
        pasos = (["Abre el escáner gratis y busca un símbolo que conozcas (por ejemplo AAPL o BTC).", "Lee la explicación de cada lectura y consulta el glosario si algún término no te suena.", "Crea tu cuenta gratis para unirte al canal de Telegram; si más adelante quieres el escáner completo y los avisos, mira el plan Pro."]
                 if lang == "es" else ["Open the free scanner and look up a symbol you know (for example AAPL or BTC).", "Read the explanation of each reading and use the glossary if a term is unfamiliar.", "Create your free account to join the Telegram channel; if you later want the full scanner and alerts, look at the Pro plan."])
        cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">%s</p></section><ul style="list-style:none;padding:0">%s</ul><h2>%s</h2><ol>%s</ol>%s<div class="fine">%s</div>') % (
            esc(h1), esc(intro), lis, esc(pasos_h), "".join("<li>%s</li>" % esc(x) for x in pasos), cta_bloque(lang), esc(AVISO[lang]))
        h = pagina(ctx, lang, "links/index.html", "en/links/index.html", h1, "Enlaces de Nexus Terminal: escáner gratis, guía para empezar, resultados en público, glosario y canal de Telegram." if lang == "es" else "Nexus Terminal links: free scanner, getting-started guide, public results, glossary and Telegram channel.", cuerpo)
        if h:
            h = re.sub(r'<link rel="canonical"[^>]*>', '<meta name="robots" content="noindex,follow">', h, 1)
            n += ctx.aplicar("links/index.html" if lang == "es" else "en/links/index.html", h)
    return {"resumen": "Página de enlaces para la bio %s (noindex)" % ("publicada" if n else "al día")}


@motor("kit_prensa_pagina", R_ED, "Publica /prensa/ y /en/press/: ficha de marca para periodistas y socios con hechos verificables (qué es, qué mide, límites, contacto) para ganar enlaces", "contenido propio + results.json", "semanal", ventas=True, aplica=True)
def kit_prensa_pagina(ctx):
    rs = ctx.json("data/rendimiento_senales.json", {}) or {}
    tot = rs.get("total") or {}
    n_act = sum(len((m_datos._res(ctx).get(m) or {}).get("all", [])) for m in m_datos.MERCADOS)
    n = 0
    for lang in ("es", "en"):
        if lang == "es":
            h1, desc = "Prensa: datos sobre Nexus Terminal", "Ficha para periodistas y socios: qué es Nexus Terminal, qué mide, qué límites tiene y cómo contactar."
            hechos = ["Qué es: un escáner de análisis técnico de acciones, criptomonedas y divisas que explica cada lectura en palabras sencillas.", "Datos: del último cierre de cada mercado, no en directo; %d activos en el escáner." % n_act,
                      "Transparencia: publicamos aciertos y fallos de las señales%s. Por ahora no hemos demostrado que superen al mercado." % ((" (%s señales cerradas)" % tot["n"]) if tot.get("n") else ""),
                      "La cartera de prueba usa dinero ficticio y no es una recomendación.", "Precio: plan Gratis y plan Pro de 5 € al mes sin permanencia.", "Contacto de prensa: %s." % EMAIL, "Aviso: contenido informativo; no es asesoramiento financiero."]
        else:
            h1, desc = "Press: facts about Nexus Terminal", "Sheet for journalists and partners: what Nexus Terminal is, what it measures, its limits and how to get in touch."
            hechos = ["What it is: a technical analysis scanner for stocks, cryptocurrencies and currencies that explains each reading in plain words.", "Data: from each market's latest close, not live; %d assets in the scanner." % n_act,
                      "Transparency: we publish hits and misses of our signals%s. So far we have not shown that they beat the market." % ((" (%s closed signals)" % tot["n"]) if tot.get("n") else ""),
                      "The paper portfolio uses fictional money and is not a recommendation.", "Pricing: Free plan and a Pro plan at 5 EUR per month with no lock-in.", "Press contact: %s." % EMAIL, "Notice: informational content; not financial advice."]
        cuerpo = '<section class="hero"><h1>%s</h1><p class="lead">%s</p></section><ul>%s</ul><div class="fine">%s</div>' % (esc(h1), esc(desc), "".join("<li>%s</li>" % esc(x) for x in hechos), esc(AVISO[lang]))
        n += _publica(ctx, lang, "prensa/index.html", "en/press/index.html", h1, desc, cuerpo, _art("AboutPage", h1, desc, lang))
    sitemap(ctx, [SITE + "/prensa/", SITE + "/en/press/"])
    return {"resumen": "Kit de prensa ES/EN %s" % ("publicado" if n else "al día")}


@motor("enlaces_portada", R_SEO, "Añade a la portada ES/EN una franja de enlaces internos a las páginas nuevas (empezar, glosario, mercado hoy, transparencia, prensa) para que Google y los visitantes las encuentren a 1 clic", "index.html + en/index.html", ventas=True, aplica=True)
def enlaces_portada(ctx):
    cambios = 0
    for rel, lang in (("index.html", "es"), ("en/index.html", "en")):
        h = ctx.leer(rel, None)
        if not h or "<footer>" not in h:
            continue
        if lang == "es":
            L = [("/empezar/", "Por dónde empezar"), ("/glosario/", "Glosario"), ("/mercado-hoy/", "Mercado hoy"), ("/cripto/", "Criptomonedas"), ("/divisas/", "Divisas"), ("/transparencia/", "Transparencia"), ("/prensa/", "Prensa")]
        else:
            L = [("/en/start/", "Where to start"), ("/en/glossary/", "Glossary"), ("/en/market-today/", "Market today"), ("/en/crypto/", "Crypto"), ("/en/forex/", "Forex"), ("/en/transparency/", "Transparency"), ("/en/press/", "Press")]
        bloque = '<!--nx:mas--><nav style="text-align:center;padding:14px 12px;font-size:14px">%s</nav><!--/nx:mas-->' % " · ".join('<a href="%s" style="color:inherit;text-decoration:underline">%s</a>' % (u, esc(t)) for u, t in L)
        if "<!--nx:mas-->" in h:
            nuevo = re.sub(r"<!--nx:mas-->.*?<!--/nx:mas-->", lambda m: bloque, h, flags=re.S)
        else:
            nuevo = h.replace("<footer>", bloque + "<footer>", 1)
        cambios += ctx.aplicar(rel, nuevo)
    return {"resumen": "Franja de enlaces internos en la portada %s" % ("actualizada" if cambios else "al día")}
