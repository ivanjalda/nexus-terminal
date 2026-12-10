# -*- coding: utf-8 -*-
"""Oleada 150 · datos de Nexus Terminal: lo que dicen de verdad las señales cerradas y los mercados (descriptivo, honesto, sin recomendaciones).
Se publica tal cual, sea bueno o malo. Ningún motor presenta resultados de la cartera de prueba (dinero ficticio) como reales."""
import json
import math
import statistics
from collections import Counter, defaultdict
from datetime import date

from base import HOY, motor
from ayudas import md_tabla, resultado
from perfil import R_CONV, R_DAT, R_ED, R_ING, SITE

import m_datos

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def _cerradas(ctx):
    return [s for s in m_datos._senales(ctx) if s.get("status") == "closed" and s.get("returnPct") is not None]


def _d(f):
    try:
        return date.fromisoformat(str(f)[:10])
    except ValueError:
        return None


def _se(rs):
    return statistics.stdev(rs) / math.sqrt(len(rs)) if len(rs) > 1 else float("inf")


@motor("senales_duracion", R_DAT, "Mide cuántos días duran las señales cerradas (de la entrada a la salida) por mercado y lado: dato clave para no confundir una señal de días con una inversión", "data/signals.json", "diaria", ventas=True)
def senales_duracion(ctx):
    res, todas = {}, []
    grupos = defaultdict(list)
    for s in _cerradas(ctx):
        a, b = _d(s.get("entryDate")), _d(s.get("exitDate"))
        if a and b and b >= a:
            n = (b - a).days
            todas.append(n)
            grupos[s["market"] + "/" + s["verdict"]].append(n)
    if not todas:
        return {"estado": "aviso", "resumen": "Sin señales cerradas con fechas válidas"}
    for k, v in sorted(grupos.items()):
        res[k] = {"n": len(v), "media_dias": round(statistics.mean(v), 1), "mediana": statistics.median(v), "max": max(v)}
    ctx.estado("senales_duracion_tabla", {"grupos": res})
    return {"resumen": "Duración media de una señal cerrada: %.1f días (mediana %s, máx. %d) sobre %d señales" % (statistics.mean(todas), statistics.median(todas), max(todas), len(todas)),
            "detalle": ["%s: %s" % (k, v) for k, v in res.items()], "metricas": {"media_dias": round(statistics.mean(todas), 1), "n": len(todas)}}


@motor("senales_dia_semana", R_DAT, "Reparte las señales cerradas por día de la semana en que se emitieron (acierto y retorno medio con su margen de error) y avisa de que las diferencias suelen ser ruido", "data/signals.json", "semanal", ventas=True)
def senales_dia_semana(ctx):
    por = defaultdict(list)
    for s in _cerradas(ctx):
        d = _d(s.get("signalDate"))
        if d:
            por[d.weekday()].append(s["returnPct"])
    filas, ruido = [], True
    for i in range(7):
        v = por.get(i)
        if not v or len(v) < 5:
            continue
        m, e = statistics.mean(v), _se(v)
        if abs(m) > 2 * e:
            ruido = False
        filas.append((DIAS[i], len(v), "%.1f %%" % (100 * sum(1 for x in v if x > 0) / len(v)), "%.2f %% ± %.2f" % (m, 2 * e)))
    ctx.propuesta("senales_dia_semana", "Señales por día de la semana", md_tabla(["Día", "Señales", "Acierto", "Retorno medio ± 2 errores"], filas) +
                  "\n\n%s Con pocas señales por día, cualquier diferencia puede ser azar: no se usa para recomendar nada." % ("Ninguna diferencia sale del margen de error: es ruido." if ruido else "Algún día sale del margen, pero hay que confirmarlo con más datos."), "datos")
    return {"resumen": "%d días con datos suficientes; %s" % (len(filas), "todas las diferencias dentro del margen de error (ruido)" if ruido else "alguna diferencia fuera del margen: confirmar con más datos"), "detalle": [" · ".join(map(str, f)) for f in filas]}


