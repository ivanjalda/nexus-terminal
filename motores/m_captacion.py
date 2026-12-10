# -*- coding: utf-8 -*-
"""Oleada 150 · captación y retención de Nexus Terminal (email, redes, comunidad, socios, contenido). Todo es PROPUESTA aprobable.
Cada pieza usa solo hechos medidos de la web: nunca promete rentabilidad ni presenta resultados simulados como reales."""
import json
import re

from base import HOY, esc, motor, rotar, texto_plano, titulo_de
from ayudas import bloques_ia, corto, dias_desde, md_tabla
from perfil import EMAIL, R_CONV, R_CREC, R_ED, R_EMAIL, R_RED, R_SEO, SITE

TELEGRAM = "https://t.me/nexus_terminal_Alerts"


def _mh(ctx):
    return ctx.json("mercado_hoy.json", {}) or {}


@motor("secuencia_reenganche", R_EMAIL, "Secuencia de 3 correos (ES y EN) para suscriptores que llevan 30 días sin abrir: lo que cambió en el mercado, una pregunta honesta y despedida amable", "hechos de la web", "mensual", ventas=True, ia=True)
def secuencia_reenganche(ctx):
    pl = ("**Correo 1 (día 30) · «Lo que ha cambiado en el mercado»:** 3 datos del último cierre (amplitud, eventos de la semana) y un enlace al escáner gratis.\n\n**Correo 2 (día 37) · «¿Qué mercado te interesa?»:** botones EE. UU. · cripto · divisas · Europa para ajustar el contenido.\n\n"
          "**Correo 3 (día 44) · «Nos despedimos»:** aviso claro de que dejaremos de escribir si no hay respuesta y enlace para quedarte. Sin urgencia falsa. Aviso: información, no asesoramiento; las señales no han demostrado superar al mercado.")
    ruta, n = bloques_ia(ctx, "secuencia_reenganche", "Secuencia de reenganche (borrador para Brevo)", [("ES", "Escribe en español 3 correos de reenganche (asunto + 90 palabras + CTA) para inactivos 30 días de Nexus Terminal. Sin promesas ni urgencia falsa.", pl),
                                                                                                    ("EN", "Write in English 3 re-engagement emails (subject + 90 words + CTA) for 30-day inactive subscribers of Nexus Terminal. No promises, no fake urgency.", pl)], "borrador de email")
    return {"resumen": "Secuencia de reenganche ES/EN redactada (%d con IA)" % n, "dueno": ["Aprobar la secuencia de reenganche y cargarla en Brevo"]}


@motor("segmentos_intereses", R_EMAIL, "Define los segmentos de la lista por mercado de interés (EE. UU., cripto, divisas, Europa, aprender) y qué envío recibe cada uno", "results.json + mercado_hoy.json", "mensual", ventas=True, aplica=True)
def segmentos_intereses(ctx):
    seg = {"eeuu": {"nombre": "Acciones de EE. UU.", "regla": "se apuntó desde /acciones/ o el escáner de acciones", "envio": "resumen de amplitud y RSI extremos"},
           "cripto": {"nombre": "Criptomonedas", "regla": "clics en cripto", "envio": "lectura técnica de las criptos del escáner"},
           "divisas": {"nombre": "Divisas", "regla": "clics en forex", "envio": "lectura de los 28 pares del escáner"},
           "europa": {"nombre": "Mercados europeos", "regla": "visita a Europa (Pro)", "envio": "resumen de Madrid, Londres, Fráncfort y París"},
           "aprender": {"nombre": "Aprender análisis técnico", "regla": "visita a /indicadores/ o /aprender.html", "envio": "una guía de indicador por semana"}}
    for k in seg:
        seg[k]["atributo_brevo"] = "INTERES=" + k
    ctx.aplicar("data/segmentos_brevo.json", json.dumps(seg, ensure_ascii=False, indent=1) + "\n")
    ctx.propuesta("segmentos_intereses", "Segmentos de la lista por interés", "Crear en Brevo un atributo `INTERES` y un segmento por fila.\n\n" + md_tabla(["Segmento", "Atributo", "Regla", "Envío"], [(v["nombre"], v["atributo_brevo"], v["regla"], v["envio"]) for v in seg.values()]), "email")
    return {"resumen": "%d segmentos por interés definidos (data/segmentos_brevo.json)" % len(seg), "dueno": ["Crear el atributo INTERES y los segmentos en Brevo (propuestas/segmentos_intereses.md)"]}


