#!/usr/bin/env python3
"""Pruebas en seco de la tesorería de prueba (sin red, sin dinero real)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import tesoreria as t  # noqa: E402

fallos = 0


def ok(c, n):
    global fallos
    print(("✅ " if c else "❌ ") + n)
    fallos += 0 if c else 1


S = [
    {"id": "a", "market": "stocks", "verdict": "long", "status": "closed", "entryPrice": 10, "exitDate": "2026-11-01", "returnPct": 10.1},
    {"id": "b", "market": "stocks", "verdict": "short", "status": "closed", "entryPrice": 10, "exitDate": "2026-11-02", "returnPct": -20.1},
    {"id": "c", "market": "crypto", "verdict": "long", "status": "closed", "entryPrice": 10, "exitDate": "2026-11-03", "returnPct": 5.1},
    {"id": "d", "market": "stocks", "verdict": "long", "status": "open", "entryPrice": 10, "currentReturnPct": 2.1},
    {"id": "e", "market": "stocks", "verdict": "long", "status": "open", "entryPrice": None},
    {"id": "f", "market": "fx", "verdict": "short", "status": "unverified", "entryPrice": 1},
]
r = t.calcular(S, hoy="2026-12-07")
ok(r["total"]["operaciones_cerradas"] == 3 and r["total"]["operaciones_abiertas"] == 1, "cuenta cerradas y abiertas; ignora las que no entraron")
ok(r["total"]["aciertos_pct"] == 66.7, "aciertos: 2 de 3")
ok(abs(r["beneficio_total_usd"] - (10 - 20.2 + 5 + 2)) < 0.01, "beneficio en $ con 100 $ por señal y coste del 0,10 %")
# curva: 10000 -> 10010 -> 9989.8 (caída de 0,2018 %) -> 9994.8 -> hoy 9996.8
ok(r["perdida_maxima_pct"] == -0.2, "pérdida máxima desde el pico")
ok(set(r["por_mercado"]) == {"stocks", "crypto"} and r["por_lado"]["short"]["operaciones_cerradas"] == 1, "separa por mercado y por lado")
ok("FICTICIO" in r["aviso"], "avisa de que es dinero ficticio")
ok(t.calcular([], hoy="2026-12-07")["valor_cartera_usd"] == 10000, "sin señales no rompe")
print("\nFALLOS:", fallos)
sys.exit(1 if fallos else 0)
