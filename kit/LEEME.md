# Kit de motores (Community16)

Un solo archivo, "kit/motores.py", con 8 motores. Cada negocio tiene su propia "kit/config.json": nada se comparte entre negocios.

| Motor | Qué hace | Qué necesita para salir de «en seco» |
|---|---|---|
| mantenimiento | Comprueba los JSON, repara solo desde el historial de git y avisa de páginas caídas | nada |
| competencia | Lee solo páginas públicas de la competencia y apunta cambios e ideas (no se aplican solas) | nada |
| preparar / salir | Aviso a Telegram con «🚫 No publicar»; 2 h de veto; si nadie lo pulsa, sale por Facebook | TELEGRAM_TOKEN, TELEGRAM_CHAT_OWNER, META_PAGE_TOKEN, META_PAGE_ID y que el bot atienda pub_no_<id> |
| viralidad | Puntúa ganchos, horarios y redes con alcance, guardados y clics reales; data/viralidad.json | tokens de Meta y/o colector de analítica |
| analitica | Lee el resumen anónimo del colector | ANALITICA_URL, ANALITICA_TOKEN |
| suscriptores | Guarda el recuento gratis/Premium (no toca precios ni pagos) | SUSCRIPTORES_URL, SUSCRIPTORES_TOKEN |
| predicciones | Lunes: resumen y previsión de la semana siguiente; con menos de 3 semanas reales no inventa nada | datos de analítica |

| calidad_datos | Revisa las señales publicadas: ids repetidos, precios raros, fechas al revés, datos viejos | nada |
| aciertos_indicador | Con señales ya cerradas, mide el acierto por tramo de RSI y de fuerza de tendencia; con pocas muestras no afirma nada | nada |
| selector_matinal | Elige unos 40 activos con las señales más fuertes y 40 de control al azar, sin resultado, para compararlos al cerrar | nada |

Analítica con consentimiento: "web/analitica.js" (aviso ES/EN, Aceptar/Rechazar iguales) y "web/analitica_worker.js" (colector que solo cuenta, sin IP). Sin colector configurado no se muestra aviso ni se envía nada.
Pruebas: "python3 kit/test_kit.py" (datos de ejemplo, en carpeta temporal).
