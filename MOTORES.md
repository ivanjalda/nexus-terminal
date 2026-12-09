# MOTORES — Nexus Terminal

Equipo **Vector** (ALTAIR (Producto y Contenido)). Total: **84 motores reales** (13 existentes que ya funcionaban + 71 nuevos). Motores nuevos de ventas/captación: 37 de 71 (≥ la mitad). Todos trabajan solo dentro de este negocio.

Los motores nuevos corren juntos en UNA pasada diaria (`motores/ejecutar.py`, workflow `motores.yml`, menos de 4 minutos); los semanales y mensuales rotan solos por día. Los existentes mantienen sus propios workflows.

Reglas: nada de precios, pagos, Stripe, códigos de descuento, correos a clientes ni publicaciones públicas sin aprobación (quedan como PROPUESTA en `propuestas/` o pasan por el aviso de Telegram «🚫 No publicar»). Sin secretos ni datos personales en el repo.

| # | Motor | Rol | Qué hace | Datos | Frecuencia | Ventas | Estado |
|---|---|---|---|---|---|---|---|
| 1 | mantenimiento_kit | Ingeniería Web | Comprueba los JSON, repara solo desde el historial de git y avisa de páginas caídas (kit/motores.py mantenimiento) | git + web | diario 05:20 (kit-motores.yml) |  | activo |
| 2 | competencia_kit | Analista de Conversión | Lee páginas públicas de la competencia y apunta cambios e ideas (kit/motores.py competencia) | páginas públicas | diario 05:20 (kit-motores.yml) | sí | activo |
| 3 | preparar_publicacion | Responsable de Redes | Prepara la publicación diaria con aviso «🚫 No publicar» y veto de 2 h (kit preparar) | datos + Telegram | diario 08:05 (kit-motores.yml) | sí | activo si hay Telegram |
| 4 | salir_publicacion | Responsable de Redes | Publica en Facebook si nadie pulsó «No publicar» (kit salir) | Meta API | cada hora (kit-motores.yml) | sí | activo si hay token de Meta |
| 5 | viralidad_kit | Responsable de Redes | Puntúa ganchos, horarios y redes con alcance real (kit viralidad) | Meta + analítica | diario (kit-motores.yml) | sí | activo si hay token |
| 6 | analitica_kit | Analista de Conversión | Lee el resumen anónimo del colector de analítica (kit analitica) | colector propio | diario (kit-motores.yml) |  | en seco hasta configurar ANALITICA_URL |
| 7 | suscriptores_kit | Responsable de Email y Telegram | Recuento de suscriptores gratis/Pro sin tocar pagos (kit suscriptores) | almacén de altas | diario (kit-motores.yml) | sí | en seco hasta configurar SUSCRIPTORES_URL |
| 8 | predicciones_semanales | Analista de Datos y Señales | Resumen y previsión semanal, sin inventar con menos de 3 semanas reales (kit predicciones) | analítica | lunes (kit-motores.yml) |  | activo |
| 9 | noticias | Editor de Contenido Educativo | Lee titulares de mercado ES/EN cada 3 h (scripts/noticias.mjs) | RSS públicos | cada 3 h (noticias.yml) |  | activo |
| 10 | tesoreria_prueba | Analista de Datos y Señales | Cartera de prueba con dinero ficticio, cada noche (scripts/tesoreria.py) | signals.json | diario (tesoreria.yml) |  | activo |
| 11 | indexnow | Jefa de SEO | Avisa a Bing/Yandex de páginas nuevas (scripts/indexnow.mjs) | IndexNow | diario (indexnow.yml) | sí | activo |
| 12 | asistente_nexa | Analista de Conversión | Base de conocimiento del asistente virtual Nexa (asistente/motor.py) | HTML del repo | diario (asistente.yml) | sí | activo |
| 13 | director_yarvis | Ingeniería Web | Estado del negocio para YARVIS (yarvis/director.py) | repo + web | cada 3 h (director-yarvis.yml) |  | activo |
| 14 | titulos_meta | Jefa de SEO | Audita títulos y descripciones: longitud, vacíos y duplicados en todas las páginas | HTML del repo | diaria |  | aviso |
| 15 | schema_json | Jefa de SEO | Valida que todo el JSON-LD (schema.org) de cada página sea JSON correcto y tenga los campos básicos | HTML del repo | diaria |  | ok |
| 16 | hreflang_pares | Jefa de SEO | Comprueba que cada página con hreflang tenga su par recíproco ES/EN y que apunte a una página que existe | HTML del repo | diaria |  | ok |
| 17 | sitemap_cobertura | Jefa de SEO | Compara las páginas del repo con sitemap.xml (faltan, sobran, fechas) y valida robots.txt | sitemap.xml + HTML | diaria |  | ok |
| 18 | enlaces_rotos | Ingeniería Web | Revisa todos los enlaces internos de todas las páginas y lista los que no llevan a ningún archivo | HTML del repo | diaria |  | ok |
| 19 | alt_imagenes | Jefa de SEO | Pone texto alternativo (alt) a las imágenes sin él en artículos y guías (accesibilidad + SEO de imágenes) | HTML de artículos/guías | diaria |  | ok |
| 20 | encabezados | Jefa de SEO | Revisa que cada página tenga un único H1 y que los niveles H2/H3 sigan un orden lógico | HTML del repo | diaria |  | ok |
| 21 | accesibilidad | Ingeniería Web | Comprueba lo básico de accesibilidad: idioma, viewport, texto de enlaces, contraste declarado y etiquetas de formulario | HTML del repo | diaria |  | ok |
| 22 | contenido_delgado | Editor de Contenido Educativo | Detecta páginas con muy poco texto (riesgo de contenido pobre para Google) y propone ampliarlas | HTML del repo | diaria |  | ok |
| 23 | claims_cumplimiento | Cumplimiento y Transparencia | Rastrea todas las páginas y datos en busca de promesas de ganancias, garantías o «sin riesgo» (inversión: tolerancia cero) | HTML + JSON del repo | diaria |  | ok |
| 24 | disclaimers | Cumplimiento y Transparencia | Comprueba que cada página con contenido de inversión lleve el aviso «no es asesoramiento financiero / riesgo de pérdida» | HTML del repo | diaria |  | ok |
| 25 | secretos_pii | Cumplimiento y Transparencia | Busca claves, tokens y correos personales en un repositorio público (se avisa sin mostrar el valor) | todo el repo | diaria |  | aviso |
| 26 | email_marca | Cumplimiento y Transparencia | Verifica que el único contacto visible sea el correo de la marca y que no aparezca ningún gmail personal en las páginas | HTML del repo | diaria |  | ok |
| 27 | uptime_urls | Ingeniería Web | Comprueba que la portada, el escáner, los datos y las guías respondan 200 desde internet | nexusterminalalerts.com | diaria |  | ok |
| 28 | actions_salud | Ingeniería Web | Lee las últimas ejecuciones de GitHub Actions de este repo y avisa de las que fallaron en las últimas 24 h | GitHub API | diaria |  | aviso |
| 29 | cobertura_legal | Cumplimiento y Transparencia | Comprueba que legal.html ES y EN existan y estén enlazadas en el pie de las páginas principales y generadas | HTML del repo | diaria |  | ok |
| 30 | peso_paginas | Ingeniería Web | Mide el peso de páginas, imágenes y JSON públicos (results.json pesa en cada visita) y propone aligerar | archivos del repo | diaria |  | ok |
| 31 | json_publicos_salud | Ingeniería Web | Valida que todos los JSON públicos de la raíz y de data/ sean correctos y que sus fechas «generado» no estén caducadas | *.json del repo | diaria |  | aviso |
| 32 | i18n_pares | Jefa de SEO | Comprueba que cada página tenga su equivalente en el otro idioma declarado con hreflang y que el selector ES/EN lleve a una página real | HTML del repo | diaria |  | ok |
| 33 | enlaces_externos | Ingeniería Web | Prueba una muestra rotatoria de enlaces externos (fuentes, Telegram, pagos) y avisa de los que devuelven error | web pública | semanal |  | ok |
| 34 | frescura_datos | Analista de Datos y Señales | Mide la edad de los datos del escáner, pronósticos y noticias (con fines de semana y festivos) y avisa si algo se paró | results.json + prediccion.json + noticias.json | diaria |  | ok |
| 35 | cobertura_mercados | Analista de Datos y Señales | Cuenta activos rastreados, elegibles y señales por mercado (EE. UU., cripto, forex y bolsas del mundo) | results.json + results_mundo.json | diaria |  | ok |
| 36 | calidad_senales | Analista de Datos y Señales | Audita cada activo del escáner: precios, RSI en rango, medias presentes, stop sugerido coherente y veredicto válido | results.json | diaria |  | aviso |
| 37 | rendimiento_senales | Analista de Datos y Señales | Calcula con honestidad el acierto, el retorno medio y el exceso frente a la base de las señales cerradas, por mercado y lado | data/signals.json | diaria |  | ok |
| 38 | peores_senales | Analista de Datos y Señales | Lista las 10 peores señales cerradas y qué tenían en común (RSI, fuerza de tendencia) para mejorar las reglas con datos | data/signals.json | diaria |  | ok |
| 39 | calibracion_pronosticos | Analista de Datos y Señales | Resume la calibración pública de los pronósticos por mercado: acierto, azar y exceso (hoy «sin ventaja» y se dice) | prediccion.json | diaria |  | ok |
| 40 | amplitud_mercado | Analista de Datos y Señales | Calcula la amplitud del mercado de EE. UU. (suben/bajan, sobre medias, máximos/mínimos de 20 días) y la deja lista como contenido diario | mercado_hoy.json | diaria | sí | ok |
| 41 | rsi_extremos | Editor de Contenido Educativo | Lista los valores líquidos con RSI más alto y más bajo del cierre (materia prima para contenido educativo sobre sobrecompra/sobreventa) | results.json | diaria | sí | ok |
| 42 | cruces_sma | Editor de Contenido Educativo | Detecta valores líquidos donde la media de 20 sesiones se acaba de cruzar o está a menos de 1 % de la de 50 (ejemplos para explicar cruces de medias) | results.json | diaria | sí | ok |
| 43 | cerca_maximos | Editor de Contenido Educativo | Lista valores líquidos a menos de 1 % de su máximo de 20 sesiones y a menos de 1 % de su mínimo (para explicar rupturas y soportes con ejemplos reales) | results.json | diaria | sí | ok |
| 44 | volatilidad_ranking | Analista de Datos y Señales | Ordena los 300 valores más líquidos por volatilidad (ATR %) para identificar activos donde el stop sugerido es amplio | results.json | diaria |  | ok |
| 45 | liquidez_volumen | Analista de Datos y Señales | Mide cuántas señales recaen en activos poco líquidos (volumen diario bajo) y propone un filtro de liquidez mínimo | results.json | diaria |  | ok |
| 46 | historial_integridad | Analista de Datos y Señales | Garantiza que el historial público no se retoque: compara las señales cerradas con la huella de ayer y avisa si alguna cambia o desaparece | data/signals.json | diaria |  | ok |
| 47 | tesoreria_auditoria | Analista de Datos y Señales | Audita la cartera de prueba: que siga marcada como dinero ficticio, que las cifras sumen y que el drawdown se comunique | data/tesoreria.json | diaria |  | ok |
| 48 | noticias_calidad | Editor de Contenido Educativo | Revisa los titulares guardados: frescura, duplicados, número de fuentes y que no haya titulares con promesas de rentabilidad | noticias.json | diaria |  | ok |
| 49 | calendario_eventos | Editor de Contenido Educativo | Prepara la lista de eventos económicos de los próximos 14 días (IPC, Fed, empleo…) como contenido educativo de «qué mirar esta semana» | calendario.json | diaria | sí | ok |
| 50 | verificacion_fuentes | Analista de Datos y Señales | Resume la verificación cruzada de precios contra una segunda fuente por mercado y avisa de los que no se pueden verificar | verificacion.json | diaria |  | ok |
| 51 | consistencia_mercados | Analista de Datos y Señales | Compara las fechas de datos entre results.json, mercado_hoy.json y prediccion.json para detectar páginas que muestran cierres distintos | varios JSON | diaria |  | ok |
| 52 | senales_abiertas_riesgo | Analista de Datos y Señales | Revisa las señales abiertas: cuántas, concentración por mercado y lado, y las que llevan más de 20 días abiertas | data/signals.json | diaria |  | ok |
| 53 | indicadores_hub | Editor de Contenido Educativo | Publica las guías de indicadores (RSI, medias, ATR, soportes, tendencia, riesgo) ES/EN con FAQ y datos estructurados, enlazadas al escáner | contenido educativo propio | diaria | sí | ok |
| 54 | paginas_simbolos | Jefa de SEO | Publica una página por cada uno de los 40 valores más líquidos de EE. UU. (ES/EN) con su lectura técnica del último cierre, solo si los datos están frescos | results.json | diaria | sí | ok |
| 55 | transparencia_pagina | Analista de Datos y Señales | Publica /transparencia/ (ES/EN) con los resultados reales y medidos de las señales y de la cartera de prueba, buenos o malos, actualizados cada día | data/rendimiento_senales.json + tesoreria.json | diaria | sí | ok |
| 56 | faq_nexus | Editor de Contenido Educativo | Publica /preguntas/ (ES/EN): preguntas frecuentes reales sobre qué es Nexus, qué cuesta, qué límites tiene y cómo se miden las señales, con datos estructurados FAQPage | contenido de la web | diaria | sí | ok |
| 57 | seo_brechas | Jefa de SEO | Compara búsquedas objetivo de análisis técnico y escáneres (EN/ES) con las páginas existentes y propone las que faltan | lista de búsquedas + páginas del repo | semanal | sí | ok |
| 58 | embudo_gratis_pro | Jefe de Crecimiento | Comprueba el embudo visita → cuenta gratis → Pro: que cada página clave tenga un botón claro de cuenta gratis y de planes, y dónde se pierde el visitante | HTML del repo | diaria | sí | aviso |
| 59 | lead_magnets | Responsable de Email y Telegram | Propone imanes gratuitos para captar suscriptores (checklist previo a operar, calendario económico semanal, plantilla de diario) usando contenido ya existente | contenido + datos | semanal (IA) | sí | ok |
| 60 | email_bienvenida | Responsable de Email y Telegram | Redacta la secuencia de bienvenida de 5 correos (ES/EN): enseñar a leer el escáner, mostrar los resultados reales y presentar Pro sin presión | hechos de la web | mensual (IA) | sí | ok |
| 61 | email_free_a_pro | Responsable de Email y Telegram | Redacta el flujo para pasar de gratis a Pro de forma honesta: 3 correos que explican qué añade Pro, cuándo NO compensa y cómo cancelar | hechos de la web | mensual (IA) | sí | ok |
| 62 | resumen_diario_email | Responsable de Email y Telegram | Prepara cada día el resumen para correo y Telegram con amplitud del mercado, calendario y valores con datos destacados, listo para aprobar | data/contenido_*.json | diaria | sí | ok |
| 63 | newsletter_semanal | Responsable de Email y Telegram | Boletín semanal: la semana en datos (amplitud, eventos de la próxima semana, una guía de indicadores) listo para Brevo | contenido + calendario | semanal (IA) | sí | ok |
| 64 | cro_paginas | Analista de Conversión | Puntúa las páginas clave como un visitante escéptico: propuesta de valor, precio visible, límites claros, FAQ, enlace a resultados y aviso legal | HTML del repo | diaria | sí | ok |
| 65 | cta_variantes | Analista de Conversión | Propone variantes de titular y botón para la portada y la página de planes (pruebas A/B honestas) | textos actuales | semanal (IA) | sí | ok |
| 66 | pricing_propuesta | Jefe de Crecimiento | Analiza el plan Pro (5 €/mes) y propone pruebas de precio y de plan anual con cálculo de ingresos; SOLO propuesta, no toca Stripe ni precios | hechos de la web | mensual | sí | ok |
| 67 | referidos_propuesta | Jefe de Crecimiento | Diseña un programa de referidos sin dinero en efectivo (mes de Pro gratis por invitar) con reglas anti-abuso y texto de comunicación | hechos de la web | mensual | sí | ok |
| 68 | calendario_estacional | Jefe de Crecimiento | Calendario de campañas por hitos reales del mercado (temporada de resultados, Fed, IPC, fin de año, declaración de impuestos) con el contenido de cada uno | calendario.json + fechas fijas | mensual | sí | ok |
| 69 | competencia_posicion | Analista de Conversión | Convierte el estudio de competencia (TradingView, Finviz, StockAnalysis) en brechas: qué hacen ellos en SEO, hreflang e idiomas que nosotros no | data/competencia.json | semanal | sí | ok |
| 70 | afiliados_brokers | Jefe de Crecimiento | Lista de socios posibles (educadores de trading, newsletters, comunidades) con propuesta de colaboración transparente y aviso de afiliación obligatorio | ideas + hechos | mensual (IA) | sí | ok |
| 71 | directorios_gratis | Jefe de Crecimiento | Fichas listas para directorios gratuitos (Product Hunt, AlternativeTo, SaaSHub, BetaList, Indie Hackers, listas de GitHub) con descripción corta, larga y etiquetas | hechos de la web | mensual (IA) | sí | ok |
| 72 | producthunt_lanzamiento | Jefe de Crecimiento | Kit de lanzamiento en Product Hunt (primer comentario, 3 respuestas tipo, calendario de 1 semana) basado en la transparencia como diferencial | hechos de la web | mensual (IA) | sí | ok |
| 73 | prensa_pitches | Jefe de Crecimiento | Ángulos de prensa y respuestas a periodistas sobre «un escáner que publica sus malos resultados» (fintech honesto) con datos reales | hechos + transparencia | mensual (IA) | sí | ok |
| 74 | landing_hispanos | Jefa de SEO | Propone páginas para el público hispano (análisis técnico en español, escáner gratis, bolsa de EE. UU. desde Latinoamérica) con intención de búsqueda | lista de búsquedas + páginas | mensual | sí | ok |
| 75 | resenas_reales | Jefe de Crecimiento | Gestiona solo opiniones REALES (con permiso, origen y fecha); descarta cualquier otra y prepara la petición honesta a usuarios | data/opiniones.json | semanal | sí | ok |
| 76 | telegram_comunidad | Responsable de Email y Telegram | Plan semanal para los canales de Telegram ES/EN: 7 mensajes con datos del día (amplitud, eventos, valor destacado) y reglas de moderación; pasan por «No publicar» | data/contenido_*.json | semanal (IA) | sí | ok |
| 77 | alianzas_educadores | Jefe de Crecimiento | Prepara contactos con clubes de finanzas universitarios, bibliotecas y educadores: sesión gratuita «cómo leer un escáner sin humo» con material listo | ideas + hechos | mensual (IA) | sí | ok |
| 78 | backlinks_prospectos | Jefa de SEO | Lista de páginas objetivo para conseguir enlaces (listados de «mejores escáneres gratis», recursos educativos) y plantilla de contacto útil | ideas | mensual (IA) | sí | ok |
| 79 | x_hilos_diarios | Responsable de Redes | Hilo diario para X con el dato del cierre (amplitud, RSI extremos) y un enlace a la guía; borrador | data/contenido_*.json | diaria (IA) | sí | ok |
| 80 | tiktok_guiones | Responsable de Redes | Guion de 25 s para TikTok/Reels sobre un indicador (rota cada día) | banco de temas | semanal (IA) | sí | ok |
| 81 | youtube_guiones | Responsable de Redes | Guion de vídeo largo (6-8 min) «cómo leer el escáner» o de un indicador, con capítulos y una sección honesta de límites | banco de temas | semanal (IA) | sí | ok |
| 82 | instagram_carruseles | Responsable de Redes | Carrusel de 6 diapositivas sobre un indicador con capturas reales y logo | banco de temas | semanal (IA) | sí | ok |
| 83 | linkedin_post | Responsable de Redes | Publicación semanal para LinkedIn sobre medir en público (transparencia como método), con datos reales | transparencia | semanal (IA) | sí | ok |
| 84 | reddit_respuestas | Responsable de Redes | Respuestas útiles (no promocionales) a preguntas frecuentes de comunidades de inversión; el enlace solo si aporta | banco de temas | semanal (IA) | sí | ok |
