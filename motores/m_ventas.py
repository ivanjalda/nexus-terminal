# -*- coding: utf-8 -*-
"""Crecimiento y ventas de Nexus Terminal (gratis → Pro). Todo es PROPUESTA: nada se publica, envía ni cobra solo. Argumento de venta: la transparencia."""
import json
import re

from base import HOY, motor, rotar, texto_plano
from perfil import EMAIL, R_CONV, R_CREC, R_EMAIL, R_SEO, SITE


def hechos(ctx):
    """Datos verificables de la web para alimentar cualquier texto (nunca se inventa nada fuera de esto)."""
    rs = ctx.json("data/rendimiento_senales.json", {}) or {}
    t = (rs.get("total") or {})
    tes = ctx.json("data/tesoreria.json", {}) or {}
    return ("Nexus Terminal (nexusterminalalerts.com): escáner diario de acciones, cripto y forex; datos del último cierre; plan Gratis y plan Pro a 5 EUR/mes sin permanencia; "
            "canal de Telegram; historial público de señales (%s cerradas, acierto %s%%, exceso sobre la base %s%%); cartera de prueba con dinero FICTICIO (valor %s USD sobre 10000). "
            "Hecho clave: por ahora no se ha demostrado que las señales superen al mercado, y la web lo dice. Contacto: %s." % (
                t.get("n"), t.get("acierto_pct"), t.get("exceso_pct"), tes.get("valor_cartera_usd"), EMAIL))


def entrega(ctx, id, titulo, bloques, tipo="propuesta"):
    cuerpo = []
    for sub, texto, origen in bloques:
        cuerpo.append("## %s\n_(redacción: %s)_\n\n%s\n" % (sub, "IA gratuita + filtro de promesas" if origen == "ia" else "plantilla con datos reales", texto))
    return ctx.propuesta(id, titulo, "\n".join(cuerpo), tipo)


def _bloque(ctx, titulo, prompt, plantilla, mt=900):
    t, o = ctx.borrador(prompt + "\n\nHECHOS REALES: " + hechos(ctx), plantilla, max_tokens=mt)
    return (titulo, t, o)


@motor("embudo_gratis_pro", R_CREC, "Comprueba el embudo visita → cuenta gratis → Pro: que cada página clave tenga un botón claro de cuenta gratis y de planes, y dónde se pierde el visitante", "HTML del repo", ventas=True)
def embudo_gratis_pro(ctx):
    claves = [r for r in ("index.html", "escaner.html", "aprender.html", "herramientas.html", "como.html", "escaner-de-acciones-gratis.html", "analisis-tecnico-para-principiantes.html", "en/index.html", "en/escaner.html")]
    res = {}
    for r in claves:
        h = ctx.paginas().get(r, "")
        res[r] = {"cuenta_gratis": bool(re.search(r"cuenta gratis|free account|Crear cuenta|Create (a )?free", h, re.I)), "planes": bool(re.search(r"#planes|Planes|Plans|Pro", h)), "transparencia": "historico" in h}
    sin = [r for r, v in res.items() if not v["cuenta_gratis"] and ctx.paginas().get(r)]
    return {"estado": "ok" if not sin else "aviso", "resumen": "%d páginas clave revisadas · sin botón de cuenta gratis: %s" % (len(res), ", ".join(sin) or "ninguna"),
            "acciones": ["Añadir llamada a crear cuenta gratis en " + sin[0]] if sin else [], "detalle": res}


