// Noticias de mercado: lee titulares de varios medios (RSS público) y guarda noticias.json.
// Solo se guarda titular, medio, fecha y enlace a la fuente original. No se copia texto ni imágenes.
// Si un medio falla, se salta; si fallan todos, el archivo anterior se conserva.
import fs from "node:fs";

const FEEDS = {
  es: {
    a: [ // trading y mercados (columna de la izquierda): bolsa, divisas y cripto
      { s: "Expansión", u: "https://e00-expansion.uecdn.es/rss/mercados.xml" },
      { s: "Investing.com", u: "https://es.investing.com/rss/news_25.rss" },
      { s: "Investing.com", u: "https://es.investing.com/rss/market_overview_Technical.rss" },
      { s: "FXStreet", u: "https://www.fxstreet.es/rss/news" },
      { s: "Cointelegraph", u: "https://es.cointelegraph.com/rss" },
    ],
    b: [ // economía y empresas
      { s: "Expansión", u: "https://e00-expansion.uecdn.es/rss/empresas.xml" },
      { s: "Expansión", u: "https://e00-expansion.uecdn.es/rss/economia.xml" },
      { s: "Europa Press", u: "https://www.europapress.es/rss/rss.aspx?ch=136" },
      { s: "Cinco Días", u: "https://feeds.elpais.com/mrss-s/pages/ep/site/cincodias.elpais.com/portada" },
    ],
  },
  en: {
    a: [
      { s: "MarketWatch", u: "https://feeds.content.dowjones.io/public/rss/mw_marketpulse" },
      { s: "CNBC", u: "https://www.cnbc.com/id/15839069/device/rss/rss.html" },
      { s: "Investing.com", u: "https://www.investing.com/rss/news_25.rss" },
      { s: "Investing.com", u: "https://www.investing.com/rss/market_overview_Technical.rss" },
      { s: "Yahoo Finance", u: "https://finance.yahoo.com/news/rssindex" },
      { s: "FXStreet", u: "https://www.fxstreet.com/rss/news" },
      { s: "Cointelegraph", u: "https://cointelegraph.com/rss" },
      { s: "CoinDesk", u: "https://www.coindesk.com/arc/outboundfeeds/rss/" },
    ],
    b: [
      { s: "CNBC", u: "https://www.cnbc.com/id/20910258/device/rss/rss.html" },
      { s: "CNBC", u: "https://www.cnbc.com/id/10001147/device/rss/rss.html" },
      { s: "CNBC", u: "https://www.cnbc.com/id/10000664/device/rss/rss.html" },
      { s: "CNBC", u: "https://www.cnbc.com/id/15839135/device/rss/rss.html" },
    ],
  },
};
const MAX_AGE_DAYS = 4, PER_SOURCE = 6, TOTAL = 12;
const OUT = process.argv[2] || "noticias.json";
const OVERRIDE = process.env.NOTICIAS_FEEDS ? JSON.parse(process.env.NOTICIAS_FEEDS) : null; // solo para pruebas

