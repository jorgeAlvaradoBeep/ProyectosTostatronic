// Rasteriza los SVG de docs/ a PNG (2x, fondo opaco).
// Desarrollado por Tostatronic - Ing. Jorge Alvarado
//
// Necesita @resvg/resvg-js. Instalalo FUERA del repo, p. ej.:
//   mkdir C:\tmp\rast && cd C:\tmp\rast && npm i @resvg/resvg-js@2.6.2
// y corre:
//   set RESVG_DIR=C:\tmp\rast      (PowerShell: $env:RESVG_DIR="C:\tmp\rast")
//   node rasterizar.mjs                         -> todos los conexion-*.svg
//   node rasterizar.mjs conexion-esp32.svg      -> solo ese
import { createRequire } from "node:module";
import { readFileSync, writeFileSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const aqui = dirname(fileURLToPath(import.meta.url));
const docs = join(aqui, "..");
const base = process.env.RESVG_DIR ? join(process.env.RESVG_DIR, "x.js") : import.meta.url;
const { Resvg } = createRequire(base)("@resvg/resvg-js");

const archivos = process.argv.slice(2).length
  ? process.argv.slice(2)
  : readdirSync(docs).filter((f) => /^conexion-.*\.svg$/.test(f));

for (const f of archivos) {
  const svg = readFileSync(join(docs, f), "utf8");
  const ancho = Number(/width="(\d+)"/.exec(svg)[1]);
  const r = new Resvg(svg, {
    fitTo: { mode: "width", value: ancho * 2 },
    background: "#FBFBF9",
    font: { loadSystemFonts: true, defaultFontFamily: "Segoe UI" },
  });
  const png = r.render().asPng();
  const salida = join(docs, f.replace(/\.svg$/, ".png"));
  writeFileSync(salida, png);
  console.log(salida, png.length, "bytes");
}