@motor("lead_magnets", R_EMAIL, "Propone imanes gratuitos para captar suscriptores (checklist previo a operar, calendario económico semanal, plantilla de diario) usando contenido ya existente", "contenido + datos", "semanal", ventas=True, ia=True)
def lead_magnets(ctx):
    pl = ("1. **Checklist de 10 preguntas antes de operar** (1 página): tendencia, volatilidad, riesgo por operación, dónde estaría el stop, qué pasaría si falla. Entrega: descarga + email de bienvenida.\n"
          "2. **Calendario económico de la semana** (IPC, Fed, empleo) con una línea de «qué mirar»: se rehace sola cada lunes con calendario.json.\n"
          "3. **Plantilla de diario de operaciones** (hoja de cálculo): fecha, motivo, riesgo, resultado, qué aprendí.\nTodos con aviso: contenido informativo, no asesoramiento; sin promesas.")
    return_ = _bloque(ctx, "Imanes propuestos", "Propón 3 imanes de suscriptores gratuitos (título, contenido en 6 viñetas, texto de la caja de suscripción) para Nexus Terminal, solo educativos.", pl, 700)
    entrega(ctx, "lead_magnets", "Imanes de suscriptores propuestos", [return_])
    return {"resumen": "3 imanes propuestos para captar suscriptores", "acciones": ["Aprobar un imán y publicarlo con formulario"]}


@motor("email_bienvenida", R_EMAIL, "Redacta la secuencia de bienvenida de 5 correos (ES/EN): enseñar a leer el escáner, mostrar los resultados reales y presentar Pro sin presión", "hechos de la web", "mensual", ventas=True, ia=True)
def email_bienvenida(ctx):
    bl = []
    for lang, nom in (("es", "español"), ("en", "inglés")):
        pl = ("Correo 1 (día 0): bienvenida y cómo leer el escáner en 3 minutos.\nCorreo 2 (día 2): qué mide el RSI y por qué no predice (%s/indicadores/rsi.html).\n"
              "Correo 3 (día 4): nuestros resultados, buenos y malos (%s/transparencia/).\nCorreo 4 (día 7): gestión del riesgo básica y la calculadora gratis.\n"
              "Correo 5 (día 10): qué añade Pro (5 EUR/mes, sin permanencia) y para quién NO es. Siempre con aviso de riesgo y enlace de baja." % (SITE, SITE))
        bl.append(_bloque(ctx, "Secuencia de bienvenida (%s)" % lang.upper(), "Escribe en %s una secuencia de bienvenida de 5 correos (asunto + 120 palabras + CTA) para nuevos usuarios gratis. Honestidad ante todo: mostrar resultados reales, sin promesas." % nom, pl, 1700))
    entrega(ctx, "email_bienvenida", "Secuencia de bienvenida (borrador para Brevo)", bl, "borrador de email")
    return {"resumen": "Secuencias de bienvenida ES/EN redactadas; solo se envían tras aprobación en Brevo", "dueno": ["Aprobar en Brevo la secuencia de bienvenida (propuestas/email_bienvenida.md)"]}


@motor("email_free_a_pro", R_EMAIL, "Redacta el flujo para pasar de gratis a Pro de forma honesta: 3 correos que explican qué añade Pro, cuándo NO compensa y cómo cancelar", "hechos de la web", "mensual", ventas=True, ia=True)
def email_free_a_pro(ctx):
    pl = ("1. «¿Qué añade Pro?» — mercados de Europa, escáner completo y avisos; un párrafo claro y el enlace a planes.\n2. «Cuándo NO te compensa Pro» — si solo quieres mirar de vez en cuando, el plan gratis basta.\n"
          "3. «Cancelar es fácil» — escribe a %s; sin permanencia.\nSin urgencia falsa, sin descuentos inventados, sin promesas." % EMAIL)
    entrega(ctx, "email_free_a_pro", "Flujo gratis → Pro (borrador)", [_bloque(ctx, "Tres correos", "Redacta 3 correos (asunto + 100 palabras + CTA) para pasar usuarios gratis a Pro de forma honesta (qué añade, cuándo no compensa, cómo cancelar). Sin urgencia falsa.", pl, 1100)], "borrador de email")
    return {"resumen": "Flujo gratis→Pro redactado (3 correos)"}


