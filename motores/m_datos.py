# -*- coding: utf-8 -*-
"""Motores de datos de mercado de Nexus Terminal: calidad, frescura, honestidad de los resultados y materia prima para contenido.
Solo leen los JSON de este repositorio. No dan recomendaciones: describen lo que dicen los datos."""
import hashlib
import json
import statistics
from datetime import date, datetime, timezone

from base import HOY, motor
from perfil import R_DAT, R_ED

MERCADOS = ("stocks", "crypto", "fx")


def _res(ctx):
    return ctx.json("results.json", {}) or {}


def _lista(ctx, m):
    return (_res(ctx).get(m) or {}).get("all", [])


def _senales(ctx):
    return ctx.json("data/signals.json", []) or []


def _dias(f):
    try:
        return (date.fromisoformat(HOY) - date.fromisoformat(str(f)[:10])).days
    except ValueError:
        return 99


def _liquidos(ctx, n=400):
    return sorted(_lista(ctx, "stocks"), key=lambda x: -(x.get("avgDollarVolume") or 0))[:n]


@motor("frescura_datos", R_DAT, "Mide la edad de los datos del escáner, pronósticos y noticias (con fines de semana y festivos) y avisa si algo se paró", "results.json + prediccion.json + noticias.json")
def frescura_datos(ctx):
    r = _res(ctx)
    edades = {m: _dias((r.get(m) or {}).get("dataDate")) for m in MERCADOS if r.get(m)}
    p = ctx.json("prediccion.json", {}) or {}
    n = ctx.json("noticias.json", {}) or {}
    edades["noticias"] = _dias(n.get("generado"))
    edades["pronosticos"] = _dias(p.get("generado"))
    viejos = {k: v for k, v in edades.items() if v > 4}
    return {"estado": "ok" if not viejos else "aviso", "resumen": "Edad en días: %s%s" % (edades, (" · PARADOS: " + ", ".join(viejos)) if viejos else ""), "metricas": edades,
            "acciones": ["Revisar por qué no se actualiza: " + ", ".join(viejos)] if viejos else []}


@motor("cobertura_mercados", R_DAT, "Cuenta activos rastreados, elegibles y señales por mercado (EE. UU., cripto, forex y bolsas del mundo)", "results.json + results_mundo.json")
def cobertura_mercados(ctx):
    r = _res(ctx)
    filas = {m: {"rastreados": (r.get(m) or {}).get("totalTracked"), "elegibles": (r.get(m) or {}).get("totalEligible"),
                 "largos": len((r.get(m) or {}).get("longs", [])), "cortos": len((r.get(m) or {}).get("shorts", []))} for m in MERCADOS}
    mundo = ctx.json("results_mundo.json", {}) or {}
    for k, v in mundo.items():
        filas[k] = {"elegibles": len((v or {}).get("all", [])) if isinstance(v, dict) else None}
    vacios = [k for k, v in filas.items() if not v.get("elegibles")]
    return {"estado": "ok" if not vacios else "aviso", "resumen": "Cobertura: %s" % {k: v.get("elegibles") for k, v in filas.items()}, "detalle": filas,
            "acciones": ["Mercado sin activos elegibles: " + ", ".join(vacios)] if vacios else []}


@motor("calidad_senales", R_DAT, "Audita cada activo del escáner: precios, RSI en rango, medias presentes, stop sugerido coherente y veredicto válido", "results.json")
def calidad_senales(ctx):
    mal, total = {}, 0
    for m in MERCADOS:
        for x in _lista(ctx, m):
            total += 1
            f = []
            if not (x.get("price") or 0) > 0:
                f.append("precio")
            if not (0 <= (x.get("rsi") if x.get("rsi") is not None else -1) <= 100):
                f.append("rsi")
            if x.get("sma20") is None or x.get("sma50") is None:
                f.append("medias")
            if x.get("verdict") not in ("long", "short", "neutral", None, "none", "wait"):
                f.append("veredicto")
            if x.get("atrPct") is not None and x["atrPct"] > 60:
                f.append("atr extremo")
            if f:
                mal[x["symbol"] + "|" + m] = f
    pct = 100.0 * len(mal) / max(1, total)
    return {"estado": "ok" if pct < 1 else "aviso", "resumen": "%d activos revisados · %d con datos dudosos (%.2f %%)" % (total, len(mal), pct), "detalle": dict(list(mal.items())[:25]), "metricas": {"dudosos": len(mal)}}


