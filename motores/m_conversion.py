# -*- coding: utf-8 -*-
"""Oleada 150 · conversión y ventas de Nexus Terminal (gratis → Pro). Todo es PROPUESTA o auditoría: nada de precios, pagos ni correos solos.
Regla de oro: la transparencia es el argumento de venta; nunca se promete rentabilidad ni se presentan resultados simulados como reales."""
import json
import re

from base import HOY, motor, rotar, texto_plano, titulo_de
from ayudas import bloques_ia, corto, md_tabla, resultado
from perfil import EMAIL, R_CONV, R_CREC, R_EMAIL, R_SEO, SITE

CLAVE_ES = ("index.html", "escaner-de-acciones-gratis.html", "analisis-tecnico-para-principiantes.html", "como.html", "aprender.html", "herramientas.html")
CLAVE_EN = ("en/index.html", "en/free-stock-scanner.html", "en/technical-analysis-for-beginners.html", "en/como.html", "en/aprender.html", "en/herramientas.html")


def _clave(ctx):
    return {r: h for r, h in ctx.paginas().items() if r in CLAVE_ES + CLAVE_EN}


@motor("objeciones_faq", R_CONV, "Comprueba que las 8 dudas honestas del comprador (garantías, cancelar, datos con retraso, señales no demostradas, cartera ficticia, cobro en euros…) estén contestadas junto al plan Pro y redacta la respuesta verdadera", "páginas clave + hechos", "semanal", ventas=True)
def objeciones_faq(ctx):
    reglas = [("garantía de ganancias", r"no (?:es|promet)|not (?:financial|a promise)|sin promesas|no promises|rentabilidad", "No prometemos rentabilidad: es información técnica, no asesoramiento financiero."),
              ("cómo cancelar", r"sin permanencia|no (?:long-term|commitment)|darte de baja|cancel", "Sin permanencia: te das de baja escribiendo a %s." % EMAIL),
              ("datos con retraso", r"[uú]ltimo cierre|latest close|no en directo|not live|delayed", "Los datos son del último cierre, no en directo."),
              ("señales no demostradas", r"no (?:se )?ha demostrado|no(?:t)? (?:been )?(?:shown|proven)|not shown|todav[ií]a no|so far", "Por ahora no se ha demostrado que las señales superen al mercado; el historial es público."),
              ("cartera ficticia", r"ficticio|fictitious|simulad|paper", "La cartera de prueba usa dinero ficticio."),
              ("cobro en euros", r"euros|eur\b|€", "El plan se cobra en euros (5 €/mes) y la tarjeta lo convierte sola."),
              ("qué incluye Pro", r"pron[oó]sticos de europa|european forecasts|escáner completo|full scanner", "Pro: pronósticos de Europa, escáner completo y avisos."),
              ("quién está detrás", r"community16|contacto@|contact@", "Detrás hay una empresa registrada (Community16 LLC) y un correo de contacto de la marca.")]
    filas, huecos = [], 0
    for r, h in sorted(_clave(ctx).items()):
        t = texto_plano(h)
        if not re.search(r"suscribirme|subscribe|pro\b", t, re.I):
            continue
        faltan = [n for n, pat, _ in reglas if not re.search(pat, t, re.I)]
        huecos += len(faltan)
        if faltan:
            filas.append((r, ", ".join(faltan)))
    cuerpo = ("Respuestas verdaderas para poner junto al botón de suscripción (no se cambia nada solo):\n\n" + "\n".join("- **%s:** %s" % (n, resp) for n, _, resp in reglas) +
              "\n\n## Páginas con dudas sin contestar\n" + (md_tabla(["Página", "Falta"], filas) if filas else "Ninguna."))
    ctx.propuesta("objeciones_faq", "Dudas de compra y su respuesta honesta", cuerpo, "conversión")
    return {"estado": "ok" if not filas else "aviso", "resumen": "%d páginas clave con %d dudas sin contestar junto al plan Pro" % (len(filas), huecos), "acciones": ["Añadir junto al botón Pro: " + filas[0][1].split(",")[0] + " (" + filas[0][0] + ")"] if filas else []}