@motor("resumen_diario_email", R_EMAIL, "Prepara cada día el resumen para correo y Telegram con amplitud del mercado, calendario y valores con datos destacados, listo para aprobar", "data/contenido_*.json", ventas=True)
def resumen_diario_email(ctx):
    amp = ctx.json("data/contenido_amplitud.json", {}) or {}
    cal = (ctx.json("data/contenido_calendario.json", {}) or {}).get("proximos", [])
    rsi = ctx.json("data/contenido_rsi.json", {}) or {}
    lineas = ["Asunto: Resumen del cierre — %s" % amp.get("fecha", HOY), "", amp.get("texto_es", "Sin datos de amplitud hoy."), ""]
    if rsi:
        lineas.append("RSI más alto entre los más líquidos: %s. RSI más bajo: %s (lectura de impulso, no recomendación)." % (", ".join("%s %.0f" % (x["s"], x["rsi"]) for x in rsi.get("altos", [])[:3]), ", ".join("%s %.0f" % (x["s"], x["rsi"]) for x in rsi.get("bajos", [])[:3])))
    if cal:
        lineas.append("Próximos eventos: " + "; ".join("%s %s" % (e["fecha"][5:], e["nombre"]) for e in cal[:3]))
    lineas += ["", "Todo en el escáner: %s/escaner.html. Contenido informativo, no asesoramiento financiero. Toda inversión conlleva riesgo de pérdida." % SITE]
    ctx.propuesta("resumen_diario_email", "Resumen diario (borrador del día)", "\n".join(lineas), "borrador de email/Telegram")
    return {"resumen": "Resumen diario del %s preparado para aprobar (correo y Telegram)" % amp.get("fecha", HOY)}


@motor("newsletter_semanal", R_EMAIL, "Boletín semanal: la semana en datos (amplitud, eventos de la próxima semana, una guía de indicadores) listo para Brevo", "contenido + calendario", "semanal", ventas=True, ia=True)
def newsletter_semanal(ctx):
    cal = (ctx.json("data/contenido_calendario.json", {}) or {}).get("proximos", [])
    pl = "Asunto: La semana en datos\n\n%s\n\nEventos: %s\n\nGuía de la semana: %s/indicadores/\n\nNo es asesoramiento financiero. Riesgo de pérdida." % (
        (ctx.json("data/contenido_amplitud.json", {}) or {}).get("texto_es", ""), "; ".join("%s %s" % (e["fecha"][5:], e["nombre"]) for e in cal[:4]), SITE)
    entrega(ctx, "newsletter_semanal", "Boletín semanal", [_bloque(ctx, "Boletín", "Escribe el boletín semanal (asunto, 220 palabras, 3 enlaces) con estos datos: %s Eventos: %s." % (pl[:500], cal[:4]), pl, 800)], "borrador de email")
    return {"resumen": "Boletín semanal redactado"}


@motor("cro_paginas", R_CONV, "Puntúa las páginas clave como un visitante escéptico: propuesta de valor, precio visible, límites claros, FAQ, enlace a resultados y aviso legal", "HTML del repo", ventas=True)
def cro_paginas(ctx):
    res = []
    for r in ("index.html", "escaner-de-acciones-gratis.html", "analisis-tecnico-para-principiantes.html", "como.html", "en/index.html", "en/free-stock-scanner.html"):
        h = ctx.paginas().get(r)
        if not h:
            continue
        pts = sum([bool(re.search(r"<h1", h)), bool(re.search(r"5 ?€|5 EUR|€ ?/ ?mes|/month", h)), bool(re.search(r"FAQPage|<details", h)), "historico" in h, bool(re.search(r"asesoramiento|financial advice", h)),
                   bool(re.search(r"Crear cuenta|Create (a )?free|cuenta gratis", h, re.I)), bool(re.search(r"Sin promesas|no promises|límites|limits", h, re.I)), ("transparencia" in h or "transparency" in h), "t.me" in h, "application/ld+json" in h])
        res.append((pts, r))
    res.sort()
    return {"resumen": "%d páginas puntuadas · media %.1f/10 · la más floja: %s (%d/10)" % (len(res), sum(a for a, _ in res) / max(1, len(res)), res[0][1] if res else "-", res[0][0] if res else 0),
            "acciones": ["Reforzar la conversión de %s (falta enlace a transparencia, FAQ o Telegram)" % res[0][1]] if res else []}