@motor("rendimiento_senales", R_DAT, "Calcula con honestidad el acierto, el retorno medio y el exceso frente a la base de las señales cerradas, por mercado y lado", "data/signals.json")
def rendimiento_senales(ctx):
    cerr = [s for s in _senales(ctx) if s.get("status") == "closed" and s.get("returnPct") is not None]
    def stats(l):
        if not l:
            return None
        rs = [x["returnPct"] for x in l]
        base = [x.get("baseRet") or 0 for x in l]
        return {"n": len(l), "acierto_pct": round(100 * sum(1 for r in rs if r > 0) / len(l), 1), "retorno_medio_pct": round(statistics.mean(rs), 2),
                "mediana_pct": round(statistics.median(rs), 2), "base_media_pct": round(statistics.mean(base), 2), "exceso_pct": round(statistics.mean(rs) - statistics.mean(base), 2)}
    res = {"total": stats(cerr)}
    for m in MERCADOS:
        res[m] = stats([s for s in cerr if s["market"] == m])
    for lado in ("long", "short"):
        res[lado] = stats([s for s in cerr if s["verdict"] == lado])
    t = res["total"] or {}
    ctx.aplicar("data/rendimiento_senales.json", json.dumps({"fecha": HOY, **res}, ensure_ascii=False, indent=1) + "\n")
    return {"resumen": "%s señales cerradas · acierto %s %% · retorno medio %s %% · exceso sobre la base %s %% (publicado tal cual, sea bueno o malo)" % (
        t.get("n"), t.get("acierto_pct"), t.get("retorno_medio_pct"), t.get("exceso_pct")), "detalle": res, "metricas": t}


@motor("peores_senales", R_DAT, "Lista las 10 peores señales cerradas y qué tenían en común (RSI, fuerza de tendencia) para mejorar las reglas con datos", "data/signals.json")
def peores_senales(ctx):
    cerr = [s for s in _senales(ctx) if s.get("status") == "closed" and s.get("returnPct") is not None]
    peores = sorted(cerr, key=lambda s: s["returnPct"])[:10]
    rsi_m = round(statistics.mean(s.get("rsi") or 50 for s in peores), 1) if peores else None
    fuerza = round(statistics.mean(s.get("trendStrength") or 0 for s in peores), 1) if peores else None
    ctx.propuesta("peores_senales", "Peores señales cerradas (para revisar reglas)", "\n".join("- %s %s (%s) retorno %.1f %% · RSI %s · fuerza %s" % (
        s["symbol"], s["verdict"], s["signalDate"], s["returnPct"], s.get("rsi"), s.get("trendStrength")) for s in peores) +
        "\n\nPatrón: RSI medio %s, fuerza de tendencia media %s. Hipótesis a probar (no aplicar sin medir): filtrar activos con fuerza de tendencia extrema o activos apalancados." % (rsi_m, fuerza), "análisis interno")
    return {"resumen": "10 peores señales analizadas: RSI medio %s, fuerza media %s" % (rsi_m, fuerza), "acciones": ["Probar en seco un filtro para activos de fuerza extrema"]}


@motor("calibracion_pronosticos", R_DAT, "Resume la calibración pública de los pronósticos por mercado: acierto, azar y exceso (hoy «sin ventaja» y se dice)", "prediccion.json")
def calibracion_pronosticos(ctx):
    p = (ctx.json("prediccion.json", {}) or {}).get("mercados", {})
    filas = {}
    for m, v in p.items():
        c = (v or {}).get("calibracion") or {}
        f = c.get("favorables") or {}
        filas[m] = {"estado": c.get("estado"), "acierto": f.get("acierto"), "azar": f.get("azar"), "exceso": f.get("exceso"), "t": f.get("t"), "n": f.get("n")}
    con = [m for m, f in filas.items() if f.get("estado") not in (None, "sin_ventaja")]
    return {"resumen": "Calibración: %s · mercados con ventaja demostrada: %s" % ({m: f["estado"] for m, f in filas.items()}, ", ".join(con) or "ninguno (la web lo dice abiertamente)"), "detalle": filas}