@motor("prueba_titulares", R_CONV, "Prepara pruebas de título (SERP) de las páginas clave y de las guías: 2 variantes honestas por página, una prueba cada vez, medida en Search Console", "páginas clave e indicadores", "semanal", ventas=True)
def prueba_titulares(ctx):
    pags = [(r, h) for r, h in sorted(ctx.paginas().items()) if (r.startswith(("indicadores/", "en/indicators/")) or r in CLAVE_ES + CLAVE_EN) and not r.endswith("index.html") or r in ("index.html", "en/index.html")]
    filas = []
    for r, h in rotar(pags, 4):
        t = re.sub(r"\s*[|·—-]\s*Nexus Terminal.*$", "", titulo_de(h)).strip()
        es = not r.startswith("en/")
        base = re.sub(r"[:\-–—].*$", "", t).strip()
        v1 = ("%s: qué es y cómo leerlo (con sus límites)" % base) if es else ("%s: what it is and how to read it (with its limits)" % base)
        v2 = ("%s, explicado con datos reales del último cierre" % base) if es else ("%s, explained with real data from the latest close" % base)
        filas.append((r, t[:60], v1[:62], v2[:62]))
    ctx.propuesta("prueba_titulares", "Pruebas de título de esta semana", "Regla: cambiar UN título cada vez, esperar 14 días y comparar el CTR en Search Console. Sin promesas ni cifras de ganancias.\n\n" + md_tabla(["Página", "Actual", "Variante A", "Variante B"], filas), "SEO/CTR")
    return {"resumen": "%d pruebas de título preparadas esta semana" % len(filas), "acciones": ["Probar la variante A en " + filas[0][0]] if filas else []}


@motor("checkout_friccion", R_CONV, "Recorre el camino portada → planes → pago seguro y detecta fricción: botón de pago sin condiciones cerca, cobro en euros no explicado en inglés, falta de aviso de cancelación", "páginas con el enlace de pago", "diaria", ventas=True)
def checkout_friccion(ctx):
    problemas, n = [], 0
    for r, h in ctx.paginas().items():
        # Solo cuenta el botón que ve el cliente: el mismo enlace dentro de <script> (datos para Google) no vale
        visible = re.sub(r"(?is)<script\b.*?</script>", lambda x: " " * len(x.group(0)), h)
        m = re.search(r"https://buy\.stripe\.com/[A-Za-z0-9_]+", visible)
        if not m:
            continue
        n += 1
        i = m.start()
        cerca = texto_plano(visible[max(0, i - 2500):i + 2500])
        if not re.search(r"sin permanencia|no (?:long-term|commitment|lock-in)|cancel|darte de baja", cerca, re.I):
            problemas.append("%s: sin aviso de cancelación junto al botón de pago" % r)
        if not re.search(r"stripe", cerca, re.I):
            problemas.append("%s: no dice que el pago es seguro con Stripe" % r)
        if r.startswith("en/") and not re.search(r"euro|€|eur\b", cerca, re.I):
            problemas.append("%s: no explica que se cobra en euros" % r)
        if not re.search(r"asesoramiento|financial advice|informativ|informational", texto_plano(h), re.I):
            problemas.append("%s: sin aviso de no asesoramiento" % r)
    return resultado(problemas, "%d páginas con enlace de pago, todas con condiciones visibles" % n, "%d puntos de fricción en el camino de pago", "Corregir: %s", problemas)


