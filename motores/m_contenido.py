# -*- coding: utf-8 -*-
"""Páginas nuevas de Nexus Terminal que se publican solas (SEO con datos reales y honestidad):
guías de indicadores, páginas por valor con la lectura del último cierre, transparencia de resultados y preguntas frecuentes."""
import html
import json
import re
import statistics

from base import HOY, claims_ok, esc, meta_desc, motor, texto_plano, titulo_de
from perfil import R_DAT, R_ED, R_SEO, SITE
import m_datos

AVISO = {"es": "Nexus Terminal ofrece análisis técnico automático solo con fines informativos. No es asesoramiento financiero ni una recomendación de comprar o vender. Toda inversión conlleva riesgo de pérdida y la rentabilidad pasada no garantiza resultados futuros. Por ahora no hemos demostrado que las señales superen al mercado.",
         "en": "Nexus Terminal offers automated technical analysis for information only. It is not financial advice or a recommendation to buy or sell. All investing carries risk of loss and past performance does not guarantee future results. So far we have not shown that our signals beat the market."}


def _abs(frag, lang):
    def f(m):
        attr, q, url = m.group(1), m.group(2), m.group(3)
        if re.match(r"(https?:|mailto:|#|/|data:|javascript:)", url):
            return m.group(0)
        if lang == "en":
            nuevo = "/" + url[3:] if url.startswith("../") else "/en/" + (url[2:] if url.startswith("./") else url)
        else:
            nuevo = "/" + (url[2:] if url.startswith("./") else url)
        return "%s=%s%s%s" % (attr, q, nuevo, q)
    return re.sub(r"(href|src|action)=([\"'])(.*?)\2", f, frag)


def marco(ctx, lang):
    ref = ctx.leer("escaner-de-acciones-gratis.html" if lang == "es" else "en/free-stock-scanner.html")
    if not ref:
        return None
    estilo = re.search(r"<style>(.*?)</style>", ref, re.S).group(1)
    tema = re.search(r"(<script>\(function\(\)\{var t=\"dark\".*?</script>)", ref, re.S)
    cab = re.search(r"<header>.*?</header>", ref, re.S).group(0)
    pie = ref[ref.index("<footer>"):ref.rindex("</body>")]
    return {"estilo": estilo, "tema": tema.group(1) if tema else "", "cab": _abs(cab, lang), "pie": _abs(pie, lang)}


def pagina(ctx, lang, ruta_es, ruta_en, title, desc, cuerpo, ld=None):
    m = marco(ctx, lang)
    if not m:
        return None
    url_es, url_en = SITE + "/" + ruta_es, SITE + "/" + ruta_en
    # la dirección buena es la carpeta (/prensa/), igual que en el sitemap; /prensa/index.html es un duplicado para Google
    url_es, url_en = [re.sub(r"(^|/)index\.html$", r"\1", u) for u in (url_es, url_en)]
    propio = url_es if lang == "es" else url_en
    cab = re.sub(r'<span class="lang">.*?</span>', ('<span class="lang"><b>ES</b> | <a href="%s" hreflang="en">EN</a></span>' % ("/" + ruta_en)) if lang == "es" else
                 ('<span class="lang"><b>EN</b> | <a href="%s" hreflang="es">ES</a></span>' % ("/" + ruta_es)), m["cab"], flags=re.S)
    lds = '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") if ld else ""
    return ('<!DOCTYPE html>\n<html lang="%s">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">\n<title>%s | Nexus Terminal</title>\n'
            '<meta name="description" content="%s">\n<meta property="og:title" content="%s | Nexus Terminal"><meta property="og:description" content="%s"><meta property="og:type" content="article">'
            '<meta property="og:url" content="%s"><meta property="og:image" content="%s/og-image.jpg"><meta name="twitter:card" content="summary_large_image">\n<link rel="canonical" href="%s">\n'
            '<link rel="alternate" hreflang="es" href="%s"><link rel="alternate" hreflang="en" href="%s"><link rel="alternate" hreflang="x-default" href="%s">\n'
            '<link rel="icon" type="image/png" href="/favicon.png">\n%s\n<style>%s</style>\n%s\n</head>\n<body>\n%s\n<main>\n%s\n</main>\n%s\n</body>\n</html>\n') % (
        lang, esc(title), esc(desc), esc(title), esc(desc), propio, SITE, propio, url_es, url_en, url_es, m["tema"], m["estilo"], lds, cab, cuerpo, m["pie"])