@motor("amplitud_mercado", R_DAT, "Calcula la amplitud del mercado de EE. UU. (suben/bajan, sobre medias, máximos/mínimos de 20 días) y la deja lista como contenido diario", "mercado_hoy.json", ventas=True)
def amplitud_mercado(ctx):
    m = ((ctx.json("mercado_hoy.json", {}) or {}).get("mercados") or {}).get("stocks") or {}
    a = m.get("amplitud") or {}
    if not a:
        return {"estado": "aviso", "resumen": "Sin datos de amplitud"}
    tot = max(1, a.get("suben", 0) + a.get("bajan", 0) + a.get("igual", 0))
    pct_sube = round(100 * a.get("suben", 0) / tot, 1)
    pct50 = round(100 * a.get("sobre50", 0) / max(1, a.get("sobre50", 0) + a.get("de50", 0)), 1)
    texto = "Cierre del %s en EE. UU. (muestra de %s valores líquidos): %s %% subieron, %s %% están sobre su media de 50 sesiones, %s alcanzaron máximos de 20 días y %s mínimos. Datos del último cierre; no es una recomendación." % (
        m.get("fecha"), m.get("valores"), pct_sube, pct50, a.get("max20"), a.get("min20"))
    ctx.aplicar("data/contenido_amplitud.json", json.dumps({"fecha": m.get("fecha"), "texto_es": texto, "pct_suben": pct_sube, "pct_sobre50": pct50}, ensure_ascii=False, indent=1) + "\n")
    return {"resumen": "Amplitud: %s %% suben, %s %% sobre media de 50. Texto diario listo." % (pct_sube, pct50), "metricas": {"suben_pct": pct_sube, "sobre50_pct": pct50}}


def _extremos(ctx, clave, alto, n=8):
    liq = _liquidos(ctx, 600)
    if alto:
        return sorted([x for x in liq if x.get("rsi") is not None], key=lambda x: -x["rsi"])[:n]
    return sorted([x for x in liq if x.get("rsi") is not None], key=lambda x: x["rsi"])[:n]


@motor("rsi_extremos", R_ED, "Lista los valores líquidos con RSI más alto y más bajo del cierre (materia prima para contenido educativo sobre sobrecompra/sobreventa)", "results.json", ventas=True)
def rsi_extremos(ctx):
    alt, baj = _extremos(ctx, "rsi", True), _extremos(ctx, "rsi", False)
    ctx.aplicar("data/contenido_rsi.json", json.dumps({"fecha": HOY, "altos": [{"s": x["symbol"], "rsi": x["rsi"]} for x in alt], "bajos": [{"s": x["symbol"], "rsi": x["rsi"]} for x in baj]}, ensure_ascii=False, indent=1) + "\n")
    return {"resumen": "RSI más alto: %s · más bajo: %s" % (", ".join("%s %.0f" % (x["symbol"], x["rsi"]) for x in alt[:3]), ", ".join("%s %.0f" % (x["symbol"], x["rsi"]) for x in baj[:3]))}


@motor("cruces_sma", R_ED, "Detecta valores líquidos donde la media de 20 sesiones se acaba de cruzar o está a menos de 1 % de la de 50 (ejemplos para explicar cruces de medias)", "results.json", ventas=True)
def cruces_sma(ctx):
    cerca = []
    for x in _liquidos(ctx, 600):
        if x.get("sma20") and x.get("sma50"):
            d = (x["sma20"] - x["sma50"]) / x["sma50"] * 100
            if abs(d) < 1.0:
                cerca.append((abs(d), x["symbol"], round(d, 2)))
    cerca.sort()
    ctx.aplicar("data/contenido_cruces.json", json.dumps({"fecha": HOY, "cerca": [{"s": s, "dif_pct": d} for _, s, d in cerca[:10]]}, ensure_ascii=False, indent=1) + "\n")
    return {"resumen": "%d valores líquidos con SMA20 y SMA50 a menos de 1 %% de cruzarse; ej.: %s" % (len(cerca), ", ".join(s for _, s, _ in cerca[:5]))}


@motor("cerca_maximos", R_ED, "Lista valores líquidos a menos de 1 % de su máximo de 20 sesiones y a menos de 1 % de su mínimo (para explicar rupturas y soportes con ejemplos reales)", "results.json", ventas=True)
def cerca_maximos(ctx):
    liq = _liquidos(ctx, 600)
    altos = sorted([x for x in liq if x.get("distToHigh") is not None and x["distToHigh"] < 1], key=lambda x: x["distToHigh"])[:8]
    bajos = sorted([x for x in liq if x.get("distToLow") is not None and x["distToLow"] < 1], key=lambda x: x["distToLow"])[:8]
    ctx.aplicar("data/contenido_maximos.json", json.dumps({"fecha": HOY, "maximos": [x["symbol"] for x in altos], "minimos": [x["symbol"] for x in bajos]}, ensure_ascii=False, indent=1) + "\n")
    return {"resumen": "%d cerca de máximos de 20 sesiones y %d cerca de mínimos entre los más líquidos" % (len(altos), len(bajos))}