@motor("cta_sobre_el_pliegue", R_CONV, "Mide si el botón principal (cuenta gratis / planes) aparece pronto en cada página clave y propone mover o repetir el botón", "páginas clave", "diaria", ventas=True)
def cta_sobre_el_pliegue(ctx):
    tarde, sin = [], []
    # también cuenta el botón «Crear cuenta gratis» de la caja nxcta (data-acc="signup"), que no lleva la clase btn
    pat = re.compile(r'class="[^"]*\bbtn\b[^"]*"|href="#planes"|href="[^"]*(?:sesion|escaner)[^"]*"[^>]*class="[^"]*btn|data-acc="signup"')
    for r, h in _clave(ctx).items():
        cuerpo = h[h.find("<body"):] if "<body" in h else h
        cuerpo = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", cuerpo)  # medir sobre lo que se ve, no sobre el código
        m = pat.search(cuerpo)
        if not m:
            sin.append(r)
        elif m.start() / max(1, len(cuerpo)) > 0.45:
            tarde.append("%s (%.0f %%)" % (r, 100 * m.start() / len(cuerpo)))
    prob = tarde + sin
    return {"estado": "ok" if not prob else "aviso", "resumen": "%d páginas con botón tarde y %d sin botón" % (len(tarde), len(sin)), "acciones": ["Subir el botón en " + prob[0]] if prob else [], "detalle": prob}


@motor("limites_gratis_pro", R_CONV, "Extrae lo que promete cada plan (Gratis y Pro) en ES y EN y avisa de diferencias entre idiomas y de ventajas «muy pronto» que se venden como si ya existieran", "index.html + en/index.html", "semanal", ventas=True)
def limites_gratis_pro(ctx):
    def planes(h):
        out = {}
        for m in re.finditer(r'(?is)<div class="nxp( pro)?"[^>]*>(.*?)</div>\s*(?=<div class="nxp|</div>)', h):
            out["pro" if m.group(1) else "gratis"] = [texto_plano(x) for x in re.findall(r"(?is)<li[^>]*>(.*?)</li>", m.group(2))]
        return out
    es, en = planes(ctx.leer("index.html")), planes(ctx.leer("en/index.html"))
    prob = []
    for k in ("gratis", "pro"):
        if len(es.get(k, [])) != len(en.get(k, [])):
            prob.append("plan %s: %d ventajas en ES y %d en EN" % (k, len(es.get(k, [])), len(en.get(k, []))))
    pronto = [x for x in es.get("pro", []) + es.get("gratis", []) if re.search(r"muy pronto|pr[oó]ximamente|coming soon", x, re.I)]
    estado_pro = bool(re.search(r"se est[aá] activando|being activated|paso a paso", texto_plano(ctx.leer("index.html")), re.I))
    ctx.propuesta("limites_gratis_pro", "Lo que promete cada plan", "## Gratis (ES)\n" + "\n".join("- " + x for x in es.get("gratis", [])) + "\n\n## Pro (ES)\n" + "\n".join("- " + x for x in es.get("pro", [])) +
                  "\n\n## Pendiente de activar\n" + ("\n".join("- " + x for x in pronto) or "Nada marcado como «muy pronto».") + "\n\nEl aviso «Pro se está activando paso a paso» %s." % ("está visible" if estado_pro else "NO está visible"), "conversión")
    if pronto and not estado_pro:
        prob.append("hay ventajas «muy pronto» sin el aviso de activación")
    return resultado(prob, "Planes coherentes en ES/EN (%d ventajas Gratis, %d Pro; %d pendientes de activar, avisadas)" % (len(es.get("gratis", [])), len(es.get("pro", [])), len(pronto)), "%d incoherencias en lo que promete cada plan",
                     "Corregir: %s", prob, {"metricas": {"pendientes_de_activar": len(pronto)}})


