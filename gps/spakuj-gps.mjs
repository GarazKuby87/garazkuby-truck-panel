// Garaż Kuby Truck Panel – pakowanie narzędzi GPS do paczki (folder gps\ obok TruckPanel.exe).
//
// Wynik (folder podany w argumencie, domyślnie C:\Users\Simba\gps-ats-build\paczka-gps):
//   node.exe            przenośny Node (licencja MIT, licencje\node-LICENSE.txt)
//   parser.mjs          czyta pliki gry gracza (truckermudgeon/maps, GPL-3.0)
//   generator.mjs       tylko polecenia „map” i „graph” generatora truckermudgeon/maps
//   eksport.mjs         nasz lekki plik mapy dla telefonu
//   nawigator.mjs       nasz silnik trasy (na nawigatorze truckermudgeon/maps)
//   cityhash.node, gdeflate.node   dodatki natywne parsera (zbudowane z repo maps, VS Build Tools)
//
// Uruchomienie (z dowolnego miejsca):  node spakuj-gps.mjs [folder_wyjściowy]
// Wymaga: C:\Users\Simba\gps-ats-build\maps (repo + node_modules) i ...\node\node.exe.

import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const TU = path.dirname(fileURLToPath(import.meta.url));
const BUD = 'C:\\Users\\Simba\\gps-ats-build';
const MAPS = path.join(BUD, 'maps');
const WYJ = process.argv[2] ?? path.join(BUD, 'paczka-gps');
const GK = path.join(MAPS, 'packages', 'apis', 'navigation'); // tu leżą nasze pliki, żeby importy repo działały

fs.rmSync(WYJ, { recursive: true, force: true });
fs.mkdirSync(WYJ, { recursive: true });

// 1) nasze źródła -> do repo maps (kopie robocze; prawdziwe źródła są w panel-publiczny\gps)
fs.copyFileSync(path.join(TU, 'gk-nawigator.mts'), path.join(GK, 'gk-nawigator.mts'));
fs.copyFileSync(path.join(TU, 'gk-zapis.mts'), path.join(GK, 'gk-zapis.mts'));
// eksport: w repo ładuje projekcje po ścieżce, w paczce zwykły import (esbuild go wciągnie)
let eksport = fs.readFileSync(path.join(TU, 'eksport-mapy.mts'), 'utf8');
const dyn = /const proj = await import\(\s*pathToFileURL\(path\.resolve\('packages\/libs\/map\/projections\.ts'\)\)\.href\s*\);/;
if (!dyn.test(eksport)) throw new Error('eksport-mapy.mts: nie znalazłem importu projekcji');
eksport = eksport.replace(dyn, "import * as proj from '@truckermudgeon/map/projections';");
fs.writeFileSync(path.join(GK, 'gk-eksport.mts'), eksport);
// generator: tylko map + graph (reszta poleceń ciągnie zbędne zależności)
fs.writeFileSync(
  path.join(MAPS, 'packages', 'clis', 'generator', 'gk-generator.ts'),
  `import yargs from 'yargs';
import { hideBin } from 'yargs/helpers';
import * as graph from './commands/graph';
import * as map from './commands/map';
await yargs(hideBin(process.argv)).command(map).command(graph).demandCommand().parse();
`,
);

// 2) esbuild: ESM, jeden plik na narzędzie. Parser ładuje dodatki natywne przez require('bindings')
//    (szuka .node po folderach repo) – w źródle podmieniamy to na ładowanie z folderu obok pliku .mjs.
const baner = [
  "import { createRequire as __gkCR } from 'node:module';",
  "import { fileURLToPath as __gkFU } from 'node:url';",
  "import { dirname as __gkDN, join as __gkJN } from 'node:path';",
  'const require = __gkCR(import.meta.url);',
  'const __gkDir = __gkDN(__gkFU(import.meta.url));',
  "globalThis.__gkBindings = n => require(__gkJN(__gkDir, n + '.node'));",
].join(' ');
const bezBindings = {
  name: 'gk-bez-bindings',
  setup(b) {
    b.onLoad({ filter: /[\\/]parser[\\/].*\.ts$/ }, async a => {
      const src = await fs.promises.readFile(a.path, 'utf8');
      if (!src.includes("require('bindings')")) return undefined;
      return { contents: src.replaceAll("require('bindings')", 'globalThis.__gkBindings'), loader: 'ts' };
    });
    // generator szuka plików pomocniczych w ..\resources względem źródeł; w paczce leżą w resources\ obok .mjs
    b.onLoad({ filter: /[\\/]generator[\\/](geo-json[\\/]populated-places|commands[\\/]path-helpers)\.ts$/ }, async a => {
      const src = await fs.promises.readFile(a.path, 'utf8');
      const nowy = src.replace("'../resources'", "'resources'").replace("path.join(__dirname, '..', 'resources')", "path.join(__dirname, 'resources')");
      if (nowy === src) throw new Error(`nie podmieniłem ścieżki resources w ${a.path}`);
      return { contents: nowy, loader: 'ts' };
    });
  },
};
const wejscia = {
  parser: path.join(MAPS, 'packages', 'clis', 'parser', 'index.ts'),
  generator: path.join(MAPS, 'packages', 'clis', 'generator', 'gk-generator.ts'),
  eksport: path.join(GK, 'gk-eksport.mts'),
  nawigator: path.join(GK, 'gk-nawigator.mts'),
};
const esbuild = createRequire(path.join(MAPS, 'package.json'))('esbuild');
process.chdir(MAPS);
const pakiety = new Map(); // folder pakietu npm -> użyty w
for (const [nazwa, plik] of Object.entries(wejscia)) {
  console.log(`esbuild: ${nazwa}`);
  const w = await esbuild.build({
    entryPoints: [plik], bundle: true, platform: 'node', format: 'esm', target: 'node22',
    outfile: path.join(WYJ, nazwa + '.mjs'), banner: { js: baner }, plugins: [bezBindings],
    logLevel: 'warning', legalComments: 'eof', metafile: true, absWorkingDir: MAPS, // ścieżki w metafile względem MAPS
  });
  for (const wej of Object.keys(w.metafile.inputs)) {
    const m = /^(.*node_modules[\\/](?:@[^\\/]+[\\/])?[^\\/]+)[\\/]/.exec(wej);
    if (m) pakiety.set(path.resolve(MAPS, m[1]), (pakiety.get(path.resolve(MAPS, m[1])) ?? new Set()).add(nazwa));
  }
}