@motor("cta_variantes", R_CONV, "Propone variantes de titular y botón para la portada y la página de planes (pruebas A/B honestas)", "textos actuales", "semanal", ventas=True, ia=True)
def cta_variantes(ctx):
    pl = ("Botón actual: «Crear cuenta gratis».\n- B: «Probar el escáner gratis»\n- C: «Ver los resultados antes de registrarme»\nTitular B: «Lee el mercado cada día. Con los límites a la vista.»\nRegla: nada de promesas ni urgencia falsa.")
    entrega(ctx, "cta_variantes", "Variantes de CTA", [_bloque(ctx, "Variantes", "Da 4 variantes de botón y 3 de titular para la portada de Nexus Terminal, honestas, sin promesas ni urgencia falsa.", pl, 500)])
    return {"resumen": "Variantes de CTA propuestas"}


@motor("pricing_propuesta", R_CREC, "Analiza el plan Pro (5 €/mes) y propone pruebas de precio y de plan anual con cálculo de ingresos; SOLO propuesta, no toca Stripe ni precios", "hechos de la web", "mensual", ventas=True)
def pricing_propuesta(ctx):
    L = ["Hoy: Pro 5 €/mes sin permanencia. Un precio muy bajo puede transmitir poca confianza en un producto financiero; hay que probarlo, no suponerlo.",
         "", "| Opción | Mensual | Anual | Comentario |", "|---|---|---|---|",
         "| Actual | 5 € | — | referencia |", "| A | 7 € | 59 € (≈ 2 meses gratis) | probar con nuevos suscriptores |", "| B | 9 € | 79 € | solo si hay más funciones Pro (avisos, Europa, exportación) |",
         "", "Cálculo de ingresos con N suscriptores de pago: ingreso mensual = N × precio. Con 100 suscriptores: 500 € (actual), 700 € (A), 900 € (B), sin contar comisiones de Stripe.",
         "", "Reglas: no se cambia ningún precio ni se crea ningún producto en Stripe sin aprobación expresa del dueño. Medir conversión durante 4 semanas antes de decidir."]
    ctx.propuesta("pricing_propuesta", "Pruebas de precio (propuesta)", "\n".join(L), "propuesta de precios (requiere aprobación)")
    return {"resumen": "Propuesta de pruebas de precio y plan anual (sin cambiar nada)", "dueno": ["Decidir si se prueba un precio mayor o un plan anual (propuestas/pricing_propuesta.md)"]}


@motor("referidos_propuesta", R_CREC, "Diseña un programa de referidos sin dinero en efectivo (mes de Pro gratis por invitar) con reglas anti-abuso y texto de comunicación", "hechos de la web", "mensual", ventas=True)
def referidos_propuesta(ctx):
    L = ["**Idea:** cada usuario obtiene un enlace; si un invitado crea cuenta y se mantiene activo 14 días, ambos reciben un mes de Pro gratis.",
         "**Reglas anti-abuso:** una recompensa por invitado verificado, máximo 3 meses por persona, sin pagos en efectivo.",
         "**Necesita:** almacén de altas (SUSCRIPTORES_URL) y que el dueño apruebe el coste (meses gratis). No se activa solo.",
         "**Texto:** «Invita a un amigo al escáner gratis. Si le sirve, los dos ganáis un mes de Pro.»"]
    ctx.propuesta("referidos_propuesta", "Programa de referidos (propuesta)", "\n".join(L), "propuesta (requiere aprobación)")
    return {"resumen": "Programa de referidos diseñado (propuesta)"}


@motor("calendario_estacional", R_CREC, "Calendario de campañas por hitos reales del mercado (temporada de resultados, Fed, IPC, fin de año, declaración de impuestos) con el contenido de cada uno", "calendario.json + fechas fijas", "mensual", ventas=True)
def calendario_estacional(ctx):
    ev = (ctx.json("calendario.json", {}) or {}).get("eventos", [])[:6]
    L = ["| Cuándo | Gancho de contenido | Pieza |", "|---|---|---|"] + ["| %s | Qué es y qué mirar: %s | hilo + carrusel + correo |" % (e["fecha"], e["nombre"]) for e in ev]
    L += ["| Ene | Propósitos: ordenar tu proceso de análisis | guía de gestión del riesgo |", "| Abr | Declaración de impuestos y ganancias de capital (solo informativo) | guía general |",
          "| Jul/Oct | Temporada de resultados: cómo leer un gap | guía de ATR y gaps |"]
    ctx.propuesta("calendario_estacional", "Calendario de campañas", "\n".join(L), "calendario de ventas")
    return {"resumen": "Calendario con %d hitos económicos próximos" % len(ev)}