def sitemap(ctx, urls):
    sm = ctx.leer("sitemap.xml")
    falta = [u for u in urls if "<loc>%s</loc>" % u not in sm]
    if falta and "</urlset>" in sm:
        add = "".join("  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (html.escape(u), HOY) for u in falta)
        ctx.aplicar("sitemap.xml", sm.replace("</urlset>", add + "</urlset>"))


def S(h, p):
    return {"h": h, "p": p}


IND = [
 {"id": "rsi", "es": {"slug": "rsi", "h1": "RSI (índice de fuerza relativa): qué mide y cómo leerlo", "title": "RSI: qué mide y cómo leerlo", "desc": "Qué es el RSI, cómo se interpreta por encima de 70 y por debajo de 30 y qué límites tiene, con el criterio que usa el escáner de Nexus Terminal.",
    "intro": "El RSI es un indicador de momento que oscila entre 0 y 100 y resume cuánto han subido o bajado los precios en las últimas 14 sesiones. No predice el futuro: describe lo que ya ha pasado con el impulso del precio.",
    "sec": [S("Cómo se lee", "Por convención, un RSI por encima de 70 indica un impulso alcista muy fuerte (a veces llamado «sobrecompra») y por debajo de 30 un impulso bajista muy fuerte («sobreventa»). Pero en tendencias fuertes un activo puede mantenerse en esas zonas durante semanas."),
            S("Cómo lo usa Nexus", "El escáner calcula el RSI de 14 sesiones con el último cierre y lo combina con la tendencia y la distancia a máximos y mínimos de 20 sesiones. Un RSI extremo no es una señal por sí solo: sirve para entender si el movimiento ya está muy estirado."),
            S("Límites", "El RSI funciona peor en mercados muy laterales o con saltos bruscos de precio. Por eso conviene mirarlo siempre junto a la tendencia y a la volatilidad, y medir en público si las lecturas funcionan, como hacemos en el historial de señales.")],
    "faq": [["¿Qué RSI es «bueno»?", "No hay un valor bueno o malo: 70 y 30 son solo convenciones. Lo importante es el contexto: tendencia, volatilidad y horizonte."], ["¿El RSI sirve para predecir?", "No. Describe el impulso reciente. Medimos en público si sus lecturas anticipan algo, y por ahora no hemos demostrado ventaja."]]},
  "en": {"slug": "rsi", "h1": "RSI (relative strength index): what it measures and how to read it", "title": "RSI: what it measures and how to read it", "desc": "What the RSI is, how to read it above 70 and below 30 and what its limits are, using the criteria of the Nexus Terminal scanner.",
    "intro": "The RSI is a momentum indicator that oscillates between 0 and 100 and summarizes how much prices have risen or fallen over the last 14 sessions. It does not predict the future: it describes what has already happened to price momentum.",
    "sec": [S("How to read it", "By convention, an RSI above 70 shows very strong upward momentum (sometimes called “overbought”) and below 30 very strong downward momentum (“oversold”). In strong trends an asset can stay in those zones for weeks."),
            S("How Nexus uses it", "The scanner calculates the 14-session RSI from the latest close and combines it with the trend and the distance to 20-session highs and lows. An extreme RSI is not a signal by itself: it helps you see whether the move is already stretched."),
            S("Limits", "The RSI works worse in very sideways markets or with sharp price gaps. That is why it should always be read with the trend and volatility, and why we publicly measure whether its readings work, as in our signal history.")],
    "faq": [["What RSI value is “good”?", "There is no good or bad value: 70 and 30 are just conventions. Context matters: trend, volatility and time horizon."], ["Does the RSI predict?", "No. It describes recent momentum. We measure publicly whether its readings anticipate anything, and so far we have not shown an edge."]]}},
 {"id": "sma", "es": {"slug": "medias-moviles", "h1": "Medias móviles (SMA 20 y SMA 50): qué son y para qué sirven", "title": "Medias móviles SMA 20 y SMA 50: qué son", "desc": "Qué es una media móvil simple, qué indican la SMA de 20 y de 50 sesiones y cómo se interpretan sus cruces, con el enfoque de Nexus Terminal.",
    "intro": "Una media móvil simple (SMA) es el promedio del precio de cierre de las últimas N sesiones. Suaviza el ruido diario y permite ver la dirección general de un activo.",
    "sec": [S("SMA 20 y SMA 50", "La media de 20 sesiones refleja la tendencia de corto plazo (aprox. un mes de mercado) y la de 50 la de medio plazo. Si el precio está por encima de ambas y la de 20 sobre la de 50, la tendencia se considera alcista; lo contrario, bajista."),
            S("Los cruces", "Cuando la media corta cruza a la larga se habla de cruce alcista o bajista. Son lecturas retrasadas: confirman un cambio que ya ha empezado y generan falsas alarmas en mercados laterales."),
            S("Cómo lo usa Nexus", "El escáner compara el precio con la SMA 20 y la SMA 50 para clasificar la tendencia y la mide junto al RSI y la volatilidad. Los resultados de esa clasificación se publican en el historial de señales.")],
    "faq": [["¿SMA o EMA?", "La EMA da más peso a los datos recientes; la SMA los pondera igual. Nexus usa SMA por simplicidad y transparencia."], ["¿Un cruce es una señal de compra?", "No. Es una descripción de la tendencia reciente, con retraso. No es una recomendación."]]},
  "en": {"slug": "moving-averages", "h1": "Moving averages (SMA 20 and SMA 50): what they are and what they are for", "title": "Moving averages SMA 20 and SMA 50 explained", "desc": "What a simple moving average is, what the 20- and 50-session SMAs show and how their crossovers are read, with the Nexus Terminal approach.",
    "intro": "A simple moving average (SMA) is the average closing price over the last N sessions. It smooths daily noise and shows the general direction of an asset.",
    "sec": [S("SMA 20 and SMA 50", "The 20-session average reflects the short-term trend (about one month of trading) and the 50-session one the medium term. If price is above both and the 20 is above the 50, the trend is considered up; the opposite, down."),
            S("Crossovers", "When the short average crosses the long one it is called a bullish or bearish crossover. These are lagging readings: they confirm a change that has already started and give false alarms in sideways markets."),
            S("How Nexus uses it", "The scanner compares price with the SMA 20 and SMA 50 to classify the trend and measures it alongside RSI and volatility. The results of that classification are published in the signal history.")],
    "faq": [["SMA or EMA?", "The EMA gives more weight to recent data; the SMA weights all equally. Nexus uses the SMA for simplicity and transparency."], ["Is a crossover a buy signal?", "No. It is a lagging description of the recent trend, not a recommendation."]]}},
 {"id": "atr", "es": {"slug": "atr-volatilidad", "h1": "ATR: cómo medir la volatilidad y dimensionar un stop", "desc": "Qué es el ATR (rango verdadero medio), cómo se usa para medir la volatilidad y por qué ayuda a pensar el tamaño de un stop, sin recomendaciones.",
    "intro": "El ATR (Average True Range) mide cuánto se mueve de media un activo en una sesión, incluyendo los saltos entre cierres. Es una medida de volatilidad, no de dirección.",
    "sec": [S("Qué muestra", "Un ATR de 3 % significa que, de media, el activo se mueve alrededor de un 3 % por sesión. Dos activos con el mismo precio pueden tener volatilidades muy distintas."),
            S("Para qué sirve", "Sirve para comparar activos y para pensar en distancias razonables: un stop demasiado cerca de un activo muy volátil se activará por puro ruido. En Nexus, el «stop sugerido» de cada fila parte del ATR."),
            S("Límites", "El ATR mira el pasado reciente y puede quedarse corto en eventos extremos. No sustituye a una decisión de riesgo propia ni protege de pérdidas.")],
    "faq": [["¿Un ATR alto es bueno o malo?", "Ni bueno ni malo: más volatilidad implica más oportunidad y más riesgo de pérdida a la vez."], ["¿El stop sugerido es una recomendación?", "No. Es una referencia de distancia basada en volatilidad pasada, con fines informativos."]]},
  "en": {"slug": "atr-volatility", "h1": "ATR: how to measure volatility and size a stop", "desc": "What the ATR (average true range) is, how it measures volatility and why it helps think about stop size, without recommendations.",
    "intro": "The ATR (Average True Range) measures how much an asset moves on average in a session, including gaps between closes. It measures volatility, not direction.",
    "sec": [S("What it shows", "An ATR of 3% means the asset moves about 3% per session on average. Two assets at the same price can have very different volatility."),
            S("What it is for", "It helps compare assets and think about reasonable distances: a stop too close on a very volatile asset will trigger from pure noise. In Nexus, the “suggested stop” in each row is based on the ATR."),
            S("Limits", "The ATR looks at the recent past and can fall short in extreme events. It does not replace your own risk decision or protect against losses.")],
    "faq": [["Is a high ATR good or bad?", "Neither: more volatility means more opportunity and more risk of loss at the same time."], ["Is the suggested stop a recommendation?", "No. It is a distance reference based on past volatility, for information only."]]}},
 {"id": "soportes", "es": {"slug": "soportes-y-resistencias", "h1": "Soportes y resistencias: máximos y mínimos de 20 sesiones", "title": "Soportes y resistencias de 20 sesiones", "desc": "Qué son los soportes y resistencias, cómo se aproximan con máximos y mínimos de 20 sesiones y qué señal NO son.",
    "intro": "Un soporte es un nivel donde el precio ha frenado caídas anteriores; una resistencia, un nivel donde ha frenado subidas. Son zonas, no líneas exactas.",
    "sec": [S("Cómo los aproxima Nexus", "El escáner usa el máximo y el mínimo de las últimas 20 sesiones y mide la distancia del precio a cada uno. Un precio muy cerca del máximo de 20 sesiones puede estar «rompiendo» o chocando con su techo reciente."),
            S("Qué hay que tener en cuenta", "Los niveles se rompen con frecuencia. Una ruptura no garantiza continuación, y muchas rupturas fallan. Conviene combinar el nivel con la tendencia y el volumen."),
            S("Por qué medirlo", "Nos interesa saber si estar cerca de máximos o mínimos anticipa algo. Lo medimos en público, y los resultados están en el historial de señales.")],
    "faq": [["¿Qué pasa si el precio rompe un máximo?", "Puede continuar, o puede volver atrás. Ninguna ruptura es garantía de nada."], ["¿Por qué 20 sesiones?", "Es aproximadamente un mes bursátil: un horizonte corto y comprensible."]]},
  "en": {"slug": "support-and-resistance", "h1": "Support and resistance: 20-session highs and lows", "desc": "What support and resistance are, how they are approximated with 20-session highs and lows and what they are NOT a signal of.",
    "intro": "A support is a level where price has stopped earlier declines; a resistance, a level where it has stopped earlier rallies. They are zones, not exact lines.",
    "sec": [S("How Nexus approximates them", "The scanner uses the high and low of the last 20 sessions and measures the distance from price to each. A price very close to its 20-session high may be “breaking out” or hitting its recent ceiling."),
            S("What to keep in mind", "Levels are broken often. A breakout does not guarantee continuation, and many breakouts fail. It helps to combine the level with the trend and volume."),
            S("Why we measure it", "We want to know whether being near highs or lows anticipates anything. We measure it publicly, and the results are in the signal history.")],
    "faq": [["What if price breaks a high?", "It can continue, or it can reverse. No breakout guarantees anything."], ["Why 20 sessions?", "It is roughly one trading month: a short, understandable horizon."]]}},
 {"id": "tendencia", "es": {"slug": "tendencia-alcista-y-bajista", "h1": "Tendencia alcista, bajista o lateral: cómo se clasifica", "title": "Tendencia alcista, bajista o lateral", "desc": "Cómo clasifica Nexus Terminal la tendencia de un activo a partir de precio y medias móviles, y por qué la tendencia no es una predicción.",
    "intro": "La tendencia describe hacia dónde se ha movido el precio en las últimas semanas. Reconocerla ayuda a no ir contra el contexto, pero no garantiza que continúe.",
    "sec": [S("Reglas del escáner", "Tendencia alcista: precio sobre la SMA 20 y la SMA 20 sobre la SMA 50. Bajista: lo contrario. Lateral: mezcla de señales. La «fuerza de la tendencia» mide cuánto se separan precio y medias."),
            S("Qué NO es", "No es una previsión: los mercados cambian de tendencia sin aviso. Una tendencia alcista fuerte puede acabar con una corrección brusca."),
            S("Cómo verificamos", "Anotamos cada señal con su fecha y, tras cinco sesiones, qué hizo el precio frente a la media del mercado. Todo está en el historial público.")],
    "faq": [["¿Qué significa «fuerza de la tendencia»?", "Cuánto se alejan el precio y las medias entre sí, en porcentaje. Más fuerza no significa más probabilidad de acierto."], ["¿La tendencia sirve para operar?", "Es un dato de contexto. Esta web no recomienda operar."]]},
  "en": {"slug": "uptrend-downtrend-sideways", "h1": "Uptrend, downtrend or sideways: how it is classified", "desc": "How Nexus Terminal classifies an asset's trend from price and moving averages, and why a trend is not a prediction.",
    "intro": "A trend describes where price has moved over recent weeks. Recognizing it helps you avoid ignoring context, but it does not guarantee it will continue.",
    "sec": [S("Scanner rules", "Uptrend: price above the SMA 20 and the SMA 20 above the SMA 50. Downtrend: the opposite. Sideways: mixed signals. “Trend strength” measures how far price and averages are apart."),
            S("What it is NOT", "It is not a forecast: markets change trend without warning. A strong uptrend can end in a sharp pullback."),
            S("How we verify", "We log each signal with its date and, five sessions later, what price did versus the market average. Everything is in the public history.")],
    "faq": [["What does “trend strength” mean?", "How far price and the averages are from each other, as a percentage. More strength does not mean a higher chance of being right."], ["Can I trade on trend?", "It is context data. This website does not recommend trading."]]}},
 {"id": "riesgo", "es": {"slug": "gestion-del-riesgo-basica", "h1": "Gestión del riesgo básica: cuánto puede perderse en una operación", "title": "Gestión del riesgo básica por operación", "desc": "Conceptos básicos de gestión del riesgo: tamaño de posición, porcentaje de capital en riesgo y por qué conviene decidirlo antes de operar. Contenido educativo.",
    "intro": "La gestión del riesgo consiste en decidir de antemano cuánto estás dispuesto a perder si una operación sale mal. Es lo que separa una pérdida asumible de una pérdida que daña la cuenta. Contenido educativo; no es asesoramiento.",
    "sec": [S("El capital en riesgo", "Una regla de uso común entre traders es arriesgar solo una pequeña fracción del capital por operación. Cuánto sea esa fracción es una decisión personal que depende de tu situación."),
            S("Tamaño de posición", "Se calcula con la distancia entre la entrada y el stop: capital en riesgo dividido entre esa distancia. Nuestra calculadora de riesgo de la sección Herramientas hace ese cálculo."),
            S("Lo que no se puede evitar", "Los stops no garantizan salir al precio previsto: en saltos bruscos (gaps) la pérdida puede ser mayor. Operar siempre conlleva riesgo de perder capital.")],
    "faq": [["¿Qué porcentaje arriesgar?", "No damos cifras recomendadas: depende de tu situación, tu experiencia y tu tolerancia al riesgo."], ["¿Dónde está la calculadora?", "En la sección Herramientas de esta web, gratis."]]},
  "en": {"slug": "basic-risk-management", "h1": "Basic risk management: how much can be lost in one trade", "title": "Basic risk management per trade", "desc": "Basic risk-management concepts: position size, percentage of capital at risk and why to decide it before trading. Educational content.",
    "intro": "Risk management means deciding in advance how much you are willing to lose if a trade goes wrong. It separates a bearable loss from one that damages the account. Educational content; not advice.",
    "sec": [S("Capital at risk", "A rule commonly used by traders is to risk only a small fraction of capital per trade. How much that fraction is, is a personal decision that depends on your situation."),
            S("Position size", "It is calculated from the distance between entry and stop: capital at risk divided by that distance. Our risk calculator in the Tools section does that math."),
            S("What cannot be avoided", "Stops do not guarantee exiting at the expected price: on sharp gaps the loss can be larger. Trading always carries the risk of losing capital.")],
    "faq": [["What percentage should I risk?", "We do not give recommended figures: it depends on your situation, experience and risk tolerance."], ["Where is the calculator?", "In the Tools section of this website, free."]]}},
]


HUB = {
 "rsi": ("Oscilador de 0 a 100 que resume la fuerza de las subidas y bajadas de las últimas 14 sesiones. Los niveles 70 y 30 son solo convenciones.",
         "Oscillator from 0 to 100 that summarizes the strength of gains and losses over the last 14 sessions. The 70 and 30 levels are conventions only."),
 "sma": ("Promedio del precio de cierre de las últimas 20 o 50 sesiones. Suaviza el ruido y muestra hacia dónde va la tendencia de fondo.",
         "Average of the closing price over the last 20 or 50 sessions. It smooths noise and shows the direction of the underlying trend."),
 "atr": ("Mide cuánto se mueve de media un activo en una sesión. Mide volatilidad, no dirección, y ayuda a pensar en distancias de stop.",
         "Measures how much an asset moves on average in a session. It measures volatility, not direction, and helps think about stop distances."),
 "soportes": ("Zonas donde el precio ha frenado caídas o subidas anteriores. El escáner las aproxima con los máximos y mínimos de 20 sesiones.",
              "Zones where price has stopped earlier declines or rallies. The scanner approximates them with 20-session highs and lows."),
 "tendencia": ("Hacia dónde se ha movido el precio en las últimas semanas: alcista, bajista o lateral. Es contexto, no una previsión.",
               "Where price has moved over recent weeks: uptrend, downtrend or sideways. It is context, not a forecast."),
 "riesgo": ("Decidir de antemano cuánto estás dispuesto a perder en una operación y qué tamaño de posición encaja. Contenido educativo.",
            "Deciding in advance how much you are willing to lose on a trade and what position size fits. Educational content."),
}

HUB_TXT = {
 "es": {"intro": "Un indicador técnico es una fórmula aplicada al precio (y a veces al volumen) para resumir algo concreto: el impulso, la tendencia, la volatilidad o la distancia a un nivel. Ninguno predice el futuro. Sirven para describir con orden lo que el mercado ya ha hecho y para comparar activos con el mismo criterio. Estas seis guías explican los que usa el escáner de Nexus Terminal, con sus límites.",
        "cuando": "Cómo se combinan",
        "cuando_p": ["Un indicador aislado cuenta poco. Una forma ordenada de leer un activo es empezar por la tendencia (medias móviles), mirar después el impulso (RSI), situar el precio respecto a sus máximos y mínimos recientes (soportes y resistencias) y terminar con la volatilidad (ATR) para entender cuánto suele moverse.",
                     "El último paso no es un indicador, sino una decisión tuya: cuánto capital estás dispuesto a arriesgar. Por eso la guía de gestión del riesgo va incluida en la serie y la calculadora de riesgo está en Herramientas."],
        "orden": "Por dónde empezar", "orden_l": ["Si empiezas de cero: el glosario con los términos básicos y la guía «por dónde empezar».", "Si ya conoces lo básico: prueba el escáner gratis y mira cómo se ve cada indicador en un activo real.", "Si quieres comprobar si funciona: el historial de señales y la página de transparencia muestran aciertos y fallos medidos, también los negativos."],
        "faq": [("¿Qué indicador es el mejor?", "Ninguno es el mejor. Cada uno mide algo distinto y todos fallan en algún tipo de mercado. Conviene combinar pocos y conocer sus límites."),
                ("¿Los indicadores predicen el precio?", "No. Resumen el pasado reciente. Nexus Terminal mide en público si sus lecturas anticipan algo y, por ahora, no hemos demostrado que superen al mercado."),
                ("¿Necesito pagar para aprender esto?", "No. Las guías, el glosario, las herramientas y el escáner básico son gratis. Pro añade el escáner completo y los avisos.")]},
 "en": {"intro": "A technical indicator is a formula applied to price (and sometimes volume) to summarize something specific: momentum, trend, volatility or distance to a level. None of them predicts the future. They describe in an orderly way what the market has already done and let you compare assets with the same yardstick. These six guides explain the ones the Nexus Terminal scanner uses, along with their limits.",
        "cuando": "How they fit together",
        "cuando_p": ["A single indicator tells you little. An orderly way to read an asset is to start with the trend (moving averages), then look at momentum (RSI), place the price against its recent highs and lows (support and resistance) and finish with volatility (ATR) to understand how much it usually moves.",
                     "The last step is not an indicator but your own decision: how much capital you are willing to risk. That is why the risk management guide is part of the series and the risk calculator is in Tools."],
        "orden": "Where to start", "orden_l": ["If you are starting from zero: the glossary with the basic terms and the “where to start” guide.", "If you know the basics: try the free scanner and see how each indicator looks on a real asset.", "If you want to check whether it works: the signal history and the transparency page show measured hits and misses, including the negative ones."],
        "faq": [("Which indicator is the best?", "None is the best. Each measures something different and all of them fail in some kind of market. It is better to combine a few and know their limits."),
                ("Do indicators predict price?", "No. They summarize the recent past. Nexus Terminal measures publicly whether its readings anticipate anything and, so far, we have not shown that they beat the market."),
                ("Do I need to pay to learn this?", "No. The guides, the glossary, the tools and the basic scanner are free. Pro adds the full scanner and alerts.")]},
}

CTA_TXT = {
 "es": ("Pruébalo con datos reales", "Abre el escáner y mira estos indicadores sobre acciones, criptomonedas y divisas. La cuenta gratis no cuesta nada y te da acceso al canal de alertas por Telegram; Pro añade el escáner completo y los avisos.",
        "Crear cuenta gratis", "Ver planes: Gratis y Pro", "Abrir el escáner gratis"),
 "en": ("Try it with real data", "Open the scanner and see these indicators on stocks, cryptocurrencies and currencies. The free account costs nothing and gives you access to the alerts channel on Telegram; Pro adds the full scanner and alerts.",
        "Create a free account", "See plans: Free and Pro", "Open the free scanner"),
}


def cta_bloque(lang):
    """Llamada a la acción con SOLO enlaces ya existentes en la web: Telegram/cuenta gratis, planes (#planes) y escáner."""
    t, p, b1, b2, b3 = CTA_TXT[lang]
    pl = "/#planes" if lang == "es" else "/en/#planes"
    esc_ = "/escaner.html" if lang == "es" else "/en/escaner.html"
    return ('<section class="pl pro" style="margin:32px 0 8px;max-width:860px"><b>Nexus Terminal</b><h2 style="margin:6px 0 8px">%s</h2><p style="margin:0 0 16px;color:var(--muted)">%s</p>'
            '<div class="btns"><a class="btn gold" href="https://t.me/nexus_terminal_Alerts" target="_blank" rel="noopener" data-acc="telegram">%s</a><a class="btn ghost" href="%s">%s</a><a class="btn ghost" href="%s">%s</a></div></section>') % (
        esc(t), esc(p), esc(b1), pl, esc(b2), esc_, esc(b3))


@motor("indicadores_hub", R_ED, "Publica las guías de indicadores (RSI, medias, ATR, soportes, tendencia, riesgo) ES/EN con FAQ y datos estructurados, enlazadas al escáner", "contenido educativo propio",
       ventas=True, aplica=True)
def indicadores_hub(ctx):
    urls, n = [], 0
    for lang, d1 in (("es", "indicadores"), ("en", "en/indicators")):
        idx = []
        for it in IND:
            L = it[lang]
            ruta = "%s/%s.html" % (d1, L["slug"])
            otra_l = "en" if lang == "es" else "es"
            ruta_es = "indicadores/%s.html" % it["es"]["slug"]
            ruta_en = "en/indicators/%s.html" % it["en"]["slug"]
            secs = "".join("<h2>%s</h2><p>%s</p>" % (esc(s["h"]), esc(s["p"])) for s in L["sec"])
            faq = '<h2>%s</h2><div class="faq">%s</div>' % ("Preguntas frecuentes" if lang == "es" else "Frequently asked questions", "".join("<details><summary>%s</summary><p>%s</p></details>" % (esc(q), esc(a)) for q, a in L["faq"]))
            otros = "".join('<a href="/%s/%s.html">%s</a>' % (d1, x[lang]["slug"], esc(x[lang]["h1"].split(":")[0])) for x in IND if x["id"] != it["id"])
            cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">%s</p></section>%s%s<h2>%s</h2><div class="xl"><a href="/%s">%s</a>%s<a href="/%s">%s</a></div>%s<div class="fine">%s</div>') % (
                esc(L["h1"]), esc(L["intro"]), secs, faq, "Sigue explorando" if lang == "es" else "Keep exploring", "escaner.html" if lang == "es" else "en/escaner.html",
                "Ver el escáner" if lang == "es" else "Open the scanner", otros, "historico.html" if lang == "es" else "en/historico.html", "Historial de señales" if lang == "es" else "Signal history", cta_bloque(lang), esc(AVISO[lang]))
            ld = {"@context": "https://schema.org", "@graph": [{"@type": "Article", "headline": L["h1"], "description": L["desc"], "inLanguage": lang, "dateModified": HOY,
                  "author": {"@type": "Organization", "name": "Nexus Terminal"}, "publisher": {"@type": "Organization", "name": "Nexus Terminal", "logo": {"@type": "ImageObject", "url": SITE + "/logo.png"}}},
                  {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in L["faq"]]}]}
            p = pagina(ctx, lang, ruta_es, ruta_en, L.get("title", L["h1"]), L["desc"], cuerpo, ld)
            if p is None:
                return {"estado": "aviso", "resumen": "No se pudo leer la página de referencia para el diseño"}
            if claims_ok(texto_plano(p))[0]:
                n += ctx.aplicar(ruta, p)
            urls.append(SITE + "/" + ruta)
            idx.append('<a href="/%s">%s</a>' % (ruta, esc(L["h1"].split(":")[0])))
        hub_es, hub_en = "indicadores/index.html", "en/indicators/index.html"
        titulo = "Guías de indicadores técnicos" if lang == "es" else "Technical indicator guides"
        desc = "RSI, medias móviles, ATR, soportes y resistencias, tendencia y gestión del riesgo, explicados sin humo." if lang == "es" else "RSI, moving averages, ATR, support and resistance, trend and risk management, explained without hype."
        T = HUB_TXT[lang]
        i_ = 0 if lang == "es" else 1
        tarjetas = "".join('<div class="pl"><h3 style="margin:0 0 6px"><a href="/%s/%s.html" style="text-decoration:none">%s</a></h3><p style="margin:0;color:var(--muted)">%s</p></div>' % (
            d1, it[lang]["slug"], esc(it[lang]["h1"].split(":")[0]), esc(HUB[it["id"]][i_])) for it in IND)
        glos, emp, trans, herr = (("/glosario/", "/empezar/", "/transparencia/", "/herramientas.html") if lang == "es" else ("/en/glossary/", "/en/start/", "/en/transparency/", "/en/herramientas.html"))
        etq = (("Glosario", "Por dónde empezar", "Transparencia", "Herramientas gratis", "Escáner gratis", "Historial de señales") if lang == "es" else ("Glossary", "Where to start", "Transparency", "Free tools", "Free scanner", "Signal history"))
        esc_, hist = ("/escaner.html", "/historico.html") if lang == "es" else ("/en/escaner.html", "/en/historico.html")
        enl = '<div class="xl"><a href="%s">%s</a><a href="%s">%s</a><a href="%s">%s</a><a href="%s">%s</a><a href="%s">%s</a><a href="%s">%s</a></div>' % (
            glos, etq[0], emp, etq[1], trans, etq[2], herr, etq[3], esc_, etq[4], hist, etq[5])
        faq = '<h2>%s</h2><div class="faq">%s</div>' % ("Preguntas frecuentes" if lang == "es" else "Frequently asked questions", "".join("<details><summary>%s</summary><p>%s</p></details>" % (esc(q), esc(a)) for q, a in T["faq"]))
        cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">%s</p></section><p>%s</p><h2>%s</h2><div class="g">%s</div><h2>%s</h2>%s<h2>%s</h2><ul>%s</ul>%s%s%s%s<div class="fine">%s</div>') % (
            esc(titulo), esc(desc), esc(T["intro"]), ("Las %d guías" if lang == "es" else "The %d guides") % len(IND), tarjetas, esc(T["cuando"]), "".join("<p>%s</p>" % esc(x) for x in T["cuando_p"]), esc(T["orden"]),
            "".join("<li>%s</li>" % esc(x) for x in T["orden_l"]), enl, faq, cta_bloque(lang), "", esc(AVISO[lang]))
        ld = {"@context": "https://schema.org", "@graph": [{"@type": "CollectionPage", "name": titulo, "description": desc, "inLanguage": lang},
              {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in T["faq"]]}]}
        p = pagina(ctx, lang, hub_es, hub_en, titulo, desc, cuerpo, ld)
        if claims_ok(texto_plano(p))[0]:
            n += ctx.aplicar(hub_es if lang == "es" else hub_en, p)
        urls.append(SITE + "/" + (hub_es if lang == "es" else hub_en).replace("index.html", ""))
    sitemap(ctx, urls)
    return {"resumen": "%d guías de indicadores ES/EN publicadas (%d nuevas o cambiadas), con FAQ y enlaces al escáner" % (len(urls), n), "metricas": {"paginas": len(urls)}}


