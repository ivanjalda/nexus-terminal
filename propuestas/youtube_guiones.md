# Guion de YouTube

> calendario de redes · Equipo Vector · Nexus Terminal · generado el 2026-12-19
> Estado: PROPUESTA (no se publica ni se envía sola; precios, pagos, correos a clientes y redes públicas pasan siempre por aprobación).

## Cómo medimos nuestras señales en público (y por qué)
_(redacción: IA gratuita + filtro de promesas)_

**Guion para YouTube – “Cómo medimos nuestras señales en público (y por qué)”**  
*Duración aproximada: 7 min*  

---

### 0️⃣ Intro (≈ 30 seg)

> **[Imagen de apertura – logo Nexus Terminal + pantalla con gráficos]**  
> “¡Hola a todos! Soy [Nombre] de **Nexus Terminal**, el escáner diario de acciones, cripto y forex que publica sus señales en tiempo real. En este vídeo vamos a explicar, paso a paso, **cómo medimos nuestras señales en público**, por qué lo hacemos y qué límites tiene este proceso. Todo con datos reales y sin promesas de rentabilidad.”

---

## 📌 Capítulo 1 – ¿Qué es Nexus Terminal? (≈ 45 seg)

1. **Servicio** – Escáner automático que genera señales de compra/venta para acciones, criptomonedas y pares de forex.  
2. **Planes** –  
   * **Gratis** – Acceso limitado al escáner y a la visualización del historial.  
   * **Pro** – 5 EUR/mes, sin permanencia, con notificaciones en Telegram y filtros avanzados.  
3. **Transparencia** – Todas las señales emitidas se registran en un historial público que cualquiera puede consultar.  

> “Nuestro objetivo es ofrecer una herramienta **educativa** y **transparente**, no un servicio de asesoría financiera.”

---

## 📊 Capítulo 2 – Metodología de medición (≈ 1 min 30 seg)

### 2.1. Registro de cada señal  

| Campo | Qué se guarda |
|-------|---------------|
| **Fecha y hora** | Momento exacto del disparo del algoritmo. |
| **Activo** | Símbolo (ej. AAPL, BTC‑USD, EUR/JPY). |
| **Tipo** | Compra o venta. |
| **Precio de entrada** | Precio de cierre del último candle (último cierre del mercado). |
| **Objetivo / Stop** | Niveles predefinidos por la lógica del escáner. |
| **Resultado** | Precio de cierre cuando la señal se cierra (por objetivo, stop o tiempo). |

### 2.2. Cálculo de resultados  

1. **Rendimiento bruto** = (Precio de salida – Precio de entrada) / Precio de entrada × 100 % (para compras) o al revés para ventas.  
2. **Exceso sobre la base** – Se compara el rendimiento de la señal con el rendimiento del activo durante el mismo periodo (benchmark).  
3. **Acierto** – Señal “ganadora” cuando el rendimiento bruto es positivo; “perdedora” cuando es negativo.  

### 2.3. Consolidación mensual  

* Se suman los rendimientos de todas las señales cerradas en el mes.  
* Se calcula **% de acierto** y **exceso medio**.  

> **Datos actuales (último cierre)**  
> * Señales cerradas: **2 779**  
> * % de acierto: **49.8 %**  
> * Exceso medio sobre la base: **‑6.62 %**  

Estos números aparecen de
