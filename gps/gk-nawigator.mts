// Garaż Kuby Truck Panel: silnik nawigacji (v0.3, wersja robocza 14.12.2026).
// Korzysta z nawigatora truckermudgeon/maps (GPL-3.0): graf dróg z plików gry gracza,
// trasa do firmy ze zlecenia albo do celu ustawionego w grze (z zapisu, gk-zapis.mts), śledzenie postępu, przeliczanie po zjechaniu, lista manewrów.
// Telemetrię bierze z naszego serwera (http://127.0.0.1:8765/telemetria),
// wynik wystawia na http://127.0.0.1:8766/nawigacja (serwer panelu przekazuje go tabletowi jako /nawigacja).
//
// Uruchomienie: npx tsx gk-nawigator.mts <folder_danych_parsera_z_grafem> <usa|europe>
import polyline from '@mapbox/polyline';
import { fromDir } from '@truckermudgeon/io';
import { AtsSelectableDlcs, Ets2SelectableDlcs, toAtsDlcGuards, toEts2DlcGuards } from '@truckermudgeon/map/constants';
import { fromWgs84ToAtsCoords, fromWgs84ToEts2Coords } from '@truckermudgeon/map/projections';
import { findRouteFromKey, type Context } from '@truckermudgeon/map/routing';
import { EventEmitter } from 'events';
import http from 'node:http';
import { detectRouteEvents } from './domain/actor/detect-route-events';
import { generateRoutes, type RoutingService, type RouteWithLookup } from './domain/actor/generate-routes';
import { readGraphAndMapData } from './infra/lookups/graph-and-map';
import path from 'node:path';
import { celZZapisu, najnowszyZapis } from './gk-zapis.mts';

const [dir, map] = process.argv.slice(2) as [string, 'usa' | 'europe'];
if (!dir || (map !== 'usa' && map !== 'europe')) {
  console.error('użycie: gk-nawigator.mts <folder> <usa|europe>');
  process.exit(1);
}
const PANEL = process.env.PANEL_URL ?? 'http://127.0.0.1:8765';
const PORT = Number(process.env.NAWI_PORT ?? 8766);

const t0 = Date.now();
const gm = readGraphAndMapData(fromDir(dir), map);
console.log(`dane wczytane w ${((Date.now() - t0) / 1000).toFixed(0)} s`);
const doGry = map === 'usa' ? fromWgs84ToAtsCoords : fromWgs84ToEts2Coords;
const kontekst: Context = {
  nodeLUT: gm.tsMapData.nodes,
  graph: gm.graphData.graph,
  enabledDlcGuards: map === 'usa' ? toAtsDlcGuards(AtsSelectableDlcs) : toEts2DlcGuards(Ets2SelectableDlcs),
  map,
};
const routing: RoutingService = { findRouteFromKey: async key => findRouteFromKey(key, kontekst) };
const zdarzenia = {
  publish(e: any) {
    if (e.type !== 'info') console.log('zdarzenie', e.type, e.where ?? e.message ?? '');
  },
};
const firmy = new Map<string, any>();
for (const c of gm.tsMapData.companies.values()) firmy.set(`${c.token}.${c.cityToken}`, c);

const emiter = new EventEmitter() as any;
const trasa = detectRouteEvents({
  telemetryEventEmitter: emiter,
  getGraphAndMapData: () => gm as any,
  routing,
  domainEventSink: zdarzenia as any,
});
// stdout nawigatora jest bardzo gadatliwy (progress/advance), wyciszamy go poza naszymi komunikatami
const log = console.log.bind(console);
console.log = () => {};

let celKlucz: string | undefined;
let liczeTrase = false;
let ostatniaProba = 0;
let ostatniaTelemetria: any;
let blad = '';

// ---- cel z zapisu gry (free roam: cel ustawiony na mapie w grze) ----
// Najnowszy zapis sprawdzamy co 10 s; czytamy go tylko, gdy się zmienił (autozapis co ~5 min, F6, wyjście z gry).
const wezlyGrafu: { uid: bigint; x: number; z: number }[] = [];
for (const uid of (gm.graphData.graph as Map<bigint, unknown>).keys()) {
  const w: any = gm.tsMapData.nodes.get(uid);
  if (w) wezlyGrafu.push({ uid, x: w.x, z: w.y });
}
const miasta = [...(gm.tsMapData as any).cities.values()] as { name: string; x: number; y: number }[];
function najblizszyWezel(x: number, z: number) {
  let naj = wezlyGrafu[0], nd = Infinity;
  for (const w of wezlyGrafu) {
    const d = (w.x - x) ** 2 + (w.z - z) ** 2;
    if (d < nd) { nd = d; naj = w; }
  }
  return naj;
}
function najblizszeMiasto(x: number, z: number) {
  let naj = '', nd = Infinity;
  for (const m of miasta) {
    const d = Math.hypot(m.x - x, m.y - z);
    if (d < nd) { nd = d; naj = m.name; }
  }
  return naj;
}
let celZapis: { uid: bigint; x: number; z: number; miasto: string } | null = null;
let czasZapisu = 0;
let ostatnieZlecenie: string | undefined;
let dojechanyDo: bigint | null = null; // cel z zapisu, do którego już dojechaliśmy (nie wracamy do niego do następnego zapisu)
function sprawdzZapis() {
  try {
    const z = najnowszyZapis(map);
    if (z && z.czas !== czasZapisu) {
      czasZapisu = z.czas;
      const p = celZZapisu(z.plik);
      const stary = celZapis?.uid;
      if (p) {
        const w = najblizszyWezel(p.x, p.z);
        celZapis = { uid: w.uid, x: w.x, z: w.z, miasto: najblizszeMiasto(w.x, w.z) };
      } else celZapis = null;
      if (celZapis?.uid !== stary) {
        dojechanyDo = null;
        log(`cel z zapisu gry (${path.basename(path.dirname(z.plik))}): ${celZapis ? 'okolice ' + celZapis.miasto : 'brak'}`);
      }
    }
  } catch (e) {
    log('nie umiem przeczytać zapisu gry:', String(e));
  }
  setTimeout(sprawdzZapis, 10000);
}

