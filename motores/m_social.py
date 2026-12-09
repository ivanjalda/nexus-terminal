# -*- coding: utf-8 -*-
"""Redes de Nexus Terminal. Solo borradores: la publicación real pasa por el aviso «No publicar» de Telegram. Sin promesas de rentabilidad."""
from base import motor, rotar
from perfil import R_RED, SITE
from m_ventas import _bloque, entrega

VISUAL = ("Imagen: captura REAL de la web (escáner o gráfico) con el logo de Nexus Terminal visible; prohibido: renders planos, "
          "capturas pixeladas o imágenes de dinero/coches (ver data/redes_calidad.json si existe).")
AVISO = "Contenido informativo, no asesoramiento financiero. Toda inversión conlleva riesgo de pérdida."
TEMAS = ["Qué mide el RSI y qué no", "Cómo leer una media móvil de 50 y 200 sesiones", "Por qué un cruce de medias no es una predicción",
         "Gestión del riesgo: cuánto arriesgar por operación", "Qué es la amplitud de mercado", "Volatilidad: ATR en 1 minuto",
         "Cómo medimos nuestras señales en público (y por qué)"]


def _dato(ctx):
    a = ctx.json("data/contenido_amplitud.json", {}) or {}
    return a.get("texto_es") or "Datos del último cierre en el escáner."


@motor("x_hilos_diarios", R_RED, "Hilo diario para X con el dato del cierre (amplitud, RSI extremos) y un enlace a la guía; borrador", "data/contenido_*.json", ventas=True, ia=True)
def x_hilos_diarios(ctx):
    pl = "1/ %s\n2/ Qué significa: lectura de impulso, no predicción.\n3/ Guía: %s/indicadores/\n4/ %s\n\n%s" % (_dato(ctx), SITE, AVISO, VISUAL)
    entrega(ctx, "x_hilos_diarios", "Hilo del día para X", [_bloque(ctx, "Hilo", "Escribe un hilo de X de 4 tuits (≤ 270 car.) con este dato del cierre: %s. Educativo, sin recomendar comprar o vender." % _dato(ctx), pl, 600)], "calendario de redes")
    return {"resumen": "Hilo diario preparado"}


@motor("tiktok_guiones", R_RED, "Guion de 25 s para TikTok/Reels sobre un indicador (rota cada día)", "banco de temas", "semanal", ventas=True, ia=True)
def tiktok_guiones(ctx):
    bl = []
    for t in rotar(TEMAS, 3):
        pl = "**Gancho:** %s\n**3 planos:** definición, ejemplo en el escáner, límite del indicador.\n**Cierre:** guía completa en el enlace. %s\n%s" % (t, AVISO, VISUAL)
        bl.append(_bloque(ctx, t, "Guion de TikTok de 25 s: gancho, 3 planos con texto en pantalla y cierre. Tema: %s. Educativo; sin promesas." % t, pl, 400))
    entrega(ctx, "tiktok_guiones", "Guiones de TikTok", bl, "calendario de redes")
    return {"resumen": "3 guiones de TikTok"}


@motor("youtube_guiones", R_RED, "Guion de vídeo largo (6-8 min) «cómo leer el escáner» o de un indicador, con capítulos y una sección honesta de límites", "banco de temas", "semanal", ventas=True, ia=True)
def youtube_guiones(ctx):
    t = rotar(TEMAS, 1, 3)[0]
    pl = "**Título:** %s\n**Capítulos:** 0:00 gancho · 0:30 qué es · 2:00 ejemplo real en el escáner · 4:30 límites y errores comunes · 6:00 cómo medimos nuestros resultados · 7:00 cierre.\n%s" % (t, AVISO)
    entrega(ctx, "youtube_guiones", "Guion de YouTube", [_bloque(ctx, t, "Guion de 7 min para YouTube sobre: %s. Con capítulos, un ejemplo y una sección de límites. Sin promesas." % t, pl, 900)], "calendario de redes")
    return {"resumen": "Guion de YouTube: " + t}


@motor("instagram_carruseles", R_RED, "Carrusel de 6 diapositivas sobre un indicador con capturas reales y logo", "banco de temas", "semanal", ventas=True, ia=True)
def instagram_carruseles(ctx):
    t = rotar(TEMAS, 1, 5)[0]
    pl = "**Tema:** %s\n1 portada · 2 qué es · 3 cómo se calcula · 4 ejemplo real · 5 su límite · 6 enlace a la guía y aviso.\n%s\n%s" % (t, AVISO, VISUAL)
    entrega(ctx, "instagram_carruseles", "Carrusel de Instagram", [_bloque(ctx, t, "Texto de 6 diapositivas de carrusel (≤ 30 palabras cada una) sobre: %s. Educativo; sin promesas." % t, pl, 500)], "calendario de redes")
    return {"resumen": "Carrusel: " + t}


@motor("linkedin_post", R_RED, "Publicación semanal para LinkedIn sobre medir en público (transparencia como método), con datos reales", "transparencia", "semanal", ventas=True, ia=True)
def linkedin_post(ctx):
    pl = "Medir en público es incómodo y útil. Nuestro historial de señales lo mostramos entero, incluidas las que fallan. Hoy no hemos demostrado ventaja sobre el mercado y lo decimos. Resultados: %s/transparencia/\n\n%s" % (SITE, AVISO)
    entrega(ctx, "linkedin_post", "Publicación de LinkedIn", [_bloque(ctx, "Post", "Escribe un post de LinkedIn de 150 palabras sobre la importancia de medir y publicar resultados, también los malos, en una herramienta de análisis de mercado. Sin promesas.", pl, 500)], "calendario de redes")
    return {"resumen": "Post de LinkedIn preparado"}


@motor("reddit_respuestas", R_RED, "Respuestas útiles (no promocionales) a preguntas frecuentes de comunidades de inversión; el enlace solo si aporta", "banco de temas", "semanal", ventas=True, ia=True)
def reddit_respuestas(ctx):
    pl = ("Pregunta tipo: «¿El RSI sirve para algo?» Respuesta: explicar qué mide, sus límites y un ejemplo; mencionar la herramienta solo si preguntan. "
          "Reglas: respetar las normas de cada comunidad, no spam, declarar que somos autores si se enlaza. " + AVISO)
    entrega(ctx, "reddit_respuestas", "Respuestas para comunidades", [_bloque(ctx, "Respuestas", "Redacta 3 respuestas útiles y no promocionales a preguntas típicas de principiantes sobre análisis técnico.", pl, 600)], "calendario de redes")
    return {"resumen": "Respuestas tipo preparadas"}