TREND = {"alcista": ("alcista", "uptrend"), "bajista": ("bajista", "downtrend"), "lateral": ("lateral", "sideways")}


def _txt_simbolo(x, lang):
    t = TREND.get(x.get("trend"), ("sin tendencia clara", "no clear trend"))[0 if lang == "es" else 1]
    rsi = x["rsi"]
    if lang == "es":
        zona = "por encima de 70 (impulso alcista muy fuerte)" if rsi > 70 else "por debajo de 30 (impulso bajista muy fuerte)" if rsi < 30 else "en zona intermedia (30-70)"
        a = "El último cierre analizado fue de %.2f USD. La tendencia se clasifica como %s: el precio está %s su media de 20 sesiones (%.2f) y la de 20 está %s la de 50 (%.2f)." % (
            x["price"], t, "sobre" if x["price"] > x["sma20"] else "bajo", x["sma20"], "sobre" if x["sma20"] > x["sma50"] else "bajo", x["sma50"])
        b = "El RSI de 14 sesiones es %.1f, %s. Esto describe el impulso reciente; no predice lo que hará el precio." % (rsi, zona)
        c = "El máximo de las últimas 20 sesiones es %.2f (el precio está a un %.1f %% por debajo) y el mínimo es %.2f (el precio está un %.1f %% por encima). La volatilidad media diaria (ATR) es del %.1f %%, y a partir de ella el escáner calcula una distancia de referencia para un stop de %.2f USD, solo como información." % (
            x["high20"], x["distToHigh"], x["low20"], x["distToLow"], x["atrPct"], x["stopSuggested"])
        return a, b, c
    zona = "above 70 (very strong upward momentum)" if rsi > 70 else "below 30 (very strong downward momentum)" if rsi < 30 else "in the middle zone (30-70)"
    a = "The latest close analyzed was %.2f USD. The trend is classified as %s: price is %s its 20-session average (%.2f) and the 20-session is %s the 50-session (%.2f)." % (
        x["price"], t, "above" if x["price"] > x["sma20"] else "below", x["sma20"], "above" if x["sma20"] > x["sma50"] else "below", x["sma50"])
    b = "The 14-session RSI is %.1f, %s. This describes recent momentum; it does not predict what price will do." % (rsi, zona)
    c = "The 20-session high is %.2f (price is %.1f%% below it) and the low is %.2f (price is %.1f%% above it). Average daily volatility (ATR) is %.1f%%, and from it the scanner computes a reference stop distance of %.2f USD, for information only." % (
        x["high20"], x["distToHigh"], x["low20"], x["distToLow"], x["atrPct"], x["stopSuggested"])
    return a, b, c