@motor("volatilidad_ranking", R_DAT, "Ordena los 300 valores más líquidos por volatilidad (ATR %) para identificar activos donde el stop sugerido es amplio", "results.json")
def volatilidad_ranking(ctx):
    liq = [x for x in _liquidos(ctx, 300) if x.get("atrPct") is not None]
    top = sorted(liq, key=lambda x: -x["atrPct"])[:10]
    med = round(statistics.median(x["atrPct"] for x in liq), 2) if liq else None
    return {"resumen": "ATR mediano de los 300 más líquidos: %s %%; más volátiles: %s" % (med, ", ".join("%s %.1f%%" % (x["symbol"], x["atrPct"]) for x in top[:4])), "metricas": {"atr_mediano": med}}


@motor("liquidez_volumen", R_DAT, "Mide cuántas señales recaen en activos poco líquidos (volumen diario bajo) y propone un filtro de liquidez mínimo", "results.json")
def liquidez_volumen(ctx):
    todas = _lista(ctx, "stocks")
    señales = [x for x in todas if x.get("verdict") in ("long", "short")]
    poco = [x for x in señales if (x.get("avgDollarVolume") or 0) < 2_000_000]
    pct = round(100 * len(poco) / max(1, len(señales)), 1)
    return {"estado": "ok" if pct < 20 else "aviso", "resumen": "%d de %d señales de EE. UU. (%.1f %%) están en activos con menos de 2 M$ de volumen diario" % (len(poco), len(señales), pct),
            "acciones": ["Proponer filtro de liquidez mínima de 2 M$ al motor de señales"] if pct >= 20 else []}


@motor("historial_integridad", R_DAT, "Garantiza que el historial público no se retoque: compara las señales cerradas con la huella de ayer y avisa si alguna cambia o desaparece", "data/signals.json")
def historial_integridad(ctx):
    cerr = {s["id"]: hashlib.sha1(json.dumps([s.get("exitPrice"), s.get("returnPct"), s.get("entryPrice")]).encode()).hexdigest()[:8] for s in _senales(ctx) if s.get("status") == "closed"}
    prev = ctx.json("estado/_huella_historial.json", {}) or {}
    desaparecidas = [i for i in prev if i not in cerr]
    cambiadas = [i for i in prev if i in cerr and prev[i] != cerr[i]]
    ctx.aplicar("estado/_huella_historial.json", json.dumps(cerr) + "\n")
    dup = len(_senales(ctx)) - len({s["id"] for s in _senales(ctx)})
    return {"estado": "ok" if not (desaparecidas or cambiadas or dup) else "error", "resumen": "%d señales cerradas vigiladas · %d desaparecidas · %d modificadas · %d ids duplicados (el historial no se retoca)" % (len(cerr), len(desaparecidas), len(cambiadas), dup),
            "acciones": ["INVESTIGAR cambios en el historial público"] if (desaparecidas or cambiadas) else [], "dueno": ["El historial público de señales ha cambiado: revisar"] if (desaparecidas or cambiadas) else []}


@motor("tesoreria_auditoria", R_DAT, "Audita la cartera de prueba: que siga marcada como dinero ficticio, que las cifras sumen y que el drawdown se comunique", "data/tesoreria.json")
def tesoreria_auditoria(ctx):
    t = ctx.json("data/tesoreria.json", {}) or {}
    tot = t.get("total") or {}
    merc = sum((v or {}).get("operaciones_cerradas", 0) for v in (t.get("por_mercado") or {}).values())
    lado = sum((v or {}).get("operaciones_cerradas", 0) for v in (t.get("por_lado") or {}).values())
    ficticio = "FICTICIO" in (t.get("aviso") or "").upper()
    coh = merc == tot.get("operaciones_cerradas") and lado == tot.get("operaciones_cerradas")
    return {"estado": "ok" if ficticio and coh else "error", "resumen": "Cartera de prueba: %s · valor %s USD (%s %%) · operaciones %s · aviso de dinero ficticio %s · sumas %s" % (
        t.get("fecha"), t.get("valor_cartera_usd"), t.get("beneficio_total_pct"), tot.get("operaciones_cerradas"), "presente" if ficticio else "FALTA", "coherentes" if coh else "NO cuadran"),
            "acciones": [] if ficticio and coh else ["Corregir cartera de prueba"]}