@motor("formulario_salida", R_CREC, "Propone el mensaje de salida (exit-intent) con el resumen gratuito del mercado para quien se va sin apuntarse, con reglas de respeto", "hechos de la web", "mensual", ventas=True, ia=True)
def formulario_salida(ctx):
    pl = ("**ES:** «Antes de irte: recibe gratis el resumen diario del mercado (amplitud, eventos y una guía). Solo tu correo; baja cuando quieras.»\n**EN:** «Before you go: get the free daily market summary (breadth, events and one guide). Just your email; unsubscribe any time.»\n\n"
          "**Reglas:** una vez por visita; solo en ordenador; nunca en sesion.html ni en el pago; se cierra con X o Esc; sin cuenta atrás falsa; consentimiento escrito junto al botón. **Medición:** altas con utm_medium=exit. Propuesta: no se instala nada sin aprobación.")
    ruta, n = bloques_ia(ctx, "formulario_salida", "Mensaje de salida con resumen gratis (propuesta)", [("Texto y reglas", "Escribe el texto (ES y EN, 25 palabras) y las reglas de respeto de una ventana de salida de Nexus Terminal que ofrece el resumen diario gratis a cambio del correo; sin urgencia falsa ni promesas.", pl)])
    return {"resumen": "Propuesta de mensaje de salida lista", "dueno": ["Aprobar el mensaje de salida antes de instalarlo"]}


@motor("encuesta_baja", R_EMAIL, "Redacta la encuesta de UNA pregunta para quien cancela Pro o se da de baja del resumen (ES/EN) y cómo leer las respuestas", "boletín + plan Pro", "mensual", ventas=True, ia=True)
def encuesta_baja(ctx):
    pl = ("**Pregunta (ES):** «¿Qué te hizo irte?» · el escáner no me sirvió · demasiados correos · los datos son del último cierre y necesito tiempo real · las señales no me convencieron · precio · otro.\n"
          "**One question (EN):** “What made you leave?” · scanner did not help · too many emails · I need real-time data · signals did not convince me · price · other.\n\n"
          "**Uso:** si «necesito tiempo real» supera el 30 %, decirlo antes en la web; si «las señales no me convencieron», reforzar /transparencia/. Sin pedir datos personales.")
    ruta, n = bloques_ia(ctx, "encuesta_baja", "Encuesta de baja (1 pregunta)", [("Encuesta", "Redacta la encuesta de una pregunta para quien cancela o se da de baja de Nexus Terminal (ES y EN): pregunta, 6 opciones, despedida amable.", pl)])
    return {"resumen": "Encuesta de baja de una pregunta lista", "dueno": ["Activar la encuesta en la baja de Brevo / cancelación de Stripe"]}


@motor("hitos_cliente", R_EMAIL, "Mensajes de hito para suscriptores (mes 1 y mes 3) con una guía de indicador útil y el resumen honesto del historial público", "hechos + guías", "mensual", ventas=True, ia=True)
def hitos_cliente(ctx):
    pl = ("**Mes 1 · «Un mes con Nexus»:** una guía para leer mejor el escáner (rota: RSI, medias, ATR) y el enlace a /transparencia/ con los resultados medidos hasta hoy.\n\n"
          "**Mes 3 · «¿Qué ha cambiado?»:** actualización del historial público (sea bueno o malo), qué funciones nuevas se han activado y pregunta de una línea. Sin promesas.")
    ruta, n = bloques_ia(ctx, "hitos_cliente", "Mensajes de hito del suscriptor", [("Hitos", "Escribe dos correos de hito (mes 1 y mes 3) para suscriptores de Nexus Terminal: guía útil, resumen honesto del historial público, sin promesas.", pl)])
    return {"resumen": "Mensajes de hito (mes 1 y 3) redactados", "dueno": ["Aprobar los mensajes de hito en Brevo"]}


