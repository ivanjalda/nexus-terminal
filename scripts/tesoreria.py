#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tesorería de prueba de Nexus Terminal (punto 29 de la cola · TESORERIA.md del CEO).

Cartera con DINERO FICTICIO que copia cada señal publicada (data/signals.json y data/signals_mundo.json)
y mide aciertos, beneficio y pérdida máxima. Nunca usa dinero real ni se conecta a ningún bróker.

Reglas (supuestos, iguales para todas las señales):
- Capital ficticio inicial: 10.000 $. Cada señal = 100 $ (1 %), sin reinvertir.
- Entra y sale a los precios que ya registra el escáner (entryPrice/exitPrice); los cortos ya vienen con el signo correcto.
- Coste supuesto: 0,10 % por operación completa (comisión + deslizamiento).
- Las señales sin precio de entrada («unverified» o sin entrar) no cuentan.

Salida: data/tesoreria.json (resumen + historial diario del valor de la cartera, que se va acumulando).
Uso: python3 scripts/tesoreria.py [--seco]   (--seco imprime y no escribe)
"""
import json
import os
import sys
from datetime import date

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAPITAL = 10000.0
POR_SENAL = 100.0
COSTE = 0.10  # % por operación completa
FUENTES = ("data/signals.json", "data/signals_mundo.json")
SALIDA = "data/tesoreria.json"


def leer(ruta, defecto):
    try:
        with open(os.path.join(RAIZ, ruta), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def perdida_maxima(curva):
    """Mayor caída desde un máximo, en % del valor de la cartera. curva = [(fecha, valor)] ordenada."""
    pico, peor = None, 0.0
    for _, v in curva:
        pico = v if pico is None or v > pico else pico
        if pico:
            peor = min(peor, (v - pico) / pico * 100)
    return round(peor, 2)


def resumen(ops):
    cerradas = [o for o in ops if o["estado"] == "cerrada"]
    abiertas = [o for o in ops if o["estado"] == "abierta"]
    gan = [o for o in cerradas if o["pyg"] > 0]
    pyg_c = sum(o["pyg"] for o in cerradas)
    pyg_a = sum(o["pyg"] for o in abiertas)
    return {
        "operaciones_cerradas": len(cerradas),
        "operaciones_abiertas": len(abiertas),
        "aciertos_pct": round(len(gan) / len(cerradas) * 100, 1) if cerradas else None,
        "beneficio_cerradas_usd": round(pyg_c, 2),
        "beneficio_abiertas_usd": round(pyg_a, 2),
        "beneficio_medio_por_operacion_pct": round(pyg_c / len(cerradas) / POR_SENAL * 100, 2) if cerradas else None,
        "mejor_operacion_pct": round(max(o["ret"] for o in cerradas), 2) if cerradas else None,
        "peor_operacion_pct": round(min(o["ret"] for o in cerradas), 2) if cerradas else None,
    }


def calcular(senales, hoy=None):
    hoy = hoy or date.today().isoformat()
    ops = []
    for s in senales:
        if not s.get("entryPrice") or s.get("status") not in ("closed", "open"):
            continue
        if s["status"] == "closed" and s.get("returnPct") is not None:
            ret, estado, fecha = float(s["returnPct"]) - COSTE, "cerrada", s.get("exitDate") or s.get("entryDate")
        elif s["status"] == "open" and s.get("currentReturnPct") is not None:
            ret, estado, fecha = float(s["currentReturnPct"]) - COSTE, "abierta", hoy
        else:
            continue
        ops.append({"id": s.get("id"), "mercado": s.get("market", "?"), "lado": s.get("verdict"),
                    "estado": estado, "fecha": fecha, "ret": ret, "pyg": POR_SENAL * ret / 100})

    # Curva: beneficio realizado acumulado por fecha de cierre (+ lo abierto al final, a precio de hoy)
    por_dia = {}
    for o in ops:
        if o["estado"] == "cerrada":
            por_dia[o["fecha"]] = por_dia.get(o["fecha"], 0.0) + o["pyg"]
    curva, acum = [], CAPITAL
    for d in sorted(por_dia):
        acum += por_dia[d]
        curva.append((d, round(acum, 2)))
    abierto = sum(o["pyg"] for o in ops if o["estado"] == "abierta")
    valor = round(acum + abierto, 2)
    if not curva or curva[-1][0] < hoy:
        curva.append((hoy, valor))
    else:
        curva[-1] = (hoy, valor)

    mercados = {}
    for m in sorted({o["mercado"] for o in ops}):
        mercados[m] = resumen([o for o in ops if o["mercado"] == m])
    lados = {l: resumen([o for o in ops if o["lado"] == l]) for l in ("long", "short")}
    total = resumen(ops)
    return {
        "aviso": "Cartera de prueba con dinero FICTICIO. No es dinero real ni asesoramiento financiero.",
        "reglas": {"capital_inicial_usd": CAPITAL, "por_senal_usd": POR_SENAL, "coste_supuesto_pct": COSTE,
                   "reinvertir": False, "fuentes": list(FUENTES)},
        "fecha": hoy,
        "valor_cartera_usd": valor,
        "beneficio_total_usd": round(valor - CAPITAL, 2),
        "beneficio_total_pct": round((valor - CAPITAL) / CAPITAL * 100, 2),
        "perdida_maxima_pct": perdida_maxima(curva),
        "total": total,
        "por_mercado": mercados,
        "por_lado": lados,
        "_curva": curva,
    }


def main():
    seco = "--seco" in sys.argv
    senales = []
    for f in FUENTES:
        senales += leer(f, [])
    r = calcular(senales)
    curva = r.pop("_curva")
    previo = leer(SALIDA, {})
    hist = {h["fecha"]: h for h in previo.get("historial", [])}
    hist[r["fecha"]] = {"fecha": r["fecha"], "valor_usd": r["valor_cartera_usd"],
                        "aciertos_pct": r["total"]["aciertos_pct"], "cerradas": r["total"]["operaciones_cerradas"]}
    r["historial"] = [hist[k] for k in sorted(hist)][-400:]
    r["curva_realizada"] = [{"fecha": d, "valor_usd": v} for d, v in curva][-400:]
    t = r["total"]
    print(f"Tesorería de prueba · valor {r['valor_cartera_usd']} $ ({r['beneficio_total_pct']:+} %) · "
          f"aciertos {t['aciertos_pct']} % en {t['operaciones_cerradas']} cerradas · "
          f"abiertas {t['operaciones_abiertas']} · pérdida máxima {r['perdida_maxima_pct']} %")
    if not seco:
        with open(os.path.join(RAIZ, SALIDA), "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
