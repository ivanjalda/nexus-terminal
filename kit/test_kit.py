#!/usr/bin/env python3
"""Pruebas en seco del kit con datos de EJEMPLO en una carpeta temporal (no toca el repositorio)."""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))


def run(raiz, motor, extra=None):
    e = dict(os.environ, KIT_RAIZ=raiz, KIT_SIN_RED="1", KIT_SECO="1")
    e.pop("TELEGRAM_TOKEN", None)
    r = subprocess.run([sys.executable, os.path.join(AQUI, "motores.py"), motor], env=e, capture_output=True, text=True)
    assert r.returncode == 0, (motor, r.stdout, r.stderr)
    return r.stdout


def w(raiz, p, d):
    os.makedirs(os.path.dirname(os.path.join(raiz, p)), exist_ok=True)
    with open(os.path.join(raiz, p), "w", encoding="utf-8") as f:
        f.write(d if isinstance(d, str) else json.dumps(d))


def r(raiz, p):
    with open(os.path.join(raiz, p), encoding="utf-8") as f:
        return json.load(f)


def main():
    with tempfile.TemporaryDirectory() as t:
        hoy = dt.date.today().isoformat()
        w(t, "kit/config.json", {"negocio": "Prueba", "web": "https://ejemplo.test", "json_vigilados": ["a.json"],
                                 "fuente_publicaciones": "kit/pubs.json", "minimo_muestras": 2})
        # 1) mantenimiento: repara un JSON roto desde el historial de git
        w(t, "a.json", {"ok": 1})
        for c in (["git", "init", "-q"], ["git", "add", "-A"], ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):
            subprocess.run(c, cwd=t, check=True)
        w(t, "a.json", "{roto")
        run(t, "mantenimiento")
        assert r(t, "a.json") == {"ok": 1} and r(t, "data/kit_mantenimiento.json")["reparados"] == ["a.json"]
        # 2) preparar: sin datos rota ganchos; con viralidad elige el recomendado
        w(t, "kit/pubs.json", [{"id": "p1", "es": "Qué es RSI? https://ejemplo.test/a"}, {"id": "p2", "es": "5 trucos https://ejemplo.test/b"}])
        run(t, "preparar")
        c = r(t, "data/cola_redes.json")
        assert len(c) == 1 and c[0]["estado"] == "en_veto" and "utm_campaign" in c[0]["es"]
        run(t, "preparar")
        assert len(r(t, "data/cola_redes.json")) == 1  # no duplica
        # 3) veto: marcada vetada nunca sale; sin token no publica aunque pase el tiempo
        c[0]["salir_a"] = "2000-01-01T00:00+00:00"
        w(t, "data/cola_redes.json", c)
        run(t, "salir")
        assert r(t, "data/cola_redes.json")[0]["estado"] == "lista_sin_cuenta"
        c[0].update(estado="en_veto", vetado=True)
        w(t, "data/cola_redes.json", c)
        run(t, "salir")
        assert r(t, "data/cola_redes.json")[0]["estado"] == "vetada"
        # 4) viralidad: con muestras de ejemplo elige el mejor gancho; sin ellas, nada
        run(t, "viralidad")
        assert r(t, "data/viralidad.json")["recomendacion"] is None
        cola = [{"id": "e%d" % i, "estado": "publicada", "gancho": g, "hora_utc": 8, "redes": {}} for i, g in
                enumerate(["pregunta", "pregunta", "numero", "numero"])]
        w(t, "data/cola_redes.json", cola)
        w(t, "data/clics.json", {"e0": 10, "e1": 8, "e2": 1, "e3": 0})
        run(t, "viralidad")
        v = r(t, "data/viralidad.json")
        assert v["recomendacion"]["gancho"] == "pregunta" and v["fuente"] == "clics", v
        w(t, "data/cola_redes.json", [])
        run(t, "preparar")
        assert r(t, "data/cola_redes.json")[0]["gancho"] == "pregunta"  # el publicador elige segun lo que funciona
        # 5) predicciones: sin datos no inventa; con 4 semanas de EJEMPLO da rango
        run(t, "predicciones")
        assert r(t, "data/predicciones.json")["Visitas"] is None
        lunes = dt.date.today() - dt.timedelta(days=dt.date.today().weekday())
        dias = {}
        for s in range(1, 5):
            for d in range(7):
                dias[(lunes - dt.timedelta(weeks=s) + dt.timedelta(days=d)).isoformat()] = {"visitas": 10 * s, "registro": s}
        w(t, "data/analitica.json", {"dias": dias})
        run(t, "predicciones")
        p = r(t, "data/predicciones.json")["Visitas"]
        assert p and p["base_semanas"] == 3 and p["min"] <= p["max"], p
        # 6) motores sin origen autorizado se quedan en seco
        for m in ("analitica", "suscriptores"):
            assert "en seco" in run(t, m)
        # 7) motores propios de Nexus (datos de EJEMPLO)
        sen = [{"id": "a", "market": "stocks", "symbol": "AA", "verdict": "long", "status": "closed", "entryPrice": 10, "exitPrice": 11, "entryDate": "2026-01-01", "exitDate": "2026-01-05", "rsi": 55, "trendStrength": 3},
               {"id": "a", "market": "stocks", "symbol": "BB", "verdict": "short", "status": "closed", "entryPrice": 10, "exitPrice": 0, "entryDate": "2026-01-05", "exitDate": "2026-01-01", "rsi": 65, "trendStrength": 8}]
        w(t, "data/signals.json", sen)
        run(t, "calidad_datos")
        q = r(t, "data/calidad_datos.json")
        assert q["senales_revisadas"] == 2 and q["problemas"] >= 2, q
        run(t, "aciertos_indicador")
        tb = r(t, "data/aciertos_indicador.json")["tabla"]
        assert tb and all("aciertos_pct" not in f for f in tb), tb  # pocas muestras: no afirma nada
        w(t, "results.json", {"stocks": {"all": [{"symbol": "S%d" % i, "market": "stocks", "price": 1, "verdict": "long" if i < 5 else "neutral", "trendStrength": i} for i in range(30)]}})
        w(t, "kit/config.json", {"negocio": "Prueba", "web": "https://ejemplo.test", "json_vigilados": [], "selector_tamano": 5})
        run(t, "selector_matinal")
        d = list(r(t, "data/selector_matinal.json")["dias"].values())[0]
        assert len(d["motor"]) == 5 and len(d["control_azar"]) == 5
        assert not ({x["simbolo"] for x in d["motor"]} & {x["simbolo"] for x in d["control_azar"]})
    print("PRUEBAS DEL KIT: TODO OK")


main()