@motor("paginas_simbolos", R_SEO, "Publica una página por cada uno de los 40 valores más líquidos de EE. UU. (ES/EN) con su lectura técnica del último cierre, solo si los datos están frescos", "results.json",
       ventas=True, aplica=True)
def paginas_simbolos(ctx):
    r = (m_datos._res(ctx).get("stocks") or {})
    edad = m_datos._dias(r.get("dataDate"))
    if edad > 5:
        return {"estado": "aviso", "resumen": "Datos de hace %d días: no se actualizan las páginas de valores hasta que haya datos frescos" % edad}
    top = [x for x in m_datos._liquidos(ctx, 80) if all(x.get(k) is not None for k in ("price", "rsi", "sma20", "sma50", "high20", "low20", "distToHigh", "distToLow", "atrPct", "stopSuggested")) and re.fullmatch(r"[A-Z]{1,5}", x["symbol"])][:40]
    n, urls = 0, []
    for lang, d1, plural in (("es", "acciones", "Acciones y ETF líquidos de EE. UU."), ("en", "en/stocks", "Liquid U.S. stocks and ETFs")):
        filas = []
        for x in top:
            sym = x["symbol"]
            a, b, c = _txt_simbolo(x, lang)
            ruta_es, ruta_en = "acciones/%s.html" % sym, "en/stocks/%s.html" % sym
            if lang == "es":
                h1 = "%s: lectura técnica del último cierre" % sym
                desc = "Lectura técnica de %s tras el cierre del %s: tendencia, RSI, medias de 20 y 50 sesiones, máximos y mínimos y volatilidad. Informativo; no es una recomendación." % (sym, r.get("dataDate"))
                cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">Datos del cierre del %s. El escáner de Nexus Terminal lee cada día miles de activos; esta es la lectura automática de %s.</p></section>'
                          '<h2>Tendencia y medias</h2><p>%s</p><h2>Impulso (RSI)</h2><p>%s</p><h2>Máximos, mínimos y volatilidad</h2><p>%s</p>'
                          '<h2>Cómo usar esta página</h2><p>Es una descripción automática del último cierre, con datos que pueden tener retraso. Combina varios indicadores, pero ninguno predice el futuro. Por ahora no hemos demostrado que las señales superen al mercado: puedes comprobarlo en el <a href="/historico.html">historial público de señales</a>.</p>'
                          '<div class="xl"><a href="/escaner.html?s=%s">Ver %s en el escáner</a><a href="/indicadores/rsi.html">Qué es el RSI</a><a href="/indicadores/medias-moviles.html">Medias móviles</a><a href="/indicadores/atr-volatilidad.html">ATR y volatilidad</a><a href="/acciones/">Todos los valores</a></div><div class="fine">%s</div>') % (
                    esc(h1), esc(r.get("dataDate")), sym, esc(a), esc(b), esc(c), sym, sym, esc(AVISO["es"]))
            else:
                h1 = "%s: technical reading of the latest close" % sym
                desc = "Technical reading of %s after the %s close: trend, RSI, 20 and 50-session averages, highs, lows and volatility. Informational only; not a recommendation." % (sym, r.get("dataDate"))
                cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">Data from the %s close. The Nexus Terminal scanner reads thousands of assets every day; this is the automatic reading for %s.</p></section>'
                          '<h2>Trend and averages</h2><p>%s</p><h2>Momentum (RSI)</h2><p>%s</p><h2>Highs, lows and volatility</h2><p>%s</p>'
                          '<h2>How to use this page</h2><p>This is an automatic description of the latest close, with data that may be delayed. It combines several indicators, but none predicts the future. So far we have not shown that our signals beat the market: you can check it in the <a href="/en/historico.html">public signal history</a>.</p>'
                          '<div class="xl"><a href="/en/escaner.html?s=%s">See %s in the scanner</a><a href="/en/indicators/rsi.html">What is the RSI</a><a href="/en/indicators/moving-averages.html">Moving averages</a><a href="/en/indicators/atr-volatility.html">ATR and volatility</a><a href="/en/stocks/">All assets</a></div><div class="fine">%s</div>') % (
                    esc(h1), esc(r.get("dataDate")), sym, esc(a), esc(b), esc(c), sym, sym, esc(AVISO["en"]))
            ld = {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc, "inLanguage": lang, "dateModified": r.get("dataDate"),
                  "author": {"@type": "Organization", "name": "Nexus Terminal"}, "publisher": {"@type": "Organization", "name": "Nexus Terminal"}}
            p = pagina(ctx, lang, ruta_es, ruta_en, h1, desc, cuerpo, ld)
            if p and claims_ok(texto_plano(p))[0]:
                n += ctx.aplicar(ruta_es if lang == "es" else ruta_en, p)
                urls.append(SITE + "/" + (ruta_es if lang == "es" else ruta_en))
            filas.append('<li><a href="/%s/%s.html">%s</a> · RSI %.0f · %s</li>' % (d1, sym, sym, x["rsi"], TREND.get(x.get("trend"), ("—", "—"))[0 if lang == "es" else 1]))
        titulo = plural + (": lectura técnica diaria" if lang == "es" else ": daily technical reading")
        desc = "Lectura técnica automática de los valores más líquidos de EE. UU. tras cada cierre." if lang == "es" else "Automatic technical reading of the most liquid U.S. assets after each close."
        cuerpo = '<section class="hero"><h1>%s</h1><p class="lead">%s</p></section><ul>%s</ul><div class="fine">%s</div>' % (esc(titulo), esc(desc), "".join(filas), esc(AVISO[lang]))
        hub = pagina(ctx, lang, "acciones/index.html", "en/stocks/index.html", plural + (": lectura técnica" if lang == "es" else ": daily technical reading"), desc, cuerpo)
        n += ctx.aplicar(("acciones" if lang == "es" else "en/stocks") + "/index.html", hub)
        urls.append(SITE + "/" + ("acciones/" if lang == "es" else "en/stocks/"))
    sitemap(ctx, urls)
    return {"resumen": "%d páginas de valores publicadas/actualizadas con el cierre del %s (%d valores × 2 idiomas + hubs)" % (n, r.get("dataDate"), len(top)), "metricas": {"valores": len(top), "paginas": len(urls)}}


