// Colector de estadisticas anonimas (Cloudflare Worker + KV). NO guarda IP, ni agente, ni identificadores: solo contadores por dia.
// Sin desplegar: necesita autorizacion del dueno (crear KV "c16-analitica" y un secreto ANALITICA_TOKEN). Ver kit/LEEME.md.
const ORIGEN = ["https://nexusterminalalerts.com"]; // ajustar al sitio de ESTE repositorio
const EVENTOS = ["pagina_vista", "clic_registro", "registro", "clic_premium", "pago", "salida"];
export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    const cors = { "Access-Control-Allow-Origin": ORIGEN.includes(req.headers.get("Origin")) ? req.headers.get("Origin") : ORIGEN[0], "Vary": "Origin" };
    if (req.method === "OPTIONS") return new Response(null, { headers: { ...cors, "Access-Control-Allow-Methods": "POST", "Access-Control-Allow-Headers": "content-type" } });
    if (u.pathname === "/resumen" && req.headers.get("Authorization") === "Bearer " + env.ANALITICA_TOKEN) {
      const dias = {}, clics = {};
      const l = await env.KV.list({ prefix: "d:" });
      for (const k of l.keys) {
        const [, dia, ev, extra] = k.name.split("|");
        const n = parseInt(await env.KV.get(k.name) || "0", 10);
        dias[dia] = dias[dia] || { visitas: 0, registro: 0, clic_premium: 0, pago: 0, salidas: 0, paginas: {} };
        if (ev === "pagina_vista" && !extra) dias[dia].visitas += n;
        else if (ev === "pagina_vista") dias[dia].paginas[extra] = n;
        else if (ev === "campana") clics[extra] = (clics[extra] || 0) + n;
        else if (ev === "salida") dias[dia].salidas += n;
        else if (dias[dia][ev] !== undefined) dias[dia][ev] += n;
      }
      return Response.json({ dias, clics_publicaciones: clics }, { headers: cors });
    }
    if (req.method !== "POST" || !ORIGEN.includes(req.headers.get("Origin") || "")) return new Response("no", { status: 403 });
    let d; try { d = JSON.parse(await req.text()); } catch { return new Response("ok", { headers: cors }); }
    if (!EVENTOS.includes(d.e)) return new Response("ok", { headers: cors });
    const dia = new Date().toISOString().slice(0, 10), p = String(d.p || "/").slice(0, 120).replace(/[|]/g, "");
    const sumar = async (k) => env.KV.put(k, String(parseInt(await env.KV.get(k) || "0", 10) + 1), { expirationTtl: 60 * 60 * 24 * 400 });
    await sumar("d:|" + dia + "|" + d.e + "|");
    if (d.e === "pagina_vista") await sumar("d:|" + dia + "|" + d.e + "|" + p);
    if (d.campana && /^[\w-]{1,40}$/.test(d.campana)) await sumar("d:|" + dia + "|campana|" + d.campana);
    return new Response("ok", { headers: cors });  // se ignora d.sid y la IP: no se guardan
  },
};
