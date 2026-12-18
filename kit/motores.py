#!/usr/bin/env python3
"""Kit de motores de Community16 (un negocio = un repositorio; la config esta en kit/config.json).

Uso:  python3 kit/motores.py <motor> [--seco]
Motores: mantenimiento, competencia, preparar, salir, viralidad, analitica, suscriptores, predicciones, calidad_datos, aciertos_indicador, selector_matinal

--seco  = no envia nada a internet (ni Telegram, ni Meta, ni lecturas externas); solo calcula y muestra.
Sin secretos configurados, cada motor se queda en seco por si solo y lo dice en su salida.
Solo libreria estandar. Nunca inventa cifras: sin datos reales dice "sin datos".
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

RAIZ = os.environ.get("KIT_RAIZ") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECO = "--seco" in sys.argv or os.environ.get("KIT_SECO") == "1"
UA = "Mozilla/5.0 (compatible; Community16-kit/1.0)"
AHORA = lambda: dt.datetime.now(dt.timezone.utc)  # noqa: E731


def ruta(*p):
    return os.path.join(RAIZ, *p)


def leer(p, defecto=None):
    try:
        with open(ruta(p), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def guardar(p, datos):
    os.makedirs(os.path.dirname(ruta(p)) or RAIZ, exist_ok=True)
    with open(ruta(p), "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write("\n")


CFG = leer("kit/config.json", {}) or {}
NEG = CFG.get("negocio", "Negocio")
WEB = CFG.get("web", "").rstrip("/")


def env(n):
    return os.environ.get(n, "").strip()


def chat_dueno():
    return env("TELEGRAM_CHAT_OWNER") or env("TELEGRAM_CHAT_ID")


def http(url, datos=None, cabeceras=None, timeout=25):
    """GET o POST. Devuelve (codigo, texto). En seco no sale a internet."""
    if SECO or env("KIT_SIN_RED") == "1":
        return None, ""
    h = {"User-Agent": UA}
    h.update(cabeceras or {})
    req = urllib.request.Request(url, data=datos, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return 0, ""


def telegram(texto, botones=None):
    token, chat = env("TELEGRAM_TOKEN"), chat_dueno()
    if SECO or not token or not chat:
        print("[telegram en seco] " + texto.replace("\n", " | ")[:300])
        return False
    cuerpo = {"chat_id": chat, "text": texto, "disable_web_page_preview": "true"}
    if botones:
        cuerpo["reply_markup"] = json.dumps({"inline_keyboard": botones})
    c, _ = http("https://api.telegram.org/bot%s/sendMessage" % token, urllib.parse.urlencode(cuerpo).encode())
    return c == 200


def git_texto(rev, p):
    try:
        return subprocess.run(["git", "-C", RAIZ, "show", "%s:%s" % (rev, p)], capture_output=True, timeout=20,
                              check=True).stdout.decode("utf-8")
    except Exception:
        return None


# ---------------------------------------------------------------- 1) mantenimiento y reparacion
def mantenimiento():
    vigilados = CFG.get("json_vigilados") or []
    ok, reparados, rotos = 0, [], []
    for p in vigilados:
        if not os.path.exists(ruta(p)):
            continue
        if leer(p) is not None:
            ok += 1
            continue
        fixed = False
        try:
            revs = subprocess.run(["git", "-C", RAIZ, "log", "--format=%H", "-n", "10", "--", p], capture_output=True,
                                  timeout=20).stdout.decode().split()
        except Exception:
            revs = []
        for rev in revs:
            t = git_texto(rev, p)
            try:
                json.loads(t or "")
            except ValueError:
                continue
            with open(ruta(p), "w", encoding="utf-8") as f:
                f.write(t)
            reparados.append(p)
            fixed = True
            break
        if not fixed:
            rotos.append(p)
    caidas = []
    for u in CFG.get("urls_clave") or []:
        c, _ = http(u)
        if c is not None and not (200 <= c < 400):
            caidas.append("%s (%s)" % (u, c))
    est = {"fecha": AHORA().isoformat(timespec="minutes"), "json_correctos": ok, "reparados": reparados,
           "sin_reparar": rotos, "urls_caidas": caidas, "urls_revisadas": 0 if SECO else len(CFG.get("urls_clave") or [])}
    guardar("data/kit_mantenimiento.json", est)
    if reparados or rotos or caidas:
        telegram("%s: mantenimiento. Reparado solo: %s. Sin poder reparar: %s. Páginas que no responden: %s." % (
            NEG, ", ".join(reparados) or "nada", ", ".join(rotos) or "nada", ", ".join(caidas) or "ninguna"))
    print("mantenimiento:", json.dumps(est, ensure_ascii=False))
    return 1 if rotos else 0


# ---------------------------------------------------------------- 2) mejora diaria con la competencia (solo paginas publicas)
def ficha(html):
    g = lambda r: (re.search(r, html, re.I | re.S) or [None, ""])[1].strip()  # noqa: E731
    return {"titulo": re.sub(r"\s+", " ", g(r"<title[^>]*>(.*?)</title>"))[:160],
            "descripcion": re.sub(r"\s+", " ", g(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']'))[:240],
            "h1": len(re.findall(r"<h1[\s>]", html, re.I)), "json_ld": "application/ld+json" in html,
            "faq": "FAQPage" in html, "hreflang": len(re.findall(r"hreflang=", html, re.I)),
            "idiomas_visibles": len(set(re.findall(r'lang=["\']([a-z]{2})', html, re.I)))}


def competencia():
    prev = leer("data/competencia.json", {}) or {}
    nuevo, cambios = {}, []
    mio_c, mio_h = http(WEB + "/") if WEB else (None, "")
    mio = ficha(mio_h) if mio_h else None
    for u in CFG.get("competencia") or []:
        c, h = http(u)
        if not h:
            continue
        f = ficha(h)
        nuevo[u] = f
        antes = prev.get(u)
        if antes:
            for k in ("titulo", "descripcion", "faq", "json_ld"):
                if antes.get(k) != f.get(k):
                    cambios.append("%s cambió su %s" % (u.split("//")[-1].strip("/"), k))
    ideas = []
    if mio:
        for u, f in nuevo.items():
            if f["faq"] and not mio["faq"]:
                ideas.append("%s marca sus preguntas frecuentes para Google y nuestra portada no." % u.split("//")[-1].strip("/"))
            if f["hreflang"] > mio["hreflang"]:
                ideas.append("%s declara más versiones de idioma que nuestra portada." % u.split("//")[-1].strip("/"))
    guardar("data/competencia.json", {"fecha": AHORA().date().isoformat(), "fuentes": "solo paginas publicas", **nuevo})
    guardar("data/competencia_ideas.json", {"fecha": AHORA().date().isoformat(), "cambios": cambios, "ideas": ideas[:6],
                                            "nota": "Ideas para revisar; no se aplican solas."})
    if cambios or ideas:
        telegram("%s: la competencia (páginas públicas) hoy. %s %s" % (NEG, "; ".join(cambios[:3]), " ".join(ideas[:2])))
    print("competencia: %d fichas, %d cambios, %d ideas" % (len(nuevo), len(cambios), len(ideas)))
    return 0


# ---------------------------------------------------------------- 3) publicacion con aviso y veto de 2 horas
REDES = ("facebook", "instagram", "x", "tiktok", "pinterest")


def gancho(texto):
    p = (texto or "").strip().split("\n")[0]
    if "?" in p or "¿" in p:
        return "pregunta"
    if re.search(r"\d", p):
        return "numero"
    if re.search(r"gratis|free", p, re.I):
        return "gratis"
    return "afirmacion"


def candidatos():
    """Lista de publicaciones posibles de hoy: [{id, es, en, gancho, enlace}]"""
    fuente = CFG.get("fuente_publicaciones", "publicaciones.json")
    d = leer(fuente)
    hoy = AHORA().date()
    if isinstance(d, dict) and "hoy" in d:  # formato LinguaTurbo
        h = d["hoy"]
        base = (h.get("facebook") or h.get("instagram") or {})
        return [{"id": h.get("fecha", hoy.isoformat()), "es": base.get("es", ""), "en": base.get("en", ""),
                 "tema": h.get("tema", "dia")}]
    if isinstance(d, list):  # kit de N publicaciones fijas (formato Nexus)
        ya = {e.get("origen") for e in (leer("data/cola_redes.json", []) or [])}
        libres = [x for x in d if x.get("id") not in ya] or d
        return [{"id": "%s-%s" % (x["id"], hoy), "origen": x["id"], "es": x.get("es", ""), "en": x.get("en", ""),
                 "tema": x.get("tema", "")} for x in libres]
    return []


def elegir(cands):
    v = leer("data/viralidad.json", {}) or {}
    rec = (v.get("recomendacion") or {})
    quiero = rec.get("gancho")
    if quiero:
        for c in cands:
            if gancho(c["es"]) == quiero:
                return c, "viralidad: el gancho «%s» es el que mejor funciona" % quiero
    # sin datos: rotar el gancho menos probado para ir aprendiendo
    probados = {k: x.get("n", 0) for k, x in ((v.get("ranking") or {}).get("gancho") or {}).items()}
    cands = sorted(cands, key=lambda c: probados.get(gancho(c["es"]), 0))
    return (cands[0] if cands else None), "rotación para aprender (aún sin datos suficientes)"


def con_utm(texto, pid):
    def f(m):
        u = m.group(0)
        if WEB and u.startswith(WEB) and "utm_" not in u:
            return u + ("&" if "?" in u else "?") + "utm_source=redes&utm_campaign=" + pid
        return u
    return re.sub(r"https?://[^\s]+", f, texto or "")


def preparar():
    cola = leer("data/cola_redes.json", []) or []
    cands = candidatos()
    if not cands:
        print("preparar: sin publicaciones disponibles")
        return 0
    hoy = AHORA().date().isoformat()
    if any(e.get("fecha") == hoy for e in cola):
        print("preparar: ya hay publicación en cola para hoy")
        return 0
    c, motivo = elegir(cands)
    pid = re.sub(r"[^a-zA-Z0-9-]", "", c["id"])[:40]
    salida = AHORA() + dt.timedelta(hours=2)
    e = {"id": pid, "origen": c.get("origen"), "fecha": hoy, "es": con_utm(c["es"], pid), "en": con_utm(c["en"], pid),
         "gancho": gancho(c["es"]), "hora_utc": salida.hour, "salir_a": salida.isoformat(timespec="minutes"),
         "estado": "en_veto", "motivo": motivo, "redes": {}}
    cola.append(e)
    guardar("data/cola_redes.json", cola[-60:])
    ok = telegram("%s: publicación de hoy (sale sola en 2 horas si no la paras).\n\n%s\n\nElegida por: %s" % (
        NEG, e["es"][:700], motivo), [[{"text": "🚫 No publicar", "callback_data": "pub_no_" + pid}]])
    print("preparar: en cola %s (aviso enviado: %s)" % (pid, ok))
    return 0


def veto_pulsado(pid):
    """Veto si la cola lo marca, o si el bot guarda la pulsacion y nadie la ha consumido (getUpdates)."""
    token = env("TELEGRAM_TOKEN")
    if not token or SECO:
        return False
    c, t = http("https://api.telegram.org/bot%s/getUpdates" % token)
    if c != 200:
        return False
    try:
        return any((u.get("callback_query") or {}).get("data") == "pub_no_" + pid for u in json.loads(t).get("result", []))
    except ValueError:
        return False


def publicar_facebook(texto):
    tk, pg = env("META_PAGE_TOKEN"), env("META_PAGE_ID")
    if not tk or not pg:
        return None
    ver = CFG.get("meta_version", "v21.0")
    c, t = http("https://graph.facebook.com/%s/%s/feed" % (ver, pg),
                urllib.parse.urlencode({"message": texto, "access_token": tk}).encode())
    try:
        return json.loads(t).get("id") if c == 200 else None
    except ValueError:
        return None


def salir():
    cola = leer("data/cola_redes.json", []) or []
    cambios = 0
    for e in cola:
        if e.get("estado") != "en_veto":
            continue
        if e.get("vetado") or veto_pulsado(e["id"]):
            e["estado"], cambios = "vetada", cambios + 1
            continue
        if AHORA() < dt.datetime.fromisoformat(e["salir_a"] + ("+00:00" if "+" not in e["salir_a"] else "")):
            continue
        pid = publicar_facebook(e["es"]) if not SECO else None
        if pid:
            e["estado"], e["redes"] = "publicada", {"facebook": pid}
            telegram("%s: publicado en Facebook (%s)." % (NEG, e["id"]))
        else:
            e["estado"], e["nota"] = "lista_sin_cuenta", "Pasó el veto pero no hay cuenta/token de Meta configurado; no se publicó."
        cambios += 1
    if cambios:
        guardar("data/cola_redes.json", cola)
    print("salir: %d cambios" % cambios)
    return 0


# ---------------------------------------------------------------- 4) viralidad
def puntos(m):
    return m.get("clics", 0) * 3 + m.get("guardados", 0) * 2 + m.get("alcance", 0) * 0.05


def medir_meta(e):
    tk = env("META_PAGE_TOKEN")
    pid = (e.get("redes") or {}).get("facebook")
    if not tk or not pid or SECO:
        return None
    mets = ",".join(CFG.get("metricas_facebook") or ["post_impressions_unique", "post_clicks"])
    c, t = http("https://graph.facebook.com/%s/%s/insights?metric=%s&access_token=%s" % (
        CFG.get("meta_version", "v21.0"), pid, mets, tk))
    if c != 200:
        return None
    try:
        v = {x["name"]: (x["values"][0]["value"] if x.get("values") else 0) for x in json.loads(t).get("data", [])}
    except (ValueError, KeyError):
        return None
    return {"alcance": v.get("post_impressions_unique", 0), "clics": v.get("post_clicks", 0)}


def viralidad():
    cola = leer("data/cola_redes.json", []) or []
    clics = leer("data/clics.json", {}) or {}  # {id_publicacion: clics} de enlaces propios (analitica con consentimiento)
    medidas, fuente = [], set()
    for e in cola:
        if e.get("estado") != "publicada":
            continue
        m = medir_meta(e) or {}
        if m:
            fuente.add("meta")
        if e["id"] in clics:
            m["clics"] = m.get("clics", 0) + clics[e["id"]]
            fuente.add("clics")
        if m:
            e["medidas"] = m
            medidas.append(e)
    rank = {}
    for dim, f in (("gancho", lambda e: e.get("gancho")), ("hora", lambda e: "%02d" % e.get("hora_utc", 0)),
                   ("red", lambda e: "facebook")):
        acc = {}
        for e in medidas:
            acc.setdefault(f(e), []).append(puntos(e["medidas"]))
        rank[dim] = {k: {"n": len(v), "media": round(sum(v) / len(v), 2)} for k, v in acc.items()}
    def mejor(dim):
        c = [(x["media"], k) for k, x in rank[dim].items() if x["n"] >= CFG.get("minimo_muestras", 3)]
        return max(c)[1] if c else None
    rec = {"gancho": mejor("gancho"), "hora_utc": mejor("hora"), "red": mejor("red")}
    out = {"fecha": AHORA().date().isoformat(), "fuente": "+".join(sorted(fuente)) or "sin_datos",
           "publicaciones_medidas": len(medidas), "ranking": rank,
           "recomendacion": rec if any(rec.values()) else None,
           "nota": "Solo cuenta publicaciones propias ya medidas. Con menos de %d por categoría no se recomienda nada." % CFG.get("minimo_muestras", 3)}
    guardar("data/viralidad.json", out)
    if medidas:
        guardar("data/cola_redes.json", cola)
    print("viralidad:", json.dumps({k: out[k] for k in ("fuente", "publicaciones_medidas", "recomendacion")}, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------- 5) analitica con consentimiento (agregado anonimo)
def analitica():
    url, tk = env("ANALITICA_URL"), env("ANALITICA_TOKEN")
    if not url or not tk or SECO:
        print("analitica: en seco (falta colector desplegado: ANALITICA_URL / ANALITICA_TOKEN)")
        return 0
    c, t = http(url.rstrip("/") + "/resumen", cabeceras={"Authorization": "Bearer " + tk})
    try:
        dias = json.loads(t) if c == 200 else None
    except ValueError:
        dias = None
    if not isinstance(dias, dict):
        print("analitica: el colector no respondió; sin cambios")
        return 0
    hist = leer("data/analitica.json", {"dias": {}}) or {"dias": {}}
    hist["dias"].update(dias.get("dias", dias))
    guardar("data/analitica.json", hist)
    guardar("data/clics.json", dias.get("clics_publicaciones", leer("data/clics.json", {}) or {}))
    print("analitica: %d días guardados" % len(hist["dias"]))
    return 0


# ---------------------------------------------------------------- 6) suscriptores (gratis + Premium; no toca precios ni pagos)
def suscriptores():
    url, tk = env("SUSCRIPTORES_URL"), env("SUSCRIPTORES_TOKEN")
    if not url or not tk or SECO:
        print("suscriptores: en seco (falta origen de datos autorizado: SUSCRIPTORES_URL / SUSCRIPTORES_TOKEN)")
        return 0
    c, t = http(url, cabeceras={"Authorization": "Bearer " + tk})
    try:
        d = json.loads(t) if c == 200 else None
    except ValueError:
        d = None
    if not d or "gratis" not in d:
        print("suscriptores: sin respuesta válida; sin cambios")
        return 0
    h = leer("data/suscriptores.json", {"historial": {}}) or {"historial": {}}
    h["historial"][AHORA().date().isoformat()] = {"gratis": d.get("gratis"), "premium": d.get("premium")}
    guardar("data/suscriptores.json", h)
    print("suscriptores guardados")
    return 0


# ---------------------------------------------------------------- 7) predicciones semanales (solo con datos reales)
def semanas(dias, clave):
    por = {}
    for dia, v in sorted(dias.items()):
        d = dt.date.fromisoformat(dia)
        por[(d - dt.timedelta(days=d.weekday())).isoformat()] = por.get((d - dt.timedelta(days=d.weekday())).isoformat(), 0) + (v.get(clave) or 0)
    return por


def predecir(serie, minimo=3):
    ult = list(serie.values())[-4:-1] if len(serie) >= minimo + 1 else []  # semanas completas, sin la actual
    if len(ult) < minimo:
        return None
    return {"min": min(ult), "max": max(ult), "base_semanas": len(ult)}


def predicciones():
    an = (leer("data/analitica.json", {}) or {}).get("dias", {})
    su = (leer("data/suscriptores.json", {}) or {}).get("historial", {})
    lineas, out = [], {"fecha": AHORA().date().isoformat()}
    for nombre, serie in (("Visitas", semanas(an, "visitas")), ("Altas nuevas", semanas(an, "registro"))):
        p = predecir(serie)
        out[nombre] = p
        if p:
            lineas.append("%s previstas la semana que viene: entre %d y %d (según %d semanas reales)." % (
                nombre, p["min"], p["max"], p["base_semanas"]))
        else:
            lineas.append("%s: todavía no hay semanas reales suficientes; no hago previsión." % nombre)
    if su:
        u = sorted(su)[-1]
        lineas.append("Suscriptores a %s: %s gratis, %s Premium." % (u, su[u].get("gratis"), su[u].get("premium")))
    guardar("data/predicciones.json", out)
    telegram("%s: resumen de la semana.\n%s" % (NEG, "\n".join(lineas)))
    print("predicciones:", json.dumps(out, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------- 8) motores propios de Nexus (solo calculan con datos ya publicados)
def rendimiento(x):
    """Rendimiento % de una senal cerrada (largo: sube gana; corto: baja gana). None si faltan datos."""
    try:
        e, f = float(x["entryPrice"]), float(x["exitPrice"])
    except (KeyError, TypeError, ValueError):
        return None
    if e <= 0 or f <= 0:
        return None
    r = (f / e - 1) * 100
    return r if x.get("verdict") == "long" else -r


def todas_senales():
    out = []
    for p in ("data/signals.json", "data/signals_mundo.json"):
        d = leer(p, []) or []
        if isinstance(d, list):
            out += [x for x in d if isinstance(x, dict)]
    return out


def calidad_datos():
    """Revisa que los datos publicados no tengan errores (precios raros, fechas al reves, repetidos, datos viejos)."""
    problemas, ids, n = [], set(), 0
    for x in todas_senales():
        n += 1
        i = x.get("id")
        if i in ids:
            problemas.append({"id": i, "fallo": "id repetido"})
        ids.add(i)
        if x.get("status") == "closed":
            r = rendimiento(x)
            if r is None:
                problemas.append({"id": i, "fallo": "cerrada sin precios validos"})
            elif abs(r) > 60:
                problemas.append({"id": i, "fallo": "rendimiento extremo (%.0f %%): revisar precio o split" % r})
            if x.get("entryDate") and x.get("exitDate") and x["exitDate"] < x["entryDate"]:
                problemas.append({"id": i, "fallo": "salida antes que entrada"})
    viejos = []
    for arch in ("results.json", "results_mundo.json"):
        d = leer(arch, {}) or {}
        for mercado, v in (d.items() if isinstance(d, dict) else []):
            f = (v or {}).get("dataDate") if isinstance(v, dict) else None
            if f:
                try:
                    dias = (AHORA().date() - dt.date.fromisoformat(f)).days
                except ValueError:
                    dias = None
                if dias is not None and dias > 4:
                    viejos.append({"archivo": arch, "mercado": mercado, "dias": dias})
    out = {"fecha": AHORA().date().isoformat(), "senales_revisadas": n, "problemas": len(problemas),
           "ejemplos": problemas[:20], "datos_viejos": viejos}
    guardar("data/calidad_datos.json", out)
    print("calidad_datos: %d senales, %d problemas, %d fuentes con datos viejos" % (n, len(problemas), len(viejos)))
    if (problemas or viejos) and n:
        telegram("%s: control de calidad de datos. %d problemas en %d senales; %d fuentes con datos de mas de 4 dias." % (
            NEG, len(problemas), n, len(viejos)))
    return 0


def tramo(v, cortes):
    for c in cortes:
        if v < c:
            return "<%g" % c
    return ">=%g" % cortes[-1]


def aciertos_indicador():
    """Mide, con senales YA cerradas, cuanto acierta cada tramo de RSI y de fuerza de tendencia. Sin muestras suficientes no afirma nada."""
    minimo = int(CFG.get("minimo_muestras_indicador", 30))
    grupos = {}
    for x in todas_senales():
        if x.get("status") != "closed":
            continue
        r = rendimiento(x)
        if r is None:
            continue
        for nombre, valor, cortes in (("rsi", x.get("rsi"), (40, 50, 60, 70)), ("fuerza_tendencia", x.get("trendStrength"), (2, 5, 10, 20))):
            if isinstance(valor, (int, float)):
                grupos.setdefault((nombre, x.get("verdict"), tramo(valor, cortes)), []).append(r)
    tabla = []
    for (ind, ver, tr), rs in sorted(grupos.items()):
        fila = {"indicador": ind, "senal": ver, "tramo": tr, "cerradas": len(rs)}
        if len(rs) >= minimo:
            fila["aciertos_pct"] = round(100.0 * sum(1 for r in rs if r > 0) / len(rs), 1)
            fila["rendimiento_medio_pct"] = round(sum(rs) / len(rs), 2)
        else:
            fila["nota"] = "pocas muestras (minimo %d): no se afirma nada" % minimo
        tabla.append(fila)
    out = {"fecha": AHORA().date().isoformat(), "minimo_muestras": minimo, "tabla": tabla,
           "aviso": "Resultado pasado de senales cerradas; no garantiza resultados futuros."}
    guardar("data/aciertos_indicador.json", out)
    print("aciertos_indicador: %d tramos, %d con muestras suficientes" % (len(tabla), sum(1 for f in tabla if "aciertos_pct" in f)))
    return 0


def selector_matinal():
    """Cada manana elige unos 40 activos con las senales mas fuertes y, aparte, un grupo de control al azar (misma semilla del dia,
    reproducible). Los apunta SIN resultado: cuando cierren se compara el grupo del motor contra el azar."""
    n = int(CFG.get("selector_tamano", 40))
    hoy = AHORA().date().isoformat()
    res = leer("results.json", {}) or {}
    pool = []
    for mercado in ("stocks", "crypto", "fx"):
        for x in (res.get(mercado, {}) or {}).get("all", []) or []:
            if isinstance(x, dict) and x.get("symbol"):
                pool.append(x)
    hist = leer("data/selector_matinal.json", {"dias": {}}) or {"dias": {}}
    if not pool:
        print("selector_matinal: sin datos del escaner hoy; no elige nada")
        return 0
    con_senal = sorted([x for x in pool if x.get("verdict") in ("long", "short")],
                       key=lambda x: -abs(x.get("trendStrength") or 0))[:n]
    elegidos = {(x["market"], x["symbol"]) for x in con_senal}
    resto = sorted([x for x in pool if (x["market"], x["symbol"]) not in elegidos], key=lambda x: (x["market"], x["symbol"]))
    import random
    azar = random.Random(hoy).sample(resto, min(n, len(resto)))

    def fila(x):
        return {"mercado": x["market"], "simbolo": x["symbol"], "precio": x.get("price"), "senal": x.get("verdict")}
    hist["dias"][hoy] = {"motor": [fila(x) for x in con_senal], "control_azar": [fila(x) for x in azar]}
    for d in sorted(hist["dias"])[:-60]:
        del hist["dias"][d]
    guardar("data/selector_matinal.json", hist)
    print("selector_matinal: %d elegidos por el motor y %d de control al azar (%s)" % (len(con_senal), len(azar), hoy))
    return 0


MOTORES = {"mantenimiento": mantenimiento, "competencia": competencia, "preparar": preparar, "salir": salir,
           "viralidad": viralidad, "analitica": analitica, "suscriptores": suscriptores, "predicciones": predicciones,
           "calidad_datos": calidad_datos, "aciertos_indicador": aciertos_indicador, "selector_matinal": selector_matinal}

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a or a[0] not in MOTORES:
        print("Motores:", ", ".join(MOTORES))
        sys.exit(2)
    sys.exit(MOTORES[a[0]]())