@motor("distribucion_retornos", R_DAT, "Describe cómo se reparten los retornos de las señales cerradas (percentiles, peor y mejor caso, cola de pérdidas) para que nadie piense que el retorno medio lo cuenta todo", "data/signals.json", "diaria", ventas=True)
def distribucion_retornos(ctx):
    rs = sorted(s["returnPct"] for s in _cerradas(ctx))
    if len(rs) < 30:
        return {"estado": "aviso", "resumen": "Menos de 30 señales cerradas: no se describe la distribución"}
    pc = lambda p: rs[min(len(rs) - 1, int(p * len(rs)))]  # noqa: E731
    sd = statistics.pstdev(rs)
    asim = sum(((x - statistics.mean(rs)) / sd) ** 3 for x in rs) / len(rs) if sd else 0
    d = {"n": len(rs), "p5": pc(0.05), "p25": pc(0.25), "mediana": pc(0.5), "p75": pc(0.75), "p95": pc(0.95), "peor": rs[0], "mejor": rs[-1], "desviacion": round(sd, 2), "asimetria": round(asim, 2),
         "perdidas_mayores_5pct": round(100 * sum(1 for x in rs if x < -5) / len(rs), 1)}
    ctx.estado("distribucion_retornos_tabla", d)
    return {"resumen": "Retornos de %d señales: mediana %.2f %%, 5 %% peores por debajo de %.2f %%, peor %.2f %%, mejor %.2f %%; %.1f %% perdieron más del 5 %%" % (d["n"], d["mediana"], d["p5"], d["peor"], d["mejor"], d["perdidas_mayores_5pct"]),
            "metricas": d}


@motor("racha_aciertos", R_DAT, "Calcula las rachas de aciertos y de fallos de las señales cerradas (por fecha de salida) y las compara con las que daría el puro azar, para evitar leer patrones donde no hay", "data/signals.json", "semanal", ventas=True)
def racha_aciertos(ctx):
    seq = [s["returnPct"] > 0 for s in sorted(_cerradas(ctx), key=lambda s: (s.get("exitDate") or "", s["id"]))]
    if len(seq) < 30:
        return {"estado": "aviso", "resumen": "Menos de 30 señales: no se calculan rachas"}
    mejor = peor = act = 0
    prev = None
    for x in seq:
        act = act + 1 if x == prev else 1
        prev = x
        if x:
            mejor = max(mejor, act)
        else:
            peor = max(peor, act)
    esperada = math.log2(len(seq))
    return {"resumen": "Racha máxima de aciertos %d y de fallos %d en %d señales; con puro azar (50 %%) se esperaría una racha de unas %.0f: %s" % (mejor, peor, len(seq), esperada, "compatible con el azar" if max(mejor, peor) <= esperada + 4 else "más larga que el azar: revisar"),
            "metricas": {"racha_aciertos": mejor, "racha_fallos": peor, "esperada_azar": round(esperada, 1)}}


@motor("exceso_por_mes", R_DAT, "Desglosa por mes de salida el retorno medio de las señales frente a la base de mercado (exceso) para mostrar cuánto varía y que un buen mes no prueba nada", "data/signals.json", "semanal", ventas=True)
def exceso_por_mes(ctx):
    por = defaultdict(list)
    for s in _cerradas(ctx):
        if s.get("exitDate"):
            por[s["exitDate"][:7]].append(s)
    filas, neg = [], 0
    for m, l in sorted(por.items()):
        r = statistics.mean(x["returnPct"] for x in l)
        b = statistics.mean((x.get("baseRet") or 0) for x in l)
        filas.append((m, len(l), "%.2f %%" % r, "%.2f %%" % b, "%+.2f" % (r - b)))
        neg += 1 if r - b < 0 else 0
    ctx.propuesta("exceso_por_mes", "Exceso sobre la base por mes", md_tabla(["Mes", "Señales", "Retorno medio", "Base", "Exceso (pts)"], filas) + "\n\nSe publica tal cual, sea bueno o malo.", "datos")
    return {"resumen": "%d meses con datos; el exceso sobre la base fue negativo en %d" % (len(filas), neg), "detalle": [" · ".join(map(str, f)) for f in filas], "metricas": {"meses": len(filas), "meses_negativos": neg}}


