// Pruebas en seco del aviso a Bing (sin red). Uso: node --test tests/
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import * as ix from "../scripts/indexnow.mjs";

test("llave pública en la raíz", () => {
  const k = ix.llave();
  assert.ok(k && k.length === 32);
  assert.equal(fs.readFileSync(path.join(ix.ROOT, k + ".txt"), "utf8").trim(), k);
});

test("mapa del sitio: solo del dominio y con las páginas de búsqueda", () => {
  const urls = ix.urlsDelMapa();
  assert.ok(urls.length >= 10);
  assert.ok(urls.every((u) => u.startsWith("https://nexusterminalalerts.com")));
  assert.ok(urls.some((u) => u.includes("escaner-de-acciones-gratis")));
});

test("solo las nuevas tras la primera vez", () => {
  const todas = ["https://nexusterminalalerts.com/a", "https://nexusterminalalerts.com/b"];
  assert.deepEqual(ix.preparar({ enviadas: [] }, todas), todas);
  assert.deepEqual(ix.preparar({ enviadas: todas.slice(0, 1) }, todas), todas.slice(1));
  assert.deepEqual(ix.preparar({ enviadas: todas }, todas), todas);
});

test("llave falsa no vale", () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), "ix-"));
  fs.writeFileSync(path.join(d, "0".repeat(32) + ".txt"), "otra cosa");
  assert.equal(ix.llave(d), null);
});

test("en seco no guarda nada", async () => {
  const antes = fs.existsSync(ix.ESTADO);
  assert.equal(await ix.main(["--seco", "--forzar"]), 0);
  assert.equal(fs.existsSync(ix.ESTADO), antes);
});
