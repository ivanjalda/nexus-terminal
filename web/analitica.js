/* Analitica propia con consentimiento (Community16). Sin cookies de seguimiento, sin IP guardada, sin terceros.
   Solo actua si hay colector configurado: window.C16_ANALITICA = { url: "https://.../e", sitio: "nexus" }.
   Sin colector no muestra aviso ni envia nada (modo seco). */
(function () {
  "use strict";
  var C = window.C16_ANALITICA || {};
  if (!C.url) return;
  var KEY = "c16_consent";
  var es = /^es/i.test(document.documentElement.lang || navigator.language || "es");
  var T = es
    ? { t: "Usamos estadísticas anónimas de nuestra propia web para mejorarla. Sin datos personales ni publicidad.", a: "Aceptar", r: "Rechazar", c: "Cookies y estadísticas" }
    : { t: "We use anonymous statistics from our own site to improve it. No personal data, no advertising.", a: "Accept", r: "Decline", c: "Cookies and statistics" };
  var sid = null, etapa = "visita", enviado = {};

  function consent() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function guardar(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function azar() { var a = new Uint8Array(8); (window.crypto || {}).getRandomValues && crypto.getRandomValues(a); return Array.prototype.map.call(a, function (b) { return b.toString(16); }).join(""); }

  function enviar(ev, extra) {
    if (consent() !== "si") return;
    if (!sid) { try { sid = sessionStorage.getItem("c16_sid") || azar(); sessionStorage.setItem("c16_sid", sid); } catch (e) { sid = azar(); } }
    var d = { e: ev, p: location.pathname.slice(0, 120), s: C.sitio || "", sid: sid, l: es ? "es" : "en", t: Math.round(Date.now() / 1000) };
    if (extra) for (var k in extra) d[k] = extra[k];
    var cuerpo = JSON.stringify(d);
    if (navigator.sendBeacon) navigator.sendBeacon(C.url, new Blob([cuerpo], { type: "text/plain" }));
    else fetch(C.url, { method: "POST", body: cuerpo, keepalive: true, mode: "no-cors" });
  }
  window.C16_evento = function (ev, extra) { if (ev === "registro" || ev === "clic_premium" || ev === "pago") etapa = ev; enviar(ev, extra); };

  function arrancar() {
    var ref = (location.search.match(/[?&]utm_campaign=([\w-]{1,40})/) || [])[1];
    enviar("pagina_vista", ref ? { campana: ref } : null);
    document.addEventListener("click", function (x) {
      var a = x.target.closest && x.target.closest("a,button"); if (!a) return;
      var h = (a.getAttribute("href") || "") + " " + (a.getAttribute("data-premium") || "") + " " + (a.id || "");
      if (/premium|pro\b|planes|plans|pricing|precios/i.test(h) || a.hasAttribute("data-premium")) enviar("clic_premium");
      if (/registro|signup|crear-cuenta|cuenta-gratis/i.test(h) || a.hasAttribute("data-registro")) enviar("clic_registro");
    }, true);
    if (/\/(gracias|thanks|pago-ok|payment-success)/i.test(location.pathname)) enviar("pago");
    document.addEventListener("visibilitychange", function () {
      if (document.visibilityState === "hidden" && etapa !== "pago" && !enviado.salida) { enviado.salida = 1; enviar("salida", { etapa: etapa }); }
    });
  }

  function aviso() {
    var b = document.createElement("div");
    b.setAttribute("role", "dialog"); b.setAttribute("aria-label", T.c);
    b.style.cssText = "position:fixed;left:0;right:0;bottom:0;z-index:99999;background:#111;color:#fff;padding:14px 16px;display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:center;font:14px/1.4 system-ui,sans-serif";
    var p = document.createElement("span"); p.textContent = T.t; b.appendChild(p);
    function bt(txt, v) {
      var x = document.createElement("button"); x.type = "button"; x.textContent = txt;
      x.style.cssText = "min-width:110px;padding:9px 16px;border-radius:6px;border:2px solid #fff;background:#fff;color:#111;font:600 14px system-ui,sans-serif;cursor:pointer";
      x.onclick = function () { guardar(v); b.remove(); if (v === "si") arrancar(); };
      b.appendChild(x);
    }
    bt(T.r, "no"); bt(T.a, "si");   /* mismo tamaño y estilo: rechazar igual de facil que aceptar */
    document.body.appendChild(b);
  }
  window.C16_cookies_reabrir = function () { try { localStorage.removeItem(KEY); } catch (e) {} aviso(); };

  function iniciar() { var c = consent(); if (c === "si") arrancar(); else if (!c) aviso(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", iniciar); else iniciar();
})();