@motor("amplitud_mundo", R_DAT, "Calcula la amplitud de los 5 mercados internacionales (Madrid, Londres, Fráncfort, París, Tokio): % de valores alcistas, sobre su media de 50 sesiones y RSI mediano, con la fecha de cada uno", "results_mundo.json", "diaria", ventas=True)
def amplitud_mundo(ctx):
    mu = ctx.json("results_mundo.json", {}) or {}
    res, viejos = {}, []
    for k, v in mu.items():
        l = [x for x in v.get("all", []) if x.get("rsi") is not None and x.get("price") and x.get("sma50")]
        if not l:
            continue
        res[k] = {"valores": len(l), "alcistas_pct": round(100 * sum(1 for x in l if x.get("trend") == "alcista") / len(l), 1), "sobre_sma50_pct": round(100 * sum(1 for x in l if x["price"] > x["sma50"]) / len(l), 1),
                  "rsi_mediano": round(statistics.median(x["rsi"] for x in l), 1), "fecha": v.get("dataDate")}
        if m_datos._dias(v.get("dataDate")) > 5:
            viejos.append(k)
    return {"estado": "ok" if res and not viejos else "aviso", "resumen": "; ".join("%s: %.0f %% sobre su SMA50 (RSI mediano %.0f)" % (k, d["sobre_sma50_pct"], d["rsi_mediano"]) for k, d in res.items()) or "Sin datos internacionales", "detalle": [" · ".join(map(str, (k, d))) for k, d in res.items()],
            "metricas": res, "acciones": ["Datos antiguos en: " + ", ".join(viejos)] if viejos else []}


@motor("cripto_resumen", R_DAT, "Resume el estado técnico de las criptomonedas del escáner (tendencia, RSI mediano, sobrecompra/sobreventa, mayor volatilidad) como contenido descriptivo, no recomendación", "results.json", "diaria", ventas=True)
def cripto_resumen(ctx):
    l = [x for x in m_datos._lista(ctx, "crypto") if x.get("rsi") is not None]
    if not l:
        return {"estado": "aviso", "resumen": "Sin datos de cripto"}
    alc = sum(1 for x in l if x.get("trend") == "alcista")
    sobrec = [x["symbol"].split(":")[-1] for x in l if x["rsi"] > 70]
    sobrev = [x["symbol"].split(":")[-1] for x in l if x["rsi"] < 30]
    vol = sorted(l, key=lambda x: -(x.get("atrPct") or 0))[:3]
    return {"resumen": "%d criptos: %d en tendencia alcista, RSI mediano %.0f; RSI>70: %s; RSI<30: %s; más volátiles: %s (descriptivo, no recomendación)" % (
        len(l), alc, statistics.median(x["rsi"] for x in l), ", ".join(sobrec) or "ninguna", ", ".join(sobrev) or "ninguna", ", ".join("%s %.1f %%" % (x["symbol"].split(":")[-1], x["atrPct"]) for x in vol)),
            "metricas": {"criptos": len(l), "alcistas": alc}}


@motor("fx_resumen", R_DAT, "Calcula una lectura de fuerza relativa de las divisas a partir de la tendencia de los 28 pares del escáner (qué divisa sube o baja frente al resto), solo descriptiva", "results.json", "diaria", ventas=True)
def fx_resumen(ctx):
    fuerza, n = Counter(), Counter()
    for x in m_datos._lista(ctx, "fx"):
        par = x["symbol"].split(":")[-1]
        if len(par) == 6 and x.get("trendStrength") is not None:
            a, b = par[:3], par[3:]
            fuerza[a] += x["trendStrength"]
            fuerza[b] -= x["trendStrength"]
            n[a] += 1
            n[b] += 1
    if not fuerza:
        return {"estado": "aviso", "resumen": "Sin datos de divisas"}
    rank = sorted(((v / n[k], k) for k, v in fuerza.items()), reverse=True)
    return {"resumen": "Fuerza relativa (tendencia media frente al resto): más fuerte %s (%+.1f), más débil %s (%+.1f). Descriptivo; no predice." % (rank[0][1], rank[0][0], rank[-1][1], rank[-1][0]),
            "detalle": ["%s %+.2f" % (k, v) for v, k in rank], "metricas": {k: round(v, 2) for v, k in rank}}


@motor("cadena_resumen", R_DAT, "Resume los enlaces entre mercados (EE. UU. → Asia/Europa) de cadena.json con su historial medido y recuerda que un porcentaje alto de acierto no es una ventaja si la base ya es alta", "cadena.json", "semanal", ventas=True)
def cadena_resumen(ctx):
    c = (ctx.json("cadena.json", {}) or {}).get("enlaces", [])
    if not c:
        return {"estado": "aviso", "resumen": "Sin datos de cadena"}
    filas = []
    for e in c:
        t = (e.get("historial") or {}).get("todo") or {}
        filas.append("%s → %s: acierto del día %s %% (n=%s); primeros movimientos «hueco» %s %%" % (e.get("deNombre"), e.get("aNombre"), t.get("sesion"), t.get("n"), t.get("hueco")))
    vig = sum(1 for e in c if e.get("vigente"))
    return {"resumen": "%d enlaces entre mercados, %d vigentes hoy; los porcentajes del historial describen el pasado y no incluyen el acierto de «siempre lo mismo»" % (len(c), vig), "detalle": filas}