// licencje wszystkich bibliotek npm, które weszły do plików .mjs (do paczki: gps\LICENCJE-bibliotek.txt)
const PLIKI_LICENCJI = ['LICENSE', 'LICENSE.md', 'LICENSE.txt', 'LICENCE', 'license', 'license.md', 'LICENSE-MIT', 'COPYING'];
let licencje = 'Biblioteki npm spakowane w parser.mjs, generator.mjs, eksport.mjs, nawigator.mjs\n' +
  '(Third-party npm packages bundled into the .mjs files)\n\n' +
  'Kod truckermudgeon/maps (@truckermudgeon/*, parser, generator, nawigator): GPL-3.0, https://github.com/truckermudgeon/maps\n' +
  'Nasze pliki źródłowe: https://github.com/GarazKuby87/garazkuby-truck-panel (folder gps/)\n';
const bezLicencji = [];
for (const [dir, uzyte] of [...pakiety].sort((a, b) => a[0].localeCompare(b[0]))) {
  let pj = {};
  try { pj = JSON.parse(fs.readFileSync(path.join(dir, 'package.json'), 'utf8')); } catch (e) { console.log('package.json:', dir, String(e).slice(0, 120)); }
  const lic = typeof pj.license === 'string' ? pj.license : pj.license?.type ?? '?';
  const plik = PLIKI_LICENCJI.map(n => path.join(dir, n)).find(p => fs.existsSync(p));
  if (!plik) bezLicencji.push(`${pj.name} (${lic})`);
  licencje += `\n${'='.repeat(78)}\n${pj.name ?? path.basename(dir)} ${pj.version ?? ''} – ${lic} – w: ${[...uzyte].join(', ')}\n${'='.repeat(78)}\n`;
  licencje += plik ? fs.readFileSync(plik, 'utf8').trim() + '\n' : `(brak pliku licencji w pakiecie; licencja wg package.json: ${lic})\n`;
}
fs.writeFileSync(path.join(WYJ, 'LICENCJE-bibliotek.txt'), licencje);
console.log(`licencje: ${pakiety.size} bibliotek${bezLicencji.length ? `, bez pliku licencji: ${bezLicencji.join(', ')}` : ''}`);

// 3) pliki obok
for (const n of ['cityhash.node', 'gdeflate.node'])
  fs.copyFileSync(path.join(MAPS, 'packages', 'clis', 'parser', 'build', 'Release', n), path.join(WYJ, n));
fs.copyFileSync(path.join(BUD, 'node', 'node.exe'), path.join(WYJ, 'node.exe'));
fs.copyFileSync(path.join(BUD, 'node', 'LICENSE'), path.join(WYJ, 'LICENCJA-node.txt'));
// miasta świata (Natural Earth, domena publiczna) – generator map dopasowuje do nich miasta z gry
fs.mkdirSync(path.join(WYJ, 'resources'));
fs.copyFileSync(path.join(MAPS, 'packages', 'clis', 'generator', 'resources', 'ne_10m_populated_places_simple.geojson'),
  path.join(WYJ, 'resources', 'ne_10m_populated_places_simple.geojson'));

let suma = 0;
for (const f of fs.readdirSync(WYJ)) {
  if (fs.statSync(path.join(WYJ, f)).isDirectory()) continue;
  const r = fs.statSync(path.join(WYJ, f)).size;
  suma += r;
  console.log(`  ${f.padEnd(16)} ${(r / 1048576).toFixed(1)} MB`);
}
console.log(`gotowe: ${WYJ} (${(suma / 1048576).toFixed(0)} MB)`);
