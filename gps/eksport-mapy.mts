// Garaz Kuby Truck Panel – eksport mapy GPS (v0.2, wersja 1)
//
// Co robi: bierze ats.geojson / ets2.geojson z generatora truckermudgeon/maps
// (GPL-3.0) i robi z niego mały plik dla telefonu/tabletu:
//   - współrzędne z powrotem w układzie GRY (takim jak pos_x / pos_z z telemetrii),
//   - drogi uproszczone (Douglas-Peucker), zaokrąglone do 1 m,
//   - podział na kwadraty siatki, żeby telefon rysował tylko to, co wokół ciężarówki,
//   - miasta, firmy (cel zlecenia), stacje / parkingi / serwisy.
//
// Uruchomienie (z folderu maps, żeby znalazły się biblioteki):
//   npx tsx <ta_ścieżka>/eksport-mapy.ts <plik.geojson> <folder_parsera> <wyjście.json> [usa|europe]
//
// Danych mapy NIE publikujemy (to pochodna plików gry) – każdy gracz robi je u siebie.

import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [, , geoPath, parserDir, outPath, mapArg] = process.argv;
if (!geoPath || !parserDir || !outPath) {
  console.error('użycie: eksport-mapy.ts <plik.geojson> <folder_parsera> <wyjście.json> [usa|europe]');
  process.exit(1);
}
const map = (mapArg ?? 'usa') as 'usa' | 'europe';

// projekcje bierzemy z repo maps (folder roboczy = maps)
const proj = await import(
  pathToFileURL(path.resolve('packages/libs/map/projections.ts')).href
);
const doGry: (p: [number, number]) => [number, number] =
  map === 'usa' ? proj.fromWgs84ToAtsCoords : proj.fromWgs84ToEts2Coords;

const SIATKA = 4000; // bok kwadratu siatki w jednostkach gry
const TOLERANCJA = 2; // uproszczenie linii (jednostki gry)

type P = [number, number];

// Douglas-Peucker: wyrzuca punkty, które prawie leżą na prostej
function uprosc(pts: P[], tol: number): P[] {
  if (pts.length < 3) return pts;
  const keep = new Uint8Array(pts.length);
  keep[0] = keep[pts.length - 1] = 1;
  const stos: [number, number][] = [[0, pts.length - 1]];
  while (stos.length) {
    const [a, b] = stos.pop()!;
    const [ax, ay] = pts[a], [bx, by] = pts[b];
    const dx = bx - ax, dy = by - ay;
    const dl = Math.hypot(dx, dy) || 1;
    let max = -1, idx = -1;
    for (let i = a + 1; i < b; i++) {
      const d = Math.abs(dy * pts[i][0] - dx * pts[i][1] + bx * ay - by * ax) / dl;
      if (d > max) { max = d; idx = i; }
    }
    if (max > tol) { keep[idx] = 1; stos.push([a, idx], [idx, b]); }
  }
  return pts.filter((_, i) => keep[i]);
}

// Linia -> [typ, x0, y0, dx1, dy1, ...] (liczby całkowite, kolejne punkty jako różnice)
function spakuj(typ: number, pts: P[]): number[] {
  const out = [typ, Math.round(pts[0][0]), Math.round(pts[0][1])];
  let px = out[1], py = out[2];
  for (let i = 1; i < pts.length; i++) {
    const x = Math.round(pts[i][0]), y = Math.round(pts[i][1]);
    if (x === px && y === py) continue;
    out.push(x - px, y - py);
    px = x; py = y;
  }
  return out;
}

const kafle: Record<string, { d: number[][]; s: number[][]; o: number[][] }> = {};
function wrzuc(pts: P[], co: 'd' | 's' | 'o', paczka: number[]) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const [x, y] of pts) {
    x0 = Math.min(x0, x); x1 = Math.max(x1, x);
    y0 = Math.min(y0, y); y1 = Math.max(y1, y);
  }
  for (let cx = Math.floor(x0 / SIATKA); cx <= Math.floor(x1 / SIATKA); cx++)
    for (let cy = Math.floor(y0 / SIATKA); cy <= Math.floor(y1 / SIATKA); cy++) {
      const k = cx + ',' + cy;
      (kafle[k] ??= { d: [], s: [], o: [] })[co].push(paczka);
    }
}

const TYP_DROGI: Record<string, number> = { local: 0, divided: 1, freeway: 2, unknown: 0 };

