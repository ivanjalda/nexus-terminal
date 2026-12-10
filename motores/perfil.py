# -*- coding: utf-8 -*-
"""Perfil del negocio: Nexus Terminal (nexusterminalalerts.com). Equipo Vector. Solo este negocio."""
MARCA = "Nexus Terminal"
EQUIPO = "Vector"
EQUIPO_FIRMA = "Equipo Vector · Nexus Terminal"
JEFE_EQUIPO = "Jefatura de Vector"
DIRECCION_TXT = "ALTAIR (Producto y Contenido)"
SITE = "https://nexusterminalalerts.com"
EMAIL = "contacto@nexusterminalalerts.com"
REPO = "ivanjalda/nexus-terminal"

MODULOS = ["m_auditoria", "m_datos", "m_contenido", "m_ventas", "m_social", "m_conversion", "m_captacion", "m_live", "m_datos2", "m_confianza"]

REGLAS_IA = ("Eres parte del equipo de Nexus Terminal, escáner de acciones, cripto y forex con lectura técnica diaria y resultados medidos en público. "
             "Contenido solo informativo y educativo. PROHIBIDO: prometer o insinuar rentabilidad, ganancias o resultados; garantías; 'sin riesgo'; recomendaciones de comprar o vender; "
             "consejos personalizados; predicciones seguras; cifras inventadas. Hechos reales de la web: las señales por ahora no han demostrado superar al mercado, "
             "la cartera de prueba usa dinero ficticio, los datos son del último cierre. Usa solo los datos que se te dan. Tono claro, honesto y profesional.")

ROLES = {
    "Analista de Datos y Señales": {"persona": "Vigila que los datos del escáner estén frescos, completos y sin trucos, y que cada número publicado se pueda comprobar.",
        "obsesion": "Que lo publicado coincida con lo medido, aunque salga mal.", "kpis": "frescura de datos, cobertura de mercados, integridad del historial"},
    "Jefa de SEO": {"persona": "Convierte búsquedas de análisis técnico y escáneres gratis en visitas con páginas rápidas, bilingües y con datos reales.",
        "obsesion": "Una página útil para cada búsqueda que podamos responder con honestidad.", "kpis": "páginas indexadas, brechas cerradas, errores técnicos = 0"},
    "Editor de Contenido Educativo": {"persona": "Explica indicadores y riesgos con palabras sencillas, sin humo ni promesas.",
        "obsesion": "Que quien lea entienda también lo que NO sabemos.", "kpis": "guías publicadas, legibilidad, frescura"},
    "Jefe de Crecimiento": {"persona": "Responsable de captar usuarios gratis y llevar a Pro a quien le sirva, sin presión ni urgencia falsa.",
        "obsesion": "Crecer con transparencia: los resultados medidos son nuestro argumento de venta.", "kpis": "cuentas gratis, paso a Pro, bajas"},
    "Responsable de Email y Telegram": {"persona": "Escribe los correos, el resumen diario y los mensajes del canal que el dueño aprueba.",
        "obsesion": "Cada mensaje aporta algo útil o no se envía.", "kpis": "suscriptores, aperturas, clics, bajas"},
    "Responsable de Redes": {"persona": "Prepara hilos, guiones y cartas de datos para X, TikTok, YouTube, Instagram y LinkedIn; todo pasa por el veto «No publicar».",
        "obsesion": "Imágenes reales de la web con el logo; nada de renders planos ni promesas.", "kpis": "piezas aprobadas, guardados, clics"},
    "Analista de Conversión": {"persona": "Mide las páginas como un visitante escéptico y propone pruebas de textos y botones.",
        "obsesion": "Cada página responde: qué es, cuánto cuesta, qué límites tiene y cómo empezar.", "kpis": "puntuación de conversión, pruebas lanzadas"},
    "Cumplimiento y Transparencia": {"persona": "Guardián de las reglas: cero promesas de rentabilidad, avisos visibles, dinero ficticio bien señalado, sin secretos en un repo público.",
        "obsesion": "Que nadie pueda sentirse engañado.", "kpis": "incumplimientos = 0, avisos presentes"},
    "Ingeniería Web": {"persona": "Mantiene la web rápida, accesible y sin enlaces rotos, a coste cero.",
        "obsesion": "Todo carga rápido y nada devuelve error.", "kpis": "enlaces rotos = 0, peso de JSON, ejecuciones en verde"},
}
ROLES_INTRO = "Roles del equipo Vector. Reportan a ALTAIR mediante INFORME_AL_DIRECTOR.md. La web no tiene tienda: su venta es el plan Pro por suscripción."
ROL_DE = {}