const ENT = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " " };
function clean(x) {
  if (!x) return "";
  let s = String(x).replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1");
  s = s.replace(/<[^>]+>/g, " ");
  s = s.replace(/&(#x?[0-9a-fA-F]+|[a-zA-Z]+);/g, (m, e) => {
    if (e[0] === "#") { const n = e[1].toLowerCase() === "x" ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10); return Number.isFinite(n) ? String.fromCodePoint(n) : m; }
    return ENT[e] ?? m;
  });
  // por si el medio escapó dos veces
  s = s.replace(/&(amp|lt|gt|quot|apos);/g, (m, e) => ENT[e]);
  return s.replace(/\s+/g, " ").trim();
}
const tag = (blk, name) => { const m = blk.match(new RegExp(`<${name}(?:\\s[^>]*)?>([\\s\\S]*?)</${name}>`, "i")); return m ? m[1] : ""; };
// imagen que el propio medio ofrece en su RSS (miniatura); solo https. Si no hay, la noticia va sin imagen.
function image(b) {
  let m = b.match(/<media:(?:content|thumbnail)[^>]*?\burl=["']([^"']+)["']/i)
    || b.match(/<enclosure[^>]*?\burl=["']([^"']+)["'][^>]*?type=["']image/i)
    || b.match(/<enclosure[^>]*?type=["']image[^>]*?\burl=["']([^"']+)["']/i);
  if (!m) {
    const raw = b.replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
    m = raw.match(/<img[^>]*?\bsrc=["']([^"']+)["']/i);
  }
  if (!m) return undefined;
  const u = m[1].replace(/&amp;/g, "&").trim();
  return /^https:\/\/[^\s"'<>]+$/i.test(u) && u.length < 400 ? u : undefined;
}
function parse(xml) {
  const items = [];
  const blocks = xml.match(/<item[\s>][\s\S]*?<\/item>/gi) || xml.match(/<entry[\s>][\s\S]*?<\/entry>/gi) || [];
  for (const b of blocks) {
    const t = clean(tag(b, "title"));
    let u = clean(tag(b, "link"));
    if (!u) { const m = b.match(/<link[^>]*href=["']([^"']+)["']/i); if (m) u = m[1]; }
    if (!u) u = clean(tag(b, "guid"));
    const d = clean(tag(b, "pubDate") || tag(b, "published") || tag(b, "updated") || tag(b, "dc:date"));
    const ms = Date.parse(d);
    if (!t || !/^https?:\/\//i.test(u) || !Number.isFinite(ms)) continue;
    items.push({ t, u, ms, i: image(b) });
  }
  return items;
}
async function get(url) {
  const ac = new AbortController(); const to = setTimeout(() => ac.abort(), 15000);
  try {
    const r = await fetch(url, { signal: ac.signal, headers: { "User-Agent": "Mozilla/5.0 (compatible; NexusTerminalBot/1.0; +https://nexusterminalalerts.com)", Accept: "application/rss+xml, application/xml, text/xml, */*" } });
    if (!r.ok) throw new Error("HTTP " + r.status);
    return await r.text();
  } finally { clearTimeout(to); }
}
const norm = (t) => t.toLowerCase().replace(/[^a-z0-9áéíóúñ ]/g, "").slice(0, 60);


// ---- Academia (Valmont & Co.): portadas, títulos y precios reales de su web, para la publicidad ----
// Valmont dejó Shopify: su catálogo real está en valmontco.com/data/catalog.json y cada ficha en /#/p/<id>.
// (Antes se leía /products.json de Shopify; al fallar se quedaba academia.json del 27/11 con enlaces a páginas que ya no existen.)
const ACADEMIA_CAT = process.env.ACADEMIA_CATALOGO || "https://valmontco.com/data/catalog.json";
async function academia() {
  try {
    const c = JSON.parse(await get(ACADEMIA_CAT));
    const base = new URL(ACADEMIA_CAT).origin;
    const ps = (c.products || []).filter((p) => p.id && p.price_usd > 0 && p.pay_url && (p.images_web || p.images || []).length);
    const ficha = (p, en) => ({
      t: String((en ? p.title_en : p.title) || p.title || "").replace(/["“”]/g, "").trim(),
      u: `${base}/${en ? "?lang=en" : ""}#/p/${p.id}`,
      i: `${base}/${(p.images_web || p.images)[0]}`,
      p: Number(p.price_usd),
      l: p.lang || "es",
    });
    const esGuia = (p) => p.kind === "book" && /(^|-)guide(-|$)/.test(p.id);
    const guias = ps.filter(esGuia), cursos = ps.filter((p) => p.kind === "course");
    const out = {
      generado: new Date().toISOString(),
      guias: guias.filter((p) => p.lang !== "en").map((p) => ficha(p, false)),
      cursos: cursos.map((p) => ficha(p, false)),
      guias_en: guias.filter((p) => p.lang === "en").map((p) => ficha(p, true)),
      cursos_en: cursos.map((p) => ficha(p, true)),
    };
    console.log(`Academia: ${out.guias.length} guías ES, ${out.guias_en.length} EN, ${out.cursos.length} cursos`);
    if (out.guias.length || out.cursos.length) fs.writeFileSync(process.env.ACADEMIA_OUT || "academia.json", JSON.stringify(out));
  } catch (e) { console.log(`Academia: no disponible (${e.message || e})`); }
}

async function main() {
  const feeds = OVERRIDE || FEEDS, ok = [], fail = [], now = Date.now();
  const out = { generado: new Date().toISOString(), es: { a: [], b: [] }, en: { a: [], b: [] } };
  for (const lang of Object.keys(feeds)) for (const col of Object.keys(feeds[lang])) {
    const all = [];
    for (const f of feeds[lang][col]) {
      try {
        const items = parse(await get(f.u)).filter((i) => i.ms <= now + 3600e3 && now - i.ms < MAX_AGE_DAYS * 864e5);
        if (!items.length) throw new Error("sin titulares");
        ok.push(`${f.s} (${lang}/${col}): ${items.length}`);
        items.sort((x, y) => y.ms - x.ms).slice(0, PER_SOURCE * 2).forEach((i) => all.push({ ...i, s: f.s }));
      } catch (e) { fail.push(`${f.s} (${lang}/${col}): ${e.message || e}`); }
    }
    all.sort((x, y) => y.ms - x.ms);
    const seen = new Set(), per = {}, pick = [];
    for (const i of all) {
      const k = norm(i.t); if (seen.has(k)) continue;
      per[i.s] = (per[i.s] || 0) + 1; if (per[i.s] > PER_SOURCE) continue;
      seen.add(k); pick.push({ t: i.t, u: i.u, s: i.s, d: new Date(i.ms).toISOString(), ...(i.i ? { i: i.i } : {}) });
      if (pick.length >= TOTAL) break;
    }
    out[lang][col] = pick;
  }
  console.log("Medios que respondieron:\n  " + (ok.join("\n  ") || "ninguno"));
  console.log("Medios que NO respondieron:\n  " + (fail.join("\n  ") || "ninguno"));
  const total = ["es", "en"].reduce((n, l) => n + out[l].a.length + out[l].b.length, 0);
  if (!total) { console.log("Ningún titular nuevo: se conserva el archivo anterior."); return; }
  fs.writeFileSync(OUT, JSON.stringify(out));
  console.log("noticias.json escrito: es " + out.es.a.length + "+" + out.es.b.length + ", en " + out.en.a.length + "+" + out.en.b.length);
}
main().then(academia).catch((e) => { console.error(e); process.exit(0); });