@motor("intencion_comercial", R_SEO, "Lista búsquedas de COMPRADOR (alternativa a Finviz/TradingView, mejor escáner gratis, escáner RSI) por idioma y marca cuáles ya tienen página nuestra", "páginas del repo", "semanal", ventas=True)
def intencion_comercial(ctx):
    cub = " ".join((titulo_de(h) + " " + texto_plano(h)[:700]).lower() for h in ctx.paginas().values())
    qs = {"es": ["escáner de acciones gratis", "alternativa gratis a finviz", "alternativa a tradingview gratis", "escáner de acciones con rsi", "mejor escáner de acciones gratis", "análisis técnico diario acciones eeuu", "escáner de cripto gratis"],
          "en": ["free stock scanner", "finviz alternative free", "tradingview alternative free scanner", "rsi stock scanner", "best free stock screener", "daily technical analysis u.s. stocks", "free crypto technical scanner"]}
    filas, huecos = [], []
    for lang, lst in qs.items():
        for q in lst:
            pal = [w for w in re.findall(r"[a-záéíóúñ0-9]{4,}", q.lower())]
            hit = sum(1 for w in pal if w in cub) / max(1, len(pal))
            filas.append((lang.upper(), q, "cubierta" if hit >= 0.8 else "SIN PÁGINA"))
            if hit < 0.8:
                huecos.append(q)
    ctx.propuesta("intencion_comercial", "Búsquedas de comprador y páginas que faltan", "Cada búsqueda sin página se resuelve con una comparativa honesta que diga también los límites de Nexus (señales no demostradas, datos del último cierre).\n\n" + md_tabla(["Idioma", "Búsqueda", "Estado"], filas), "SEO comercial")
    return {"resumen": "%d búsquedas de comprador sin página propia de %d" % (len(huecos), len(filas)), "acciones": ["Crear página para: " + huecos[0]] if huecos else [], "metricas": {"huecos": len(huecos)}}


@motor("comparativas_borradores", R_SEO, "Redacta cada semana el borrador de una comparativa honesta (Nexus frente a Finviz, TradingView o StockAnalysis) usando solo lo que se ha medido de ellos en páginas públicas", "data/competencia.json", "semanal", ventas=True, ia=True)
def comparativas_borradores(ctx):
    comp = ctx.json("data/competencia.json", {}) or {}
    rivales = [(u, v) for u, v in comp.items() if u.startswith("http") and isinstance(v, dict)]
    if not rivales:
        return {"estado": "aviso", "resumen": "Sin datos de competencia medidos todavía"}
    u, v = rotar(rivales, 1)[0]
    nom = re.sub(r"^https?://(www\.)?|/$", "", u)
    pl = ("# Nexus Terminal frente a %s\n\n**Lo medido en su página pública:** título «%s»; datos estructurados: %s; preguntas frecuentes: %s; idiomas visibles: %s.\n\n"
          "| Criterio | %s | Nexus Terminal |\n|---|---|---|\n| Precio | (ver su página oficial) | Gratis + Pro 5 €/mes sin permanencia |\n| Datos | (ver su página) | último cierre, no en directo |\n| Resultados de las señales | (no comparable) | públicos, incluidos los malos |\n\n"
          "## Cuándo elegir cada uno\n- %s: si necesitas datos en directo y gráficos avanzados.\n- Nexus: si quieres una lectura diaria sencilla y resultados medidos en público.\n\nNexus no ha demostrado que sus señales superen al mercado. No es asesoramiento financiero." % (
              nom, (v.get("titulo") or "")[:70], "sí" if v.get("json_ld") else "no", "sí" if v.get("faq") else "no", v.get("idiomas_visibles"), nom, nom))
    ruta, n = bloques_ia(ctx, "comparativas_borradores", "Borrador de comparativa: Nexus vs " + nom, [("Comparativa", "Escribe una página comparativa honesta (ES, 600 palabras) «Nexus Terminal frente a %s». Usa SOLO estos datos medidos de ellos: %s. Di también los límites de Nexus. Sin promesas, sin recomendar comprar o vender." % (nom, json.dumps({k: v[k] for k in v if k != "descripcion"}, ensure_ascii=False)), pl)], max_tokens=1400)
    return {"resumen": "Borrador de comparativa «Nexus vs %s» listo (%s)" % (nom, "IA" if n else "esquema con datos medidos"), "acciones": ["Revisar y publicar la comparativa con " + nom]}