NECESITA_DUENO = [
    "Aprobar (o descartar) las propuestas de precio, referidos, correos y redes en `propuestas/`; nada de eso se aplica solo.",
    "Cuentas gratuitas por abrir para crecer: Product Hunt, AlternativeTo, directorios y comunidades (las fichas ya están en `propuestas/`).",
    "Si añades Brevo para el resumen diario por correo, aprobar la secuencia de bienvenida (propuestas/email_bienvenida.md).",
]

PERFIL = {"SITE": SITE, "EQUIPO_FIRMA": EQUIPO_FIRMA, "ROL_DE": ROL_DE, "REGLAS_IA": REGLAS_IA, "MARCA": MARCA, "EMAIL": EMAIL}

R_DAT, R_SEO, R_ED, R_CREC, R_EMAIL, R_RED, R_CONV, R_CUMP, R_ING = (
    "Analista de Datos y Señales", "Jefa de SEO", "Editor de Contenido Educativo", "Jefe de Crecimiento", "Responsable de Email y Telegram",
    "Responsable de Redes", "Analista de Conversión", "Cumplimiento y Transparencia", "Ingeniería Web")


def _l(id, rol, desc, fuente, freq, estado="activo", ventas=False):
    return {"id": id, "rol": rol, "desc": desc, "fuente": fuente, "freq": freq, "estado": estado, "ventas": ventas}


LEGACY = [
    _l("mantenimiento_kit", R_ING, "Comprueba los JSON, repara solo desde el historial de git y avisa de páginas caídas (kit/motores.py mantenimiento)", "git + web", "diario 05:20 (kit-motores.yml)"),
    _l("competencia_kit", R_CONV, "Lee páginas públicas de la competencia y apunta cambios e ideas (kit/motores.py competencia)", "páginas públicas", "diario 05:20 (kit-motores.yml)", ventas=True),
    _l("preparar_publicacion", R_RED, "Prepara la publicación diaria con aviso «🚫 No publicar» y veto de 2 h (kit preparar)", "datos + Telegram", "diario 08:05 (kit-motores.yml)", "activo si hay Telegram", ventas=True),
    _l("salir_publicacion", R_RED, "Publica en Facebook si nadie pulsó «No publicar» (kit salir)", "Meta API", "cada hora (kit-motores.yml)", "activo si hay token de Meta", ventas=True),
    _l("viralidad_kit", R_RED, "Puntúa ganchos, horarios y redes con alcance real (kit viralidad)", "Meta + analítica", "diario (kit-motores.yml)", "activo si hay token", ventas=True),
    _l("analitica_kit", R_CONV, "Lee el resumen anónimo del colector de analítica (kit analitica)", "colector propio", "diario (kit-motores.yml)", "en seco hasta configurar ANALITICA_URL"),
    _l("suscriptores_kit", R_EMAIL, "Recuento de suscriptores gratis/Pro sin tocar pagos (kit suscriptores)", "almacén de altas", "diario (kit-motores.yml)", "en seco hasta configurar SUSCRIPTORES_URL", ventas=True),
    _l("predicciones_semanales", R_DAT, "Resumen y previsión semanal, sin inventar con menos de 3 semanas reales (kit predicciones)", "analítica", "lunes (kit-motores.yml)"),
    _l("noticias", R_ED, "Lee titulares de mercado ES/EN cada 3 h (scripts/noticias.mjs)", "RSS públicos", "cada 3 h (noticias.yml)"),
    _l("tesoreria_prueba", R_DAT, "Cartera de prueba con dinero ficticio, cada noche (scripts/tesoreria.py)", "signals.json", "diario (tesoreria.yml)"),
    _l("indexnow", R_SEO, "Avisa a Bing/Yandex de páginas nuevas (scripts/indexnow.mjs)", "IndexNow", "diario (indexnow.yml)", ventas=True),
    _l("asistente_nexa", R_CONV, "Base de conocimiento del asistente virtual Nexa (asistente/motor.py)", "HTML del repo", "diario (asistente.yml)", ventas=True),
    _l("director_yarvis", R_ING, "Estado del negocio para YARVIS (yarvis/director.py)", "repo + web", "cada 3 h (director-yarvis.yml)"),
]