@motor("motor2_honestidad", R_DAT, "Compara cada pronóstico del motor 2 con la regla trivial «siempre lo mismo» y marca como «sin ventaja» los que no la superan por margen claro (la web lo dice igual)", "motor2.json", "diaria", ventas=True)
def motor2_honestidad(ctx):
    m2 = (ctx.json("motor2.json", {}) or {}).get("mercados", {})
    sin, filas = [], []
    for k, v in m2.items():
        for obj, e in ((v.get("evaluacion") or {}).items()):
            if not isinstance(e, dict) or e.get("acierto") is None or e.get("siempreLoMismo") is None:
                continue
            ex = round(e["acierto"] - e["siempreLoMismo"], 1)
            filas.append("%s/%s: acierto %s %% frente a %s %% de «siempre lo mismo» (exceso %+.1f, %s días)" % (k, obj, e["acierto"], e["siempreLoMismo"], ex, e.get("dias")))
            if ex < 2:
                sin.append("%s/%s" % (k, obj))
    return {"estado": "ok", "resumen": "%d evaluaciones; %d sin ventaja clara sobre la regla trivial (exceso < 2 puntos) y así se comunica" % (len(filas), len(sin)), "detalle": filas, "metricas": {"sin_ventaja": len(sin), "evaluaciones": len(filas)}}


@motor("consistencia_barra", R_ING, "Contrasta los precios de la barra de mercado (SPY, QQQ, GLD…) con los del escáner del mismo día para detectar valores que no coinciden", "barra.json + results.json", "diaria")
def consistencia_barra(ctx):
    barra = (ctx.json("barra.json", {}) or {}).get("items", [])
    idx = {x["symbol"]: x for x in m_datos._lista(ctx, "stocks")}
    mal, n = [], 0
    for b in barra:
        x = idx.get(b.get("k"))
        if not x:
            continue
        n += 1
        if abs(x["price"] / b["p"] - 1) > 0.015:
            mal.append("%s: barra %.2f vs escáner %.2f" % (b["k"], b["p"], x["price"]))
    return resultado(mal, "%d valores de la barra coinciden con el escáner (±1,5 %%)" % n, "%d valores de la barra no coinciden con el escáner", "Revisar el origen de: %s", mal)


@motor("fuente_alternativa", R_DAT, "Contrasta cada día 3 valores del escáner con una segunda fuente gratuita independiente (Stooq) y avisa de discrepancias de precio de cierre", "Stooq (CSV público) + results.json", "diaria", ventas=True)
def fuente_alternativa(ctx):
    r = (m_datos._res(ctx).get("stocks") or {})
    fecha = r.get("dataDate")
    idx = {x["symbol"]: x for x in r.get("all", [])}
    cand = [s for s in ("SPY", "QQQ", "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "IWM") if s in idx]
    from base import rotar
    res, mal = [], []
    for s in rotar(cand, 3):
        try:
            _, txt = ctx.get("https://stooq.com/q/l/?s=%s.us&f=sd2c&h&e=csv" % s.lower(), 15)
            fila = txt.strip().splitlines()[-1].split(",")
            fecha_s, cierre = fila[1], float(fila[2])
        except Exception as e:  # noqa: BLE001
            res.append({"s": s, "error": str(e)[:50]})
            continue
        dif = abs(cierre / idx[s]["price"] - 1) * 100
        res.append({"s": s, "escaner": idx[s]["price"], "stooq": cierre, "fecha_stooq": fecha_s, "dif_pct": round(dif, 2)})
        if fecha_s == fecha and dif > 1.0:
            mal.append("%s: escáner %.2f vs Stooq %.2f (%.1f %%)" % (s, idx[s]["price"], cierre, dif))
    ok = [x for x in res if "dif_pct" in x]
    return {"estado": "ok" if not mal else "aviso", "resumen": "Segunda fuente: %s" % ("; ".join("%s dif. %.2f %% (%s)" % (x["s"], x["dif_pct"], x["fecha_stooq"]) for x in ok) or "sin respuesta hoy (red o fuente); se repite mañana"),
            "acciones": ["Revisar la fuente de precios: " + mal[0]] if mal else [], "detalle": res}