console.log('czytam', geoPath);
const geo = JSON.parse(fs.readFileSync(geoPath, 'utf8'));
let nDrog = 0, nPkt = 0, nSkrz = 0, nObsz = 0;
const miasta: (string | number)[][] = [];
const promy: number[][] = [];

for (const f of geo.features) {
  const p = f.properties, g = f.geometry;
  if (p.type === 'road' && !p.hidden) {
    const pts = uprosc((g.coordinates as P[]).map(doGry), TOLERANCJA);
    if (pts.length < 2) continue;
    wrzuc(pts, 'd', spakuj(TYP_DROGI[p.roadType] ?? 0, pts));
    nDrog++; nPkt += pts.length;
  } else if (p.type === 'prefab') {
    // wypełnienie skrzyżowań / zjazdów / rond
    // (bez upraszczania: obrys jest zamknięty, pierwszy punkt = ostatni, i tak ma mało punktów)
    const ring = (g.coordinates[0] as P[]).map(doGry);
    if (ring.length < 3) continue;
    wrzuc(ring, 's', spakuj(p.color ?? 0, ring));
    nSkrz++;
  } else if (p.type === 'mapArea') {
    // place, parkingi, stacje, tereny firm (kolor 0 = jak droga, 1 jasny, 2 ciemny, 3 zieleń)
    const ring = (g.coordinates[0] as P[]).map(doGry);
    if (ring.length < 3) continue;
    wrzuc(ring, 'o', spakuj((p.color ?? 0) * 10 + (p.zIndex ?? 0), ring));
    nObsz++;
  } else if (p.type === 'city') {
    const [x, y] = doGry(g.coordinates);
    miasta.push([p.name, Math.round(x), Math.round(y), p.scaleRank ?? 5]);
  } else if (p.type === 'ferry') {
    promy.push(spakuj(9, (g.coordinates as P[]).map(doGry)));
  }
}

// Firmy i obiekty: prosto z danych parsera (już w układzie gry)
const prefix = map;
const czytaj = (n: string) =>
  JSON.parse(fs.readFileSync(path.join(parserDir, `${prefix}-${n}.json`), 'utf8'));

const firmy = czytaj('companies').map((c: any) => [
  c.token, c.cityToken, Math.round(c.x), Math.round(c.y),
]);
const companyDefs = czytaj('companyDefs');
const nazwyFirm: Record<string, string> = {};
for (const d of companyDefs) nazwyFirm[d.token] = d.name;
const miastaTok: Record<string, string> = {};
for (const c of czytaj('cities')) miastaTok[c.token] = c.name;

const IKONY: Record<string, string> = {
  gas_ico: 'F', parking_ico: 'P', service_ico: 'S', weigh_station_ico: 'W',
  garage_large_ico: 'G', dealer_ico: 'D', recruitment_ico: 'R', toll_ico: 'T', agri_check: 'A',
};
const obiekty: (string | number)[][] = [];
for (const p of czytaj('pois')) {
  if (!(p.type === 'facility' || p.type === 'road') || !IKONY[p.icon]) continue;
  const [t, x, y] = [IKONY[p.icon], Math.round(p.x), Math.round(p.y)];
  // jedna ikona na stację: kilka dystrybutorów / wjazdów obok siebie scalamy (35 m; 80 m zjadało sąsiednie parkingi)
  if (obiekty.some(o => o[0] === t && Math.hypot((o[1] as number) - x, (o[2] as number) - y) < 35)) continue;
  obiekty.push([t, x, y]);
}

const wersja = fs.readFileSync(path.join(parserDir, `${prefix}-version.txt`), 'utf8').trim();
const wynik = {
  format: 'gk-gps-1',
  mapa: map,
  wersja_gry: wersja,
  siatka: SIATKA,
  utworzono: new Date().toISOString(),
  kafle,
  miasta,
  miasta_tok: miastaTok,
  firmy,
  nazwy_firm: nazwyFirm,
  obiekty,
  promy,
};
fs.mkdirSync(path.dirname(outPath), { recursive: true });
fs.writeFileSync(outPath, JSON.stringify(wynik));
const mb = (fs.statSync(outPath).size / 1e6).toFixed(1);
console.log(`drogi ${nDrog} (punktów ${nPkt}), skrzyżowania ${nSkrz}, obszary ${nObsz}, kafli ${Object.keys(kafle).length}`);
console.log(`miasta ${miasta.length}, firmy ${firmy.length}, obiekty ${obiekty.length}`);
console.log(`zapisano ${outPath} (${mb} MB), gra ${wersja}`);