@motor("reciclaje_contenido", R_RED, "Convierte el dato del cierre (amplitud, medias, extremos) en 5 piezas descriptivas (hilo, carrusel, guion corto, Telegram, boletín) con las cifras reales de hoy y sin dar recomendaciones", "mercado_hoy.json", "semanal", ventas=True)
def reciclaje_contenido(ctx):
    st = ((_mh(ctx).get("mercados") or {}).get("stocks") or {})
    a = st.get("amplitud") or {}
    if not a:
        return {"estado": "aviso", "resumen": "Sin datos de amplitud para reciclar hoy"}
    tot = max(1, a.get("suben", 0) + a.get("bajan", 0) + a.get("igual", 0))
    cuerpo = ("Datos del cierre del %s (EE. UU., %d valores): suben %d (%.0f %%), bajan %d (%.0f %%); %d sobre su media de 50 sesiones y %d por debajo; %d en máximos de 20 sesiones y %d en mínimos.\n\n"
              "- **Hilo (5 mensajes):** 1) cifra de amplitud, 2) qué mide la amplitud, 3) medias de 50/200, 4) máximos/mínimos de 20 sesiones, 5) enlace a la guía y al escáner. Cierre: «Esto describe el cierre; no predice».\n"
              "- **Carrusel (6):** portada con la fecha + 4 cifras + aviso.\n- **Guion de 25 s:** «Hoy cerraron al alza %.0f de cada 100 valores. ¿Qué significa?» + 2 frases + enlace.\n"
              "- **Telegram:** 3 líneas con las cifras + %s.\n- **Boletín:** párrafo corto + enlace a /indicadores/.\n\nTodo con el logo de Nexus Terminal; nada de promesas; pasa por «No publicar»." % (
                  st.get("fecha"), st.get("valores", tot), a.get("suben", 0), 100 * a.get("suben", 0) / tot, a.get("bajan", 0), 100 * a.get("bajan", 0) / tot, a.get("sobre50", 0), a.get("de50", 0), a.get("max20", 0), a.get("min20", 0),
                  100 * a.get("suben", 0) / tot, TELEGRAM))
    ctx.propuesta("reciclaje_contenido", "Piezas del cierre de hoy", cuerpo, "redes")
    return {"resumen": "5 piezas descriptivas preparadas con el cierre del %s" % st.get("fecha"), "acciones": ["Programar las piezas pasando por «No publicar»"]}


@motor("hora_optima", R_RED, "Calcula las mejores horas de publicación con el alcance real medido; mientras no haya datos propios usa ventanas ligadas al horario del mercado de EE. UU. y lo dice", "data/viralidad.json", "semanal", ventas=True)
def hora_optima(ctx):
    v = ctx.json("data/viralidad.json", {}) or {}
    propios = (v.get("publicaciones_medidas") or 0) >= 3
    ventanas = {"X": "08:00-09:30 ET (antes de la apertura) y 16:15-17:30 ET (tras el cierre)", "Telegram": "17:00-18:00 ET (resumen tras el cierre)", "TikTok/Reels": "18:00-21:00 ET", "YouTube": "fin de semana, mañana", "LinkedIn": "martes a jueves, 08:00-10:00 ET"}
    ctx.propuesta("hora_optima", "Horas de publicación", "Datos propios medidos: %s.\n\n" % ("sí (%d publicaciones)" % v.get("publicaciones_medidas") if propios else "NO todavía (%s). Se usan ventanas de partida ligadas al mercado y se ajustarán con datos reales" % (v.get("nota") or "sin medición")) + md_tabla(["Red", "Ventana"], list(ventanas.items())), "redes")
    return {"estado": "ok" if propios else "aviso", "resumen": "Horas de publicación %s" % ("calculadas con alcance real" if propios else "de partida (aún sin datos propios medidos)"),
            "acciones": [] if propios else ["Conectar la medición de alcance (token de Meta) para ajustar las horas"], "metricas": {"datos_propios": propios}}