@motor("ofertas_de_entrada", R_CREC, "Diseña ofertas de entrada al plan Pro SIN tocar precios (prueba de 7 días configurada por el dueño, garantía de devolución, resumen semanal gratis) con cómo medir cada una", "hechos de la web", "mensual", ventas=True, ia=True)
def ofertas_de_entrada(ctx):
    pl = ("**A · Prueba de 7 días del plan Pro:** el dueño activa «periodo de prueba» en el enlace de pago de Stripe (no lo hace ningún motor). Medir: altas de prueba → pagos al día 8 → bajas.\n\n"
          "**B · Garantía de devolución de 14 días** escrita junto al botón (solo si el dueño la aprueba).\n\n**C · Resumen semanal gratis con un solo aviso Pro:** quien se apunta recibe 4 semanas de resumen del mercado; la 4.ª semana incluye un ejemplo de aviso Pro.\n\n"
          "Reglas: sin urgencia falsa, sin cuenta atrás, sin promesas; recordar siempre que Pro no ha demostrado superar al mercado y que los datos son del último cierre.")
    ruta, n = bloques_ia(ctx, "ofertas_de_entrada", "Ofertas de entrada al plan Pro (propuesta)", [("Opciones", "Diseña 3 ofertas de entrada honestas al plan Pro de Nexus Terminal sin cambiar precios ni usar urgencia falsa, con cómo medirlas.", pl)])
    return {"resumen": "3 ofertas de entrada diseñadas (%s); ningún precio tocado" % ("IA" if n else "plantilla"), "dueno": ["Elegir la oferta de entrada al plan Pro (propuestas/ofertas_de_entrada.md); activar la prueba en Stripe solo si lo apruebas"]}


@motor("bienvenida_pro", R_CREC, "Redacta la página y el correo de bienvenida para quien se suscribe a Pro: qué recibe hoy, qué se está activando, cómo cancelar y dónde ver los resultados medidos", "hechos de la web", "mensual", ventas=True, ia=True)
def bienvenida_pro(ctx):
    pl = ("**Gracias por suscribirte a Nexus Terminal Pro.**\n1. Qué tienes hoy: escáner completo y pronósticos de Europa.\n2. Qué se está activando paso a paso: avisos por correo y por Telegram (te escribiremos cuando estén).\n"
          "3. Qué debes saber: los datos son del último cierre; las señales no han demostrado superar al mercado; la cartera de prueba usa dinero ficticio. Los resultados reales, buenos y malos, están en /transparencia/.\n"
          "4. Cancelar: sin permanencia, escribiendo a %s.\n5. Esto es información, no asesoramiento financiero." % EMAIL)
    ruta, n = bloques_ia(ctx, "bienvenida_pro", "Bienvenida a Pro (borrador)", [("Bienvenida", "Escribe en español el correo de bienvenida a un nuevo suscriptor Pro de Nexus Terminal: qué recibe hoy, qué se está activando, límites honestos, cómo cancelar. Sin promesas.", pl)], "borrador de email")
    return {"resumen": "Bienvenida a Pro redactada; se usa cuando el dueño la apruebe", "dueno": ["Pegar la bienvenida en la confirmación de Stripe / Brevo cuando la apruebes"]}


@motor("emails_postsuscripcion", R_EMAIL, "Redacta 3 correos tras la suscripción (día 3: cómo leer el escáner; día 14: transparencia de resultados; día 30: ¿te sirve?) honestos, con salida fácil", "hechos de la web + guías", "mensual", ventas=True, ia=True)
def emails_postsuscripcion(ctx):
    pl = ("**Día 3 · «Cómo leer el escáner en 5 minutos»:** enlace a /indicadores/rsi.html y /indicadores/medias-moviles.html.\n\n**Día 14 · «Lo que dicen los datos, también lo malo»:** resumen del historial público (/transparencia/) y recordatorio de que las señales no han demostrado superar al mercado.\n\n"
          "**Día 30 · «¿Te está sirviendo?»:** pregunta de una línea, enlace de baja sin permanencia y petición de opinión solo si quiere darla. Sin presión ni promesas.")
    ruta, n = bloques_ia(ctx, "emails_postsuscripcion", "Correos tras la suscripción (borrador para Brevo)", [("Secuencia", "Escribe en español 3 correos (día 3, 14 y 30) para suscriptores nuevos de Nexus Terminal Pro: educativos y honestos, con enlace a transparencia y salida fácil.", pl)], "borrador de email")
    return {"resumen": "3 correos tras la suscripción redactados (%s)" % ("IA" if n else "plantilla"), "dueno": ["Aprobar la secuencia postsuscripción en Brevo"]}