// geometria trasy w układzie gry, liczona raz na trasę: kroki -> lista punktów [x, z]
let geoDla: RouteWithLookup | undefined;
let geoKroki: { pts: [number, number][]; man: any; dyst: number }[] = [];
function geometria(r: RouteWithLookup) {
  if (geoDla === r) return geoKroki;
  geoDla = r;
  geoKroki = [];
  for (const seg of r.segments)
    for (const k of seg.steps) {
      const pts = (polyline.decode(k.geometry) as [number, number][]).map(([lon, lat]) => {
        const [x, y] = doGry([lon, lat]);
        return [Math.round(x * 10) / 10, Math.round(y * 10) / 10] as [number, number];
      });
      geoKroki.push({ pts, man: k.maneuver, dyst: k.distanceMeters });
    }
  return geoKroki;
}

// rzut punktu na łamaną: ile metrów zostało do końca łamanej
function zostalo(pts: [number, number][], x: number, z: number) {
  if (pts.length < 2) return { m: 0, odl: Infinity, i: 0 };
  let best = { odl: Infinity, i: 0, t: 0 };
  for (let i = 0; i < pts.length - 1; i++) {
    const [ax, az] = pts[i], [bx, bz] = pts[i + 1];
    const dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz || 1;
    const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2));
    const odl = Math.hypot(ax + dx * t - x, az + dz * t - z);
    if (odl < best.odl) best = { odl, i, t };
  }
  const dl = (i: number) => Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
  let m = dl(best.i) * (1 - best.t);
  for (let i = best.i + 1; i < pts.length - 1; i++) m += dl(i);
  return { m, odl: best.odl, i: best.i };
}

const manewr = (m: any) =>
  m && {
    kierunek: m.direction,
    zjazd: m.roundaboutExitNumber,
    tekst: m.banner?.text ?? '',
    ikona: m.banner?.icon ?? '',
    potem: m.thenHint?.direction,
    pasy: m.laneHint ?? null,
  };

function stan() {
  const r = trasa.readActiveRoute(), idx = trasa.readRouteIndex(), t = ostatniaTelemetria;
  const celGra = celKlucz?.startsWith("gps:") && celZapis ? { x: celZapis.x, z: celZapis.z, miasto: celZapis.miasto } : null;
  if (!r || !idx || !t) return { trasa: null, cel: celKlucz ?? null, cel_gra: celGra, licze: liczeTrase, blad };
  const kroki = geometria(r);
  let plaski = 0;
  for (let s = 0; s < idx.segmentIndex; s++) plaski += r.segments[s].steps.length;
  plaski += idx.stepIndex;
  const x = t.truck.position.X, z = t.truck.position.Z;
  const teraz = kroki[plaski];
  const zost = teraz ? zostalo(teraz.pts, x, z) : { m: 0, odl: 0, i: 0 };
  const nast = kroki[plaski + 1];
  let doCelu = zost.m;
  for (let i = plaski + 1; i < kroki.length; i++) doCelu += kroki[i].dyst;
  // linia do narysowania: od ciężarówki do końca (przerzedzona przy długich trasach)
  const linia: number[] = [];
  if (teraz) for (const p of teraz.pts.slice(zost.i + 1)) linia.push(p[0], p[1]);
  for (let i = plaski + 1; i < kroki.length; i++) for (const p of kroki[i].pts) linia.push(p[0], p[1]);
  return {
    id: r.id,
    cel: celKlucz,
    cel_gra: celGra,
    trasa: linia,
    manewr: nast ? { ...manewr(nast.man), za_m: Math.round(zost.m) } : null,
    potem: kroki[plaski + 2] && nast ? { ...manewr(kroki[plaski + 2].man), za_m: Math.round(zost.m + nast.dyst) } : null,
    do_celu_m: Math.round(doCelu),
    krok: plaski,
    krokow: kroki.length,
  };
}