@motor("transparencia_pagina", R_DAT, "Publica /transparencia/ (ES/EN) con los resultados reales y medidos de las señales y de la cartera de prueba, buenos o malos, actualizados cada día", "data/rendimiento_senales.json + tesoreria.json",
       ventas=True, aplica=True)
def transparencia_pagina(ctx):
    rs = ctx.json("data/rendimiento_senales.json", {}) or {}
    t = ctx.json("data/tesoreria.json", {}) or {}
    tot = rs.get("total")
    if not tot:
        return {"estado": "aviso", "resumen": "Aún no hay estadísticas de señales (ejecuta rendimiento_senales)"}
    cal = ((ctx.json("prediccion.json", {}) or {}).get("mercados") or {}).get("stocks", {}).get("calibracion", {})
    n = 0
    for lang in ("es", "en"):
        mer = "".join("<li><b>%s</b>: %s %s · %s %% %s · %s %% %s</li>" % (m, v["n"], "señales" if lang == "es" else "signals", v["acierto_pct"], "de acierto" if lang == "es" else "hit rate", v["retorno_medio_pct"], "retorno medio" if lang == "es" else "average return")
                      for m, v in rs.items() if m in ("stocks", "crypto", "fx") and v)
        if lang == "es":
            h1, desc = "Transparencia: lo que han medido nuestras señales", "Resultados reales de las señales de Nexus Terminal y de la cartera de prueba con dinero ficticio, publicados tal cual, sean buenos o malos."
            cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">%s</p></section><h2>Señales cerradas</h2><p>Hasta hoy (%s) hay %s señales cerradas. Acertaron el %s %%, con un retorno medio de %s %% frente a una base del mercado de %s %%. Exceso sobre la base: %s %%.</p><ul>%s</ul>'
                      '<h2>Cartera de prueba (dinero ficticio)</h2><p>Valor actual: %s USD sobre 10.000 USD de partida (%s %%). Pérdida máxima: %s %%. No es dinero real ni una recomendación.</p>'
                      '<h2>Qué concluimos</h2><p>Estado de la calibración de pronósticos de EE. UU.: <b>%s</b>. Es decir: por ahora no hemos demostrado que las señales superen al mercado. Publicamos esto para que decidas con los ojos abiertos. Nada se borra ni se retoca: el <a href="/historico.html">historial</a> es público.</p><div class="fine">%s</div>') % (
                esc(h1), esc(desc), HOY, tot["n"], tot["acierto_pct"], tot["retorno_medio_pct"], tot["base_media_pct"], tot["exceso_pct"], mer, t.get("valor_cartera_usd"), t.get("beneficio_total_pct"), t.get("perdida_maxima_pct"), esc(str(cal.get("estado", "sin datos"))), esc(AVISO["es"]))
        else:
            h1, desc = "Transparency: what our signals have measured", "Real results of Nexus Terminal signals and of the paper portfolio with fictional money, published as they are, good or bad."
            cuerpo = ('<section class="hero"><h1>%s</h1><p class="lead">%s</p></section><h2>Closed signals</h2><p>As of today (%s) there are %s closed signals. They were right %s%% of the time, with an average return of %s%% against a market baseline of %s%%. Excess over baseline: %s%%.</p><ul>%s</ul>'
                      '<h2>Paper portfolio (fictional money)</h2><p>Current value: %s USD from a 10,000 USD start (%s%%). Maximum loss: %s%%. It is not real money or a recommendation.</p>'
                      '<h2>What we conclude</h2><p>Status of the U.S. forecast calibration: <b>%s</b>. That is: so far we have not shown that our signals beat the market. We publish this so you can decide with open eyes. Nothing is deleted or edited: the <a href="/en/historico.html">history</a> is public.</p><div class="fine">%s</div>') % (
                esc(h1), esc(desc), HOY, tot["n"], tot["acierto_pct"], tot["retorno_medio_pct"], tot["base_media_pct"], tot["exceso_pct"], mer, t.get("valor_cartera_usd"), t.get("beneficio_total_pct"), t.get("perdida_maxima_pct"), esc(str(cal.get("estado", "no data"))), esc(AVISO["en"]))
        p = pagina(ctx, lang, "transparencia/index.html", "en/transparency/index.html", h1, desc, cuerpo)
        n += ctx.aplicar("transparencia/index.html" if lang == "es" else "en/transparency/index.html", p)
    sitemap(ctx, [SITE + "/transparencia/", SITE + "/en/transparency/"])
    return {"resumen": "Página de transparencia actualizada: %s señales cerradas, acierto %s %%, exceso %s %% (se publica aunque sea negativo)" % (tot["n"], tot["acierto_pct"], tot["exceso_pct"]), "metricas": {"senales": tot["n"]}}