@motor("utm_enlaces", R_CREC, "Genera la tabla de enlaces con UTM (canal × página de aterrizaje) para saber qué red, correo o publicación trae cada alta; la usan las propuestas de redes y email", "páginas clave", "semanal", ventas=True, aplica=True)
def utm_enlaces(ctx):
    canales = {"x": "social", "tiktok": "social", "youtube": "social", "instagram": "social", "linkedin": "social", "telegram": "social", "reddit": "community", "email": "email", "bio": "social"}
    destinos = {"portada": "/", "escaner_gratis": "/escaner-de-acciones-gratis.html", "planes": "/#planes", "transparencia": "/transparencia/", "indicadores": "/indicadores/", "faq": "/preguntas/"}
    def _utm(u, c, m, d):
        base, _, frag = u.partition("#")
        return "%s%s%sutm_source=%s&utm_medium=%s&utm_campaign=%s%s" % (SITE, base, "&" if "?" in base else "?", c, m, d, ("#" + frag) if frag else "")
    salida = {d: {c: _utm(u, c, m, d) for c, m in canales.items()} for d, u in destinos.items()}
    cambio = ctx.aplicar("data/utm_enlaces.json", json.dumps(salida, ensure_ascii=False, indent=1) + "\n")
    ctx.propuesta("utm_enlaces", "Enlaces con UTM por canal", "Usa estos enlaces en bios, correos y publicaciones (datos en `data/utm_enlaces.json`).\n\n" + md_tabla(["Destino", "X", "Email"], [(d, salida[d]["x"], salida[d]["email"]) for d in salida]), "medición")
    return {"resumen": "%d destinos × %d canales con UTM (%s)" % (len(destinos), len(canales), "actualizado" if cambio else "sin cambios")}


@motor("benchmark_semanal", R_CONV, "Compara cada semana 5 indicadores propios (datos estructurados, FAQ, hreflang, idiomas, páginas) con los medidos en 3 competidores públicos y guarda la evolución", "data/competencia.json + páginas propias", "semanal", ventas=True)
def benchmark_semanal(ctx):
    c = ctx.json("data/competencia.json", {}) or {}
    riv = [v for k, v in c.items() if k.startswith("http") and isinstance(v, dict)]
    pags = ctx.paginas()
    yo = {"json_ld": sum(1 for h in pags.values() if "application/ld+json" in h), "faq": sum(1 for h in pags.values() if "FAQPage" in h), "hreflang": sum(1 for h in pags.values() if 'hreflang="' in h),
          "paginas_en": sum(1 for r in pags if r.startswith("en/")), "paginas": len(pags)}
    media = {k: round(sum((v.get(k) if isinstance(v.get(k), (int, float)) and not isinstance(v.get(k), bool) else int(bool(v.get(k)))) for v in riv) / max(1, len(riv)), 1) for k in ("json_ld", "faq", "hreflang")}
    previo = (ctx.json("estado/benchmark_semanal.json", {}) or {}).get("historial", [])
    hist = [h for h in previo if h.get("fecha") != HOY][-25:] + [{"fecha": HOY, "propios": yo}]
    ctx.propuesta("benchmark_semanal", "Benchmark semanal", "Competidores medidos: %d.\n\n" % len(riv) + md_tabla(["Indicador", "Nexus (páginas)", "Competidores (media)"], [(k, yo[k], media.get(k, "-")) for k in yo]), "analítica")
    return {"resumen": "Nexus: %d páginas con datos estructurados, %d con FAQ, %d con hreflang; competidores medidos: %d" % (yo["json_ld"], yo["faq"], yo["hreflang"], len(riv)), "historial": hist}