async function liczTrase(t: any, klucz: string) {
  // klucz "gps:<węzeł>" = cel z zapisu gry, inaczej firma ze zlecenia "firma.miasto"
  const firma = klucz.startsWith("gps:") ? { nodeUid: BigInt(klucz.slice(4)) } : firmy.get(klucz);
  if (!firma) {
    blad = `nie znam firmy ${klucz} (mod?)`;
    log(blad);
    trasa.setActiveRoute(undefined);
    return;
  }
  liczeTrase = true;
  const start = Date.now();
  try {
    const trasy = await generateRoutes(firma.nodeUid, ['fastest'], {
      graphAndMapData: gm as any, routing, truck: t.truck, domainEventSink: zdarzenia as any,
    });
    if (celKlucz !== klucz) return; // w międzyczasie zmieniło się zlecenie
    trasa.setActiveRoute(trasy[0]);
    blad = trasy[0] ? '' : 'nie znalazłem trasy';
    log(`trasa do ${klucz}: ${trasy[0] ? (trasy[0].distanceMeters / 1000).toFixed(1) + ' km' : 'BRAK'} w ${Date.now() - start} ms`);
  } catch (e) {
    blad = String(e);
    log('błąd trasy', e);
  } finally {
    liczeTrase = false;
  }
}

async function petla() {
  try {
    const d = (await (await fetch(`${PANEL}/telemetria`, { signal: AbortSignal.timeout(2000) })).json()).ets2?.info;
    if (d && d.poz) {
      const [x, z, kurs, y] = d.poz;
      const t = {
        game: { paused: !!d.pauza, game: { name: map === 'usa' ? 'ats' : 'eut2' }, scale: d.skala_czasu ?? 19 },
        truck: {
          position: { X: x, Y: y ?? 0, Z: z },
          orientation: { heading: kurs, pitch: 0, roll: 0 },
          speed: { value: (d.kmh ?? 0) / 3.6, kph: d.kmh ?? 0, mph: (d.kmh ?? 0) / 1.609 },
        },
        navigation: { speedLimit: { kph: 0, mph: 0 } },
      };
      ostatniaTelemetria = t;
      emiter.emit('telemetry', t);
      // zlecenie ma pierwszeństwo; bez zlecenia cel ustawiony na mapie w grze (z zapisu)
      if (celZapis && dojechanyDo !== celZapis.uid && Math.hypot(x - celZapis.x, z - celZapis.z) < 60) {
        dojechanyDo = celZapis.uid;
        log(`dojechane do celu z gry (okolice ${celZapis.miasto})`);
      }
      const zlecenie = d.cel_firma_id && d.cel_miasto_id ? `${d.cel_firma_id}.${d.cel_miasto_id}` : undefined;
      // koniec zlecenia: autozapis z czasu zlecenia trzyma w GPS jego cel, nie prowadzimy tam znowu
      if (ostatnieZlecenie && !zlecenie && celZapis) dojechanyDo = celZapis.uid;
      ostatnieZlecenie = zlecenie;
      const klucz = zlecenie ? zlecenie
        : celZapis && dojechanyDo !== celZapis.uid ? `gps:${celZapis.uid}` : undefined;
      // pozycja 0,0 = gra się jeszcze wczytuje: nie liczymy trasy z „nigdzie”
      const pozycjaOk = Math.abs(x) > 1 || Math.abs(z) > 1;
      if (klucz !== celKlucz) {
        log(`cel: ${celKlucz ?? '-'} -> ${klucz ?? '-'}`);
        celKlucz = klucz;
        ostatniaProba = 0;
        trasa.setActiveRoute(undefined); // stara trasa precz, nowa policzy się niżej
        blad = "";
      }
      // zlecenie jest, trasy nie ma (np. zlecenie wczytane razem z grą, zanim była pozycja) -> ponów co 10 s
      if (klucz && pozycjaOk && !liczeTrase && !blad.startsWith("nie znam firmy") && !trasa.readActiveRoute() && Date.now() - ostatniaProba > 10000) {
        ostatniaProba = Date.now();
        liczTrase(t, klucz);
      }
    }
  } catch {
    /* gra albo panel nie działa: czekamy */
  }
  setTimeout(petla, 400);
}

http
  .createServer((req, res) => {
    if (req.url?.startsWith('/nawigacja')) {
      let wynik;
      try { wynik = stan(); } catch (e) { wynik = { trasa: null, blad: String(e) }; }
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      return res.end(JSON.stringify(wynik));
    }
    if (req.url?.startsWith('/przelicz')) { // ręczne przeliczenie trasy
      if (ostatniaTelemetria && celKlucz) liczTrase(ostatniaTelemetria, celKlucz);
      res.writeHead(200); return res.end('ok');
    }
    res.writeHead(404); res.end();
  })
  .listen(PORT, '127.0.0.1', () => log(`nawigacja gotowa: http://127.0.0.1:${PORT}/nawigacja (${map})`));
sprawdzZapis();
petla();
