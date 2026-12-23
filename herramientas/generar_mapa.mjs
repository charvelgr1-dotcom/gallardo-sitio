// Genera contenido/mapa-cobertura.json (Fase 3.7). Se corre a mano solo si cambia el mapa:
//   mkdir /tmp/geo && cd /tmp/geo && npm i us-atlas topojson-client d3-geo && node <repo>/herramientas/generar_mapa.mjs <repo>
// Condados: U.S. Census Bureau, cartographic boundary files 2017 (dominio público), por medio del paquete us-atlas.
// Puntos de las ciudades: GeoNames (CC BY 4.0). Son el centro aproximado de cada ciudad, nunca una dirección.
// La salida solo lleva posiciones ya proyectadas al dibujo (sin latitud ni longitud).
import { createRequire } from "module"; import fs from "fs"; import path from "path";
const req = createRequire(process.cwd() + "/"), geo = await import(req.resolve("d3-geo")), topo = await import(req.resolve("topojson-client"));
const T = JSON.parse(fs.readFileSync(req.resolve("us-atlas/counties-10m.json"))), F = topo.feature(T, T.objects.counties).features;
const ID = { "42029": "chester", "10003": "newcastle" }, VEC = ["42045", "42071", "24015", "42091", "42101", "34033", "34015", "10001", "42011", "24025", "24029", "34007", "42017"];
const de = (i) => F.find((f) => f.id === i), W = 640, H = 760;
const P = geo.geoMercator().fitExtent([[24, 24], [W - 24, H - 24]], { type: "FeatureCollection", features: Object.keys(ID).map(de) }).clipExtent([[-220, -220], [W + 220, H + 220]]);
const D = geo.geoPath(P).digits(1), xy = (c) => P(c).map((n) => Math.round(n * 10) / 10);
const estado = topo.mesh(T, T.objects.counties, (a, b) => a !== b && a.id.slice(0, 2) !== b.id.slice(0, 2) && [a, b].every((x) => [...Object.keys(ID), ...VEC].includes(x.id)));
fs.writeFileSync(path.join(process.argv[2], "contenido/mapa-cobertura.json"), JSON.stringify({
  _nota: "Generado por herramientas/generar_mapa.mjs. Posiciones del dibujo, no coordenadas. Condados: U.S. Census Bureau (dominio público). Ciudades: GeoNames (CC BY 4.0).",
  ancho: W, alto: H, condados: Object.fromEntries(Object.entries(ID).map(([i, n]) => [n, { d: D(de(i)), centro: D.centroid(de(i)).map(Math.round) }])),
  vecinos: VEC.map((i) => D(de(i))).filter(Boolean), estados: D(estado),
  ciudades: { "newark-de": xy([-75.74966, 39.68372]), "wilmington-de": xy([-75.54659, 39.74595]), "west-chester-pa": xy([-75.60804, 39.96097]),
    "oxford-pa": xy([-75.97883, 39.78539]), "west-grove-pa": xy([-75.82744, 39.82205]), "landenberg-pa": xy([-75.7716, 39.7765]), "kennett-square-pa": xy([-75.7116, 39.84678]), "chadds-ford-pa": xy([-75.59131, 39.87178]),
    "hockessin-de": xy([-75.6966, 39.78761]), "greenville-de": xy([-75.59826, 39.779]), "bear-de": xy([-75.65826, 39.62928]), "elsmere-de": xy([-75.59798, 39.73928]) },
}, null, 1));
