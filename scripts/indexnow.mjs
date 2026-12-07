#!/usr/bin/env node
// Avisa gratis a Bing (y al resto de buscadores con IndexNow: Yandex, Seznam, Naver) de las páginas
// nuevas o cambiadas de nexusterminalalerts.com, para que el inversor de EE. UU. las encuentre antes.
// Sin cuenta: la llave es pública por diseño y está en la raíz de la web (<llave>.txt).
// Como mucho una vez al día; guarda lo enviado en data/indexnow.json.
// Uso: node scripts/indexnow.mjs [--seco] [--forzar]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
export const SITE = "https://nexusterminalalerts.com";
const HOST = "nexusterminalalerts.com";
export const ESTADO = path.join(ROOT, "data", "indexnow.json");

const hoy = () => new Date().toISOString().slice(0, 10);

export function llave(root = ROOT) {
  for (const f of fs.readdirSync(root).sort()) {
    const m = f.match(/^([0-9a-f]{32})\.txt$/);
    if (m && fs.readFileSync(path.join(root, f), "utf8").trim() === m[1]) return m[1];
  }
  return null;
}

export function urlsDelMapa(root = ROOT) {
  let xml = "";
  try { xml = fs.readFileSync(path.join(root, "sitemap.xml"), "utf8"); } catch { return []; }
  return [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1].trim()).filter((u) => u.startsWith(SITE));
}

function cargar() {
  try { return JSON.parse(fs.readFileSync(ESTADO, "utf8")); } catch { return { fecha: "", enviadas: [] }; }
}

// Primera vez: todas. Después: solo las nuevas (o todas si no hay nuevas, para refrescar).
export function preparar(st, todas) {
  const ya = new Set(st.enviadas || []);
  const nuevas = todas.filter((u) => !ya.has(u));
  return (nuevas.length ? nuevas : todas).slice(0, 10000);
}

export async function main(argv) {
  const seco = argv.includes("--seco");
  const key = llave();
  if (!key) { console.log("[indexnow] Falta el archivo de la llave en la raíz de la web."); return 0; }
  const st = cargar();
  if (st.fecha === hoy() && !argv.includes("--forzar")) { console.log("[indexnow] Hoy ya se avisó a Bing."); return 0; }
  const lote = preparar(st, urlsDelMapa());
  if (!lote.length) { console.log("[indexnow] No hay direcciones en el mapa del sitio."); return 0; }
  const cuerpo = { host: HOST, key, keyLocation: `${SITE}/${key}.txt`, urlList: lote };
  if (seco) { console.log(`[indexnow] (en seco) se avisaría a Bing de ${lote.length} páginas con la llave ${key}.`); return 0; }
  let codigo;
  try {
    const r = await fetch("https://api.indexnow.org/indexnow", {
      method: "POST",
      headers: { "Content-Type": "application/json; charset=utf-8", "User-Agent": "nexus-terminal-bot" },
      body: JSON.stringify(cuerpo),
      signal: AbortSignal.timeout(30000),
    });
    codigo = r.status;
  } catch (e) { // sin red: no rompe nada
    console.log(`[indexnow] No se pudo avisar a Bing: ${String(e).slice(0, 120)}`);
    return 0;
  }
  console.log(`[indexnow] Bing avisado de ${lote.length} páginas (respuesta ${codigo}).`);
  if (codigo === 200 || codigo === 202) {
    st.fecha = hoy();
    st.enviadas = [...new Set([...(st.enviadas || []), ...lote])].sort().slice(-5000);
    fs.mkdirSync(path.dirname(ESTADO), { recursive: true });
    fs.writeFileSync(ESTADO, JSON.stringify(st, null, 1));
  }
  return 0;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main(process.argv.slice(2)).then((c) => process.exit(c));
}