@motor("colaboraciones_micro", R_RED, "Kit para 20 colaboraciones con cuentas pequeñas de finanzas y análisis técnico: perfil buscado, búsquedas, mensaje honesto y hoja de seguimiento (sin inventar cuentas)", "hechos de la web", "mensual", ventas=True, ia=True)
def colaboraciones_micro(ctx):
    pl = ("**Perfil buscado:** 1.000-30.000 seguidores, educación de análisis técnico o mercados, ES/EN, sin promesas de dinero fácil ni señales de pago.\n\n**Búsquedas:** #analisistecnico, #bolsa, #stockmarket, #technicalanalysis, #swingtrading (revisar que el contenido sea educativo).\n\n"
          "**Mensaje:** «Hola, soy del equipo de Nexus Terminal. Publicamos un escáner gratis que muestra también sus resultados malos. ¿Te gustaría probarlo y contar lo que opines, bueno o malo? Te damos acceso Pro gratis; si lo mencionas, indícalo como colaboración.»\n\n"
          "**Seguimiento:**\n" + md_tabla(["#", "Cuenta", "Red", "Contactada", "Respuesta"], [(i, "", "", "", "") for i in range(1, 21)]))
    ruta, n = bloques_ia(ctx, "colaboraciones_micro", "Kit de colaboraciones con cuentas pequeñas", [("Kit", "Escribe un mensaje honesto (ES y EN) para proponer a una cuenta pequeña de análisis técnico una colaboración con acceso Pro gratis, declarando que es colaboración; sin promesas.", pl)])
    return {"resumen": "Kit de 20 colaboraciones listo (hoja de seguimiento vacía: no se inventan cuentas)", "acciones": ["Buscar 5 cuentas reales con las búsquedas del kit"]}


@motor("programas_afiliados_nuevos", R_CREC, "Marco mensual para valorar programas de afiliación y diseñar el programa propio de embajadores (aviso FTC obligatorio, sin comisión sobre ganancias de nadie, solo propuesta)", "hechos de la web", "mensual", ventas=True, ia=True)
def programas_afiliados_nuevos(ctx):
    pl = ("**Puntuación de un programa (0-10):** reputación (3) + condiciones claras (2) + afinidad con educación (2) + sin promesas de rentabilidad (2) + pago sin coste para nosotros (1). No se listan programas que promuevan señales de pago o trading con apalancamiento.\n\n"
          "**Programa propio de embajadores (propuesta):** quien recomiende Nexus recibe acceso Pro gratis mientras mantenga N altas verificadas; sin dinero en efectivo; aviso «colaboración» obligatorio; enlace con UTM propio (data/utm_enlaces.json).\n\n"
          "**Búsquedas del mes:** «programa de afiliados educación financiera», «affiliate program fintech education», «partner program stock market education».\n**Dueño:** decidir si se abre el programa y la recompensa.")
    ruta, n = bloques_ia(ctx, "programas_afiliados_nuevos", "Programas de afiliación: criterios y programa propio", [("Marco", "Diseña un programa de embajadores para Nexus Terminal con recompensa NO monetaria, reglas FTC de divulgación y 5 criterios para valorar programas de afiliación del sector; sin promesas.", pl)])
    return {"resumen": "Marco de afiliación y programa propio de embajadores redactado", "dueno": ["Decidir si se abre el programa de embajadores y su recompensa"]}


@motor("moderacion_comunidad", R_RED, "Reglas, bienvenida y resumen semanal para el canal de Telegram de Nexus y comprobación de que la web lo enlaza en ES y EN", "páginas + canal público", "semanal", ventas=True)
def moderacion_comunidad(ctx):
    pag = ctx.paginas()
    es = sum(1 for r, h in pag.items() if not r.startswith("en/") and "t.me/nexus_terminal_Alerts" in h)
    en = sum(1 for r, h in pag.items() if r.startswith("en/") and "t.me/nexus_terminal_Alerts" in h)
    cuerpo = ("**Canal:** %s · enlazado en %d páginas ES y %d EN.\n\n**Reglas (ES/EN):** 1) Respeto. 2) Educación, no recomendaciones de comprar o vender. 3) Sin capturas de beneficios ni promesas. 4) Sin enlaces ajenos ni spam. 5) Dudas de pago: %s.\n\n"
              "**Bienvenida:** «Bienvenido/a. Aquí publicamos una lectura diaria del mercado y los resultados medidos de Nexus, también los malos. Información, no asesoramiento.»\n\n"
              "**Resumen semanal (plantilla):** amplitud de la semana · eventos de la próxima · una guía · una pregunta respondida." % (TELEGRAM, es, en, EMAIL))
    ctx.propuesta("moderacion_comunidad", "Canal de Telegram: reglas y rutina semanal", cuerpo, "comunidad")
    return {"estado": "ok" if es and en else "aviso", "resumen": "Telegram enlazado en %d páginas ES y %d EN" % (es, en), "acciones": [] if es and en else ["Enlazar el canal de Telegram también en las páginas en inglés"]}