@motor("faq_nexus", R_ED, "Publica /preguntas/ (ES/EN): preguntas frecuentes reales sobre qué es Nexus, qué cuesta, qué límites tiene y cómo se miden las señales, con datos estructurados FAQPage", "contenido de la web",
       ventas=True, aplica=True)
def faq_nexus(ctx):
    Q = {"es": [["¿Qué es Nexus Terminal?", "Un escáner que analiza cada día miles de acciones, criptomonedas y pares de divisas, explica con palabras sencillas qué dice cada gráfico y mide en público si sus lecturas acertaron."],
                ["¿Es gratis?", "Hay un plan gratis con el escáner, el mapa de calor, el analizador y el canal de Telegram. El plan Pro cuesta 5 € al mes, sin permanencia, y añade más mercados y funciones."],
                ["¿Las señales son recomendaciones de compra o venta?", "No. Son lecturas técnicas automáticas con fines informativos. Nada de lo que publicamos es asesoramiento financiero."],
                ["¿Ganan dinero las señales?", "Por ahora no hemos demostrado que superen al mercado. Publicamos todos los resultados, buenos y malos, en la página de transparencia y en el historial."],
                ["¿Los datos son en directo?", "No. Son del último cierre. El robot se ejecuta cada madrugada y puede tardar unos minutos."],
                ["¿Qué es la cartera de prueba?", "Una cartera con dinero ficticio que sigue las señales para medir qué habría pasado. No es dinero real."],
                ["¿Cómo cancelo Pro?", "Escribiendo a contacto@nexusterminalalerts.com; no hay permanencia."]],
         "en": [["What is Nexus Terminal?", "A scanner that analyzes thousands of stocks, cryptocurrencies and currency pairs every day, explains in plain words what each chart says and publicly measures whether its readings were right."],
                ["Is it free?", "There is a free plan with the scanner, heat map, analyzer and Telegram channel. The Pro plan costs 5 EUR per month, with no lock-in, and adds more markets and features."],
                ["Are the signals buy or sell recommendations?", "No. They are automatic technical readings for information only. Nothing we publish is financial advice."],
                ["Do the signals make money?", "So far we have not shown that they beat the market. We publish all results, good and bad, on the transparency page and in the history."],
                ["Is the data live?", "No. It is from the latest close. The robot runs every early morning and may take a few extra minutes."],
                ["What is the paper portfolio?", "A portfolio with fictional money that follows the signals to measure what would have happened. It is not real money."],
                ["How do I cancel Pro?", "By writing to contacto@nexusterminalalerts.com; there is no lock-in."]]}
    n = 0
    for lang in ("es", "en"):
        L = Q[lang]
        h1 = "Preguntas frecuentes sobre Nexus Terminal" if lang == "es" else "Nexus Terminal frequently asked questions"
        desc = "Respuestas claras sobre qué es Nexus Terminal, qué cuesta, qué límites tienen las señales y cómo se miden sus resultados." if lang == "es" else "Clear answers on what Nexus Terminal is, what it costs, what the signals' limits are and how results are measured."
        cuerpo = '<section class="hero"><h1>%s</h1><p class="lead">%s</p></section><div class="faq">%s</div><div class="fine">%s</div>' % (
            esc(h1), esc(desc), "".join("<details open><summary>%s</summary><p>%s</p></details>" % (esc(q), esc(a)) for q, a in L), esc(AVISO[lang]))
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in L]}
        p = pagina(ctx, lang, "preguntas/index.html", "en/faq/index.html", h1, desc, cuerpo, ld)
        n += ctx.aplicar("preguntas/index.html" if lang == "es" else "en/faq/index.html", p)
    sitemap(ctx, [SITE + "/preguntas/", SITE + "/en/faq/"])
    return {"resumen": "FAQ pública ES/EN publicada (%d preguntas) con datos estructurados" % len(Q["es"]), "metricas": {"preguntas": len(Q["es"])}}