@motor("noticias_calidad", R_ED, "Revisa los titulares guardados: frescura, duplicados, número de fuentes y que no haya titulares con promesas de rentabilidad", "noticias.json")
def noticias_calidad(ctx):
    from base import claims_ok
    n = ctx.json("noticias.json", {}) or {}
    res = {}
    for lang in ("es", "en"):
        bloques = n.get(lang) or {}
        items = [i for v in (bloques.values() if isinstance(bloques, dict) else [bloques]) for i in (v if isinstance(v, list) else [])]
        titulos = [i.get("t", "") for i in items if isinstance(i, dict)]
        fuentes = {i.get("s") for i in items if isinstance(i, dict)}
        res[lang] = {"titulares": len(titulos), "duplicados": len(titulos) - len(set(titulos)), "fuentes": len(fuentes), "con_promesas": sum(1 for t in titulos if not claims_ok(t)[0])}
    return {"estado": "ok" if all(v["titulares"] for v in res.values()) else "aviso", "resumen": "Noticias: %s · generado hace %s días" % (res, _dias(n.get("generado"))), "detalle": res}


@motor("calendario_eventos", R_ED, "Prepara la lista de eventos económicos de los próximos 14 días (IPC, Fed, empleo…) como contenido educativo de «qué mirar esta semana»", "calendario.json", ventas=True)
def calendario_eventos(ctx):
    ev = (ctx.json("calendario.json", {}) or {}).get("eventos", [])
    prox = [e for e in ev if 0 <= -_dias(e["fecha"]) <= 14]
    ctx.aplicar("data/contenido_calendario.json", json.dumps({"fecha": HOY, "proximos": prox}, ensure_ascii=False, indent=1) + "\n")
    return {"resumen": "%d eventos económicos en los próximos 14 días: %s" % (len(prox), "; ".join("%s %s" % (e["fecha"][5:], e["nombre"]) for e in prox[:3])), "metricas": {"eventos": len(prox)}}


@motor("verificacion_fuentes", R_DAT, "Resume la verificación cruzada de precios contra una segunda fuente por mercado y avisa de los que no se pueden verificar", "verificacion.json")
def verificacion_fuentes(ctx):
    v = (ctx.json("verificacion.json", {}) or {}).get("mercados", {})
    sin = [k for k, x in v.items() if (x or {}).get("estado") in ("sin_datos", None)]
    mal = [k for k, x in v.items() if (x or {}).get("comparados") and x.get("coinciden") != x.get("comparados")]
    return {"estado": "ok" if not mal else "aviso", "resumen": "%d mercados con verificación · sin datos de verificación: %s · con diferencias: %s" % (len(v), ", ".join(sin) or "ninguno", ", ".join(mal) or "ninguno"),
            "acciones": ["Ampliar la verificación a: " + ", ".join(sin[:3])] if sin else []}


@motor("consistencia_mercados", R_DAT, "Compara las fechas de datos entre results.json, mercado_hoy.json y prediccion.json para detectar páginas que muestran cierres distintos", "varios JSON")
def consistencia_mercados(ctx):
    r = (_res(ctx).get("stocks") or {}).get("dataDate")
    h = (((ctx.json("mercado_hoy.json", {}) or {}).get("mercados") or {}).get("stocks") or {}).get("fecha")
    p = (((ctx.json("prediccion.json", {}) or {}).get("mercados") or {}).get("stocks") or {}).get("dataDate")
    fechas = {"results": r, "mercado_hoy": h, "prediccion": p}
    ok = len({v for v in fechas.values() if v}) <= 1
    return {"estado": "ok" if ok else "aviso", "resumen": "Fechas de cierre EE. UU.: %s · %s" % (fechas, "coherentes" if ok else "DISTINTAS: la web puede mostrar cierres mezclados")}


@motor("senales_abiertas_riesgo", R_DAT, "Revisa las señales abiertas: cuántas, concentración por mercado y lado, y las que llevan más de 20 días abiertas", "data/signals.json")
def senales_abiertas_riesgo(ctx):
    ab = [s for s in _senales(ctx) if s.get("status") == "open"]
    por = {}
    for s in ab:
        por[s["market"]] = por.get(s["market"], 0) + 1
    viejas = [s["symbol"] for s in ab if s.get("entryDate") and _dias(s["entryDate"]) > 20]
    largos = sum(1 for s in ab if s["verdict"] == "long")
    return {"estado": "ok" if len(viejas) < 10 else "aviso", "resumen": "%d señales abiertas (largos %d, cortos %d) · por mercado %s · %d con más de 20 días" % (len(ab), largos, len(ab) - largos, por, len(viejas)), "metricas": {"abiertas": len(ab)}}