@motor("competencia_posicion", R_CONV, "Convierte el estudio de competencia (TradingView, Finviz, StockAnalysis) en brechas: qué hacen ellos en SEO, hreflang e idiomas que nosotros no", "data/competencia.json", "semanal", ventas=True)
def competencia_posicion(ctx):
    c = ctx.json("data/competencia.json", {}) or {}
    filas = []
    for u, d in c.items():
        if isinstance(d, dict) and d.get("titulo"):
            filas.append("- %s: JSON-LD %s · FAQ %s · hreflang %s · idiomas visibles %s" % (u, d.get("json_ld"), d.get("faq"), d.get("hreflang"), d.get("idiomas_visibles")))
    propias = "Nosotros: JSON-LD sí, FAQ en %s páginas, hreflang ES/EN." % sum(1 for h in ctx.paginas().values() if "FAQPage" in h)
    ctx.propuesta("competencia_posicion", "Posicionamiento frente a la competencia", "\n".join(filas) + "\n\n" + propias + "\n\nVentaja diferencial que ningún competidor muestra: resultados medidos en público, buenos y malos (/transparencia/).", "análisis")
    return {"resumen": "%d competidores analizados; diferencial: transparencia pública de resultados" % len(filas)}


@motor("afiliados_brokers", R_CREC, "Lista de socios posibles (educadores de trading, newsletters, comunidades) con propuesta de colaboración transparente y aviso de afiliación obligatorio", "ideas + hechos", "mensual", ventas=True, ia=True)
def afiliados_brokers(ctx):
    pl = ("- Educadores y YouTubers de análisis técnico (ES/EN): acceso Pro gratis a cambio de reseña honesta, con aviso «contenido patrocinado».\n- Newsletters de mercados: intercambio de menciones.\n"
          "- Comunidades de Telegram/Discord de inversión: sesión gratuita sobre cómo leer el escáner.\n- Universidades y clubes de finanzas: acceso gratuito educativo.\n"
          "Regla: toda colaboración remunerada se declara como tal; no se prometen resultados.")
    entrega(ctx, "afiliados_brokers", "Socios y colaboraciones", [_bloque(ctx, "Socios y plantilla", "Redacta una plantilla de contacto (ES y EN, 90 palabras) para proponer a educadores de trading una colaboración transparente con Nexus Terminal; sin promesas.", pl, 600)])
    return {"resumen": "Lista de socios y plantilla de contacto actualizadas"}


@motor("directorios_gratis", R_CREC, "Fichas listas para directorios gratuitos (Product Hunt, AlternativeTo, SaaSHub, BetaList, Indie Hackers, listas de GitHub) con descripción corta, larga y etiquetas", "hechos de la web", "mensual", ventas=True, ia=True)
def directorios_gratis(ctx):
    pl = ("**Nombre:** Nexus Terminal\n**Eslogan:** Free stock, crypto and forex scanner that publishes its own track record\n**Corta (≤ 60):** Escáner gratis con resultados medidos en público\n"
          "**Larga:** Nexus Terminal analiza cada día miles de acciones, criptomonedas y divisas, explica cada lectura y publica en un historial abierto si acertó o no. Plan gratis y Pro 5 €/mes. Informativo; no asesoramiento.\n"
          "**Etiquetas:** stock scanner, technical analysis, crypto, forex, fintech, education\n**Sitios:** Product Hunt, AlternativeTo (alternativa a Finviz/TradingView screener), SaaSHub, BetaList, Indie Hackers, Hacker News «Show HN» (solo si aporta algo), awesome-lists en GitHub.")
    entrega(ctx, "directorios_gratis", "Fichas para directorios gratuitos", [_bloque(ctx, "Fichas", "Redacta la ficha (nombre, eslogan EN, descripción corta, larga y 6 etiquetas) para listar Nexus Terminal en directorios de producto. Sin promesas ni comparativas agresivas.", pl, 700)])
    return {"resumen": "Fichas de directorios listas (8 sitios)", "dueno": ["Crear cuentas gratuitas en Product Hunt/AlternativeTo/SaaSHub cuando quiera lanzar (fichas en propuestas/directorios_gratis.md)"]}