@motor("seo_brechas", R_SEO, "Compara búsquedas objetivo de análisis técnico y escáneres (EN/ES) con las páginas existentes y propone las que faltan", "lista de búsquedas + páginas del repo", "semanal", ventas=True)
def seo_brechas(ctx):
    sem = {"es": ["escáner de acciones gratis", "qué es el rsi", "cómo leer el rsi", "medias móviles 20 y 50", "qué es el atr", "soportes y resistencias cómo trazar", "análisis técnico para principiantes",
                  "cómo calcular el tamaño de posición", "calculadora de riesgo trading", "acciones cerca de máximos de 20 días", "qué es una señal de trading", "diferencia entre largo y corto en bolsa", "qué es el drawdown", "cómo funciona el mapa de calor de acciones"],
           "en": ["free stock scanner", "what is rsi", "how to read rsi", "20 and 50 day moving average", "what is atr", "support and resistance explained", "technical analysis for beginners",
                  "position size calculator", "risk calculator trading", "stocks near 20 day high", "what is a trading signal", "long vs short explained", "what is drawdown", "stock market heat map explained",
                  "crypto scanner free", "forex scanner free", "paper trading portfolio", "is technical analysis reliable"]}
    cub = " ".join((titulo_de(h) + " " + meta_desc(h)).lower() for h in ctx.paginas().values())
    faltan = {l: [q for q in qs if sum(1 for w in re.findall(r"[a-záéíóúñ0-9]{3,}", q) if w in cub) / max(1, len(re.findall(r"[a-záéíóúñ0-9]{3,}", q))) < 0.7] for l, qs in sem.items()}
    cuerpo = "\n".join("## %s\n%s" % (l.upper(), "\n".join("- %s" % q for q in v)) for l, v in faltan.items())
    ctx.propuesta("seo_brechas", "Búsquedas sin página propia", "Búsquedas objetivo aún sin una página que las responda (crear con datos reales y sin promesas):\n\n" + cuerpo, "SEO")
    n = sum(len(v) for v in faltan.values())
    return {"resumen": "%d búsquedas objetivo sin página (%d ES, %d EN)" % (n, len(faltan["es"]), len(faltan["en"])), "acciones": ["Crear página para: " + (faltan["en"] or faltan["es"] or ["-"])[0]]}