@motor("paginas_long_tail", R_SEO, "Redacta cada semana el borrador de 2 páginas de cola larga (búsquedas de análisis técnico con datos reales) para las búsquedas objetivo sin página propia", "lista de búsquedas + páginas", "semanal", ventas=True, ia=True)
def paginas_long_tail(ctx):
    qs = [("es", "qué es el rsi sobrecompra y sobreventa"), ("es", "cómo leer el cruce de medias móviles"), ("es", "qué es el atr y cómo se usa para el riesgo"), ("es", "cómo funciona un escáner de acciones"), ("es", "diferencia entre tendencia alcista y lateral"),
          ("en", "what does rsi above 70 mean"), ("en", "how to read a moving average crossover"), ("en", "what is atr in trading"), ("en", "how does a stock scanner work"), ("en", "difference between uptrend and sideways market")]
    cub = " ".join((titulo_de(h) + " " + texto_plano(h)[:600]).lower() for h in ctx.paginas().values())
    falta = [(l, q) for l, q in qs if sum(1 for w in re.findall(r"[a-záéíóúñ0-9]{4,}", q) if w in cub) / max(1, len(re.findall(r"[a-záéíóúñ0-9]{4,}", q))) < 0.7]
    specs = []
    for lang, q in rotar(falta, 2):
        pl = "# %s\n\n## Esquema\n1. Respuesta corta (40-60 palabras)\n2. Cómo se calcula o se lee\n3. Ejemplo con un dato real del escáner (último cierre)\n4. Límites: no predice el precio\n5. FAQ (3)\n6. Enlace al escáner gratis y a la guía correspondiente\n\nAviso: informativo; no es asesoramiento financiero." % q
        specs.append(("%s · %s" % (lang.upper(), q), "Escribe en %s una página educativa para la búsqueda «%s» (600-800 palabras): respuesta corta, cómo se lee, un ejemplo ilustrativo SIN cifras inventadas, límites, 3 FAQ, aviso. Sin promesas ni recomendaciones de compra." % ("español" if lang == "es" else "inglés", q), pl))
    ruta, n = bloques_ia(ctx, "paginas_long_tail", "Borradores de páginas de cola larga", specs, "borrador de página", 1500)
    return {"resumen": "%d borradores de cola larga (de %d búsquedas sin página; %d con IA)" % (len(specs), len(falta), n), "acciones": ["Revisar y publicar: " + specs[0][0]] if specs else [], "metricas": {"brechas": len(falta)}}


@motor("refresco_contenido", R_ED, "Marca las guías y páginas sin fecha visible de actualización y redacta qué refrescar (datos, preguntas, enlaces) para mantener la frescura", "guías /indicadores", "semanal")
def refresco_contenido(ctx):
    sin_fecha = []
    for r, h in ctx.paginas().items():
        if r.startswith(("indicadores/", "en/indicators/")) and not r.endswith("index.html") and not re.search(r"actualizado|updated|dateModified|datePublished", h, re.I):
            sin_fecha.append(r)
    cuerpo = "## Guías sin fecha de actualización visible\n" + ("\n".join("- " + s for s in sin_fecha) or "- Ninguna") + "\n\n## Qué refrescar\n1. «Actualizado el…» visible y dateModified en el JSON-LD.\n2. Un ejemplo con datos del último cierre (sin recomendar).\n3. Dos preguntas frecuentes nuevas.\n4. Enlaces internos al escáner y a /transparencia/."
    ctx.propuesta("refresco_contenido", "Contenido por refrescar", cuerpo, "contenido")
    return {"estado": "ok" if not sin_fecha else "aviso", "resumen": "%d guías sin fecha visible de actualización" % len(sin_fecha), "acciones": ["Añadir fecha de actualización a " + sin_fecha[0]] if sin_fecha else []}