@motor("producthunt_lanzamiento", R_CREC, "Kit de lanzamiento en Product Hunt (primer comentario, 3 respuestas tipo, calendario de 1 semana) basado en la transparencia como diferencial", "hechos de la web", "mensual", ventas=True, ia=True)
def producthunt_lanzamiento(ctx):
    pl = ("**Primer comentario del fundador:** Construimos un escáner diario y publicamos todos sus resultados, también los malos. Hoy no hemos demostrado ventaja sobre el mercado y lo decimos en la web. Queremos feedback honesto.\n"
          "**Respuestas tipo:** ¿es asesoramiento? (no); ¿de dónde salen los datos? (último cierre, fuentes públicas); ¿por qué gratis? (plan gratis con límites; Pro 5 €/mes).\n"
          "**Calendario:** L preparar ficha · M-X pedir feedback a contactos reales · J lanzar · V responder a todos.")
    entrega(ctx, "producthunt_lanzamiento", "Kit de lanzamiento", [_bloque(ctx, "Kit", "Escribe el primer comentario del fundador y 3 respuestas tipo para un lanzamiento en Product Hunt de Nexus Terminal; honesto y sin promesas.", pl, 600)])
    return {"resumen": "Kit de lanzamiento preparado"}


@motor("prensa_pitches", R_CREC, "Ángulos de prensa y respuestas a periodistas sobre «un escáner que publica sus malos resultados» (fintech honesto) con datos reales", "hechos + transparencia", "mensual", ventas=True, ia=True)
def prensa_pitches(ctx):
    pl = ("**Ángulo 1:** El escáner que publica sus pérdidas: así se ve un historial sin maquillaje (datos reales de /transparencia/).\n**Ángulo 2:** Por qué el análisis técnico necesita medirse en público.\n"
          "**Ángulo 3:** Cartera de prueba con dinero ficticio: qué habría pasado.\nContacto: %s. Todo informativo; no asesoramiento." % EMAIL)
    entrega(ctx, "prensa_pitches", "Ángulos de prensa", [_bloque(ctx, "Ángulos y nota", "Redacta 3 ángulos de prensa y una nota de 150 palabras sobre Nexus Terminal, centrada en la transparencia. Sin promesas.", pl, 700)])
    return {"resumen": "3 ángulos de prensa renovados"}


@motor("landing_hispanos", R_SEO, "Propone páginas para el público hispano (análisis técnico en español, escáner gratis, bolsa de EE. UU. desde Latinoamérica) con intención de búsqueda", "lista de búsquedas + páginas", "mensual", ventas=True)
def landing_hispanos(ctx):
    q = ["escáner de acciones gratis en español", "cómo invertir en la bolsa de estados unidos desde latinoamérica (solo informativo)", "análisis técnico en español para principiantes", "qué es una señal técnica en bolsa", "acciones de EE. UU. más líquidas hoy"]
    cub = " ".join(texto_plano(h)[:300].lower() for h in ctx.paginas().values())
    falta = [x for x in q if sum(1 for w in re.findall(r"[a-záéíóúñ]{5,}", x) if w in cub) < 2]
    ctx.propuesta("landing_hispanos", "Páginas para el público hispano", "\n".join("- %s" % x for x in (falta or q)), "propuesta de SEO")
    return {"resumen": "%d búsquedas hispanas sin cubrir" % len(falta)}