@motor("preguntas_sin_respuesta", R_CONV, "Prueba 30 preguntas típicas de visitantes contra la base de conocimiento del asistente Nexa y lista las que no sabría contestar, con la respuesta verdadera para añadir", "asistente/kb.json + páginas", "semanal", ventas=True)
def preguntas_sin_respuesta(ctx):
    kb = ctx.json("asistente/kb.json", {}) or {}
    txt = (json.dumps(kb, ensure_ascii=False) + " " + " ".join(texto_plano(h) for h in ctx.paginas().values())).lower()
    qs = [("¿Cuánto cuesta Pro?", r"5 ?€|5 eur"), ("¿Hay permanencia?", r"permanencia|lock-in|commitment"), ("¿Los datos son en directo?", r"[uú]ltimo cierre|latest close"), ("¿Garantizan ganancias?", r"no (?:es|promet)|not (?:financial|a promise)|rentabilidad"),
          ("¿Qué es el RSI?", r"\brsi\b"), ("¿Qué son las medias móviles?", r"media m[oó]vil|moving average"), ("¿Qué es el ATR?", r"\batr\b"), ("¿Cubre criptomonedas?", r"cripto|crypto"), ("¿Cubre forex?", r"forex|divisas|fx"),
          ("¿Hay mercados europeos?", r"europa|europe|madrid|londres|london"), ("¿Hay canal de Telegram?", r"telegram"), ("¿Cómo me doy de baja?", r"baja|cancel"), ("¿Cómo se miden los resultados?", r"hist[oó]rico|track record|medid|measured"),
          ("¿La cartera de prueba es real?", r"ficticio|fictitious"), ("¿Quién está detrás?", r"community16"), ("¿Cómo contacto?", r"contacto@|contact@"), ("¿Hay app móvil?", r"app|m[oó]vil|mobile"),
          ("¿Puedo descargar datos?", r"csv|descarga|download"), ("¿Qué es una señal?", r"se[nñ]al|signal"), ("¿Cada cuánto se actualiza?", r"cada d[ií]a|daily|actualiza|updated"), ("¿Hay política de privacidad?", r"privacidad|privacy"),
          ("¿Qué incluye el plan gratis?", r"gratis|free"), ("¿Cómo creo una cuenta?", r"crear cuenta|create (?:a )?(?:free )?account|sesion"), ("¿Sirve para principiantes?", r"principiante|beginner"), ("¿Qué es el stop sugerido?", r"stop"),
          ("¿Funciona en español e inglés?", r"espa[ñn]ol|english|ingl[eé]s"), ("¿Hay API?", r"\bapi\b"), ("¿Dan recomendaciones de compra?", r"no es asesoramiento|not financial advice|recomendaci"), ("¿Qué es el soporte y la resistencia?", r"soporte|support"),
          ("¿Qué es la volatilidad?", r"volatilidad|volatility")]
    sin = [q for q, pat in qs if not re.search(pat, txt)]
    ctx.propuesta("preguntas_sin_respuesta", "Preguntas que el asistente aún no sabría contestar", ("Cada una se resuelve añadiendo una frase VERDADERA en una página o FAQ; Nexa la aprende en su próxima pasada.\n\n" + "\n".join("- " + q for q in sin)) if sin else "Nexa puede contestar las 30 preguntas de prueba.", "asistente")
    return {"estado": "ok" if not sin else "aviso", "resumen": "%d de %d preguntas típicas sin respuesta en la base de conocimiento" % (len(sin), len(qs)), "acciones": ["Contestar en la web: " + sin[0]] if sin else [], "detalle": sin}