@motor("resenas_reales", R_CREC, "Gestiona solo opiniones REALES (con permiso, origen y fecha); descarta cualquier otra y prepara la petición honesta a usuarios", "data/opiniones.json", "semanal", ventas=True)
def resenas_reales(ctx):
    op = (ctx.json("data/opiniones.json", {"opiniones": []}) or {}).get("opiniones", [])
    ok = [o for o in op if o.get("permiso") and o.get("texto") and o.get("origen") and o.get("fecha")]
    pet = "Asunto: ¿Qué mejorarías de Nexus Terminal?\n\nSi llevas un tiempo usando el escáner, cuéntanos con sinceridad qué te sirve y qué no. Solo publicaremos tu opinión con tu permiso por escrito; las críticas también cuentan. Responde a este correo (%s)." % EMAIL
    ctx.propuesta("resenas_reales", "Petición de opiniones reales", pet + "\n\nOpiniones válidas: %d." % len(ok), "borrador de email")
    return {"resumen": "%d opiniones reales válidas; no se inventa ninguna" % len(ok), "metricas": {"validas": len(ok)}}


@motor("telegram_comunidad", R_EMAIL, "Plan semanal para los canales de Telegram ES/EN: 7 mensajes con datos del día (amplitud, eventos, valor destacado) y reglas de moderación; pasan por «No publicar»", "data/contenido_*.json", "semanal", ventas=True, ia=True)
def telegram_comunidad(ctx):
    pl = ("L: resumen del cierre (amplitud) · M: guía del indicador de la semana · X: eventos económicos · J: RSI extremos del cierre (educativo) · V: balance de la semana en datos · S: pregunta de la comunidad · D: recordatorio de límites y transparencia.\n"
          "Moderación: nada de promesas, no se aceptan «señales» de terceros, enlaces solo oficiales.")
    entrega(ctx, "telegram_comunidad", "Plan semanal de Telegram", [_bloque(ctx, "Plan semanal", "Diseña el calendario semanal de 7 mensajes para un canal de Telegram de mercados (datos reales del cierre, educativo, sin recomendaciones).", pl, 700)])
    return {"resumen": "Plan semanal de Telegram renovado"}


@motor("alianzas_educadores", R_CREC, "Prepara contactos con clubes de finanzas universitarios, bibliotecas y educadores: sesión gratuita «cómo leer un escáner sin humo» con material listo", "ideas + hechos", "mensual", ventas=True, ia=True)
def alianzas_educadores(ctx):
    pl = ("**Oferta:** sesión de 45 min gratuita (online) sobre lectura de indicadores y gestión del riesgo, con acceso Pro de cortesía para el club.\n**Material:** presentación basada en /indicadores/ y /transparencia/.\n"
          "**Mensaje:** Hola, somos Nexus Terminal; ofrecemos una sesión educativa gratuita y sin compromiso. Contenido informativo, no asesoramiento.")
    entrega(ctx, "alianzas_educadores", "Alianzas con educadores", [_bloque(ctx, "Mensaje", "Redacta un mensaje corto (ES y EN) para proponer a un club de finanzas una sesión educativa gratuita.", pl, 400)])
    return {"resumen": "Mensaje de alianzas con educadores preparado"}


@motor("backlinks_prospectos", R_SEO, "Lista de páginas objetivo para conseguir enlaces (listados de «mejores escáneres gratis», recursos educativos) y plantilla de contacto útil", "ideas", "mensual", ventas=True, ia=True)
def backlinks_prospectos(ctx):
    pl = ("- Listados «best free stock screeners/scanners» (EN) y «mejores herramientas gratis de bolsa» (ES): pedir inclusión con nuestra página de transparencia como diferencial.\n"
          "- Páginas de recursos de bibliotecas y universidades de finanzas: ofrecer las guías de indicadores.\n- Foros y blogs de trading: aportar una guía útil, no spam.\n"
          "Plantilla: «Hola, vi tu listado de escáneres gratuitos. Nexus Terminal publica sus resultados medidos en público (nexusterminalalerts.com/transparencia/). Si te parece útil, podría encajar.»")
    entrega(ctx, "backlinks_prospectos", "Prospectos de enlaces", [_bloque(ctx, "Prospectos", "Da 8 tipos de páginas objetivo para conseguir enlaces para un escáner gratuito de acciones y una plantilla de contacto de 60 palabras. Sin spam.", pl, 500)])
    return {"resumen": "Prospectos de enlaces actualizados"}
