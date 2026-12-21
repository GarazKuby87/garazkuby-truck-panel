// Garaż Kuby Truck Panel: cel nawigacji z zapisu gry (free roam, cel ustawiony na mapie w grze).
// Telemetria SCS nie podaje celu GPS, ale gra trzyma go w zapisie (economy.stored_gps_ahead_waypoints).
// Czytamy najnowszy zapis profilu: zaszyfrowany (ScsC), binarny (BSII) albo tekstowy (SiiNunit, g_save_format 2).
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import zlib from 'node:zlib';

// klucz AES zapisów SCS (publicznie znany, ten sam w ETS2 i ATS)
const KLUCZ = Buffer.from([
  0x2a, 0x5f, 0xcb, 0x17, 0x91, 0xd2, 0x2f, 0xb6, 0x02, 0x45, 0xb3, 0xd8, 0x36, 0x9e, 0xd0, 0xb2,
  0xc2, 0x73, 0x71, 0x56, 0x3f, 0xbf, 0x1f, 0x3c, 0x9e, 0xdf, 0x6b, 0x11, 0x82, 0x5a, 0x5d, 0x0a,
]);

export interface PunktGps { x: number; z: number }

/** Odszyfrowuje plik zapisu do BSII albo tekstu. */
export function odszyfruj(d: Buffer): Buffer {
  const sygn = d.toString('latin1', 0, 4);
  if (sygn !== 'ScsC') return d;
  const iv = d.subarray(36, 52);
  const dec = crypto.createDecipheriv('aes-256-cbc', KLUCZ, iv);
  dec.setAutoPadding(false);
  return zlib.inflateSync(Buffer.concat([dec.update(d.subarray(56)), dec.final()]));
}

// ---- binarny SII (BSII) ----
// Blok 0 = definicja struktury (id, nazwa, pola z typami), inny numer = jednostka danej struktury.
function czytajBsii(b: Buffer, chceTypy: Set<string>): any[] {
  let o = 8; // "BSII" + wersja (u32)
  const u8 = () => b[o++];
  const u32 = () => { const v = b.readUInt32LE(o); o += 4; return v; };
  const i32 = () => { const v = b.readInt32LE(o); o += 4; return v; };
  const u64 = () => { const v = b.readBigUInt64LE(o); o += 8; return v; };
  const f32 = () => { const v = b.readFloatLE(o); o += 4; return v; };
  const str = () => { const n = u32(); const s = b.toString('utf8', o, o + n); o += n; return s; };
  const znaki = '0123456789abcdefghijklmnopqrstuvwxyz_';
  const dekoduj = (v: bigint) => { let s = ''; while (v > 0n) { const c = Number(v % 38n); v /= 38n; if (c > 0) s += znaki[c - 1]; } return s; };
  const id = () => {
    const n = u8();
    if (n === 0xff) return '_nameless.' + u64().toString(16);
    const p: string[] = [];
    for (let i = 0; i < n; i++) p.push(dekoduj(u64()));
    return p.join('.') || 'null';
  };
  const arr = <T,>(f: () => T) => { const n = u32(); const a: T[] = []; for (let i = 0; i < n; i++) a.push(f()); return a; };
  const pomin = (n: number) => { o += n; return null; };
  const wart = (t: number): any => {
    switch (t) {
      case 0x01: return str();
      case 0x02: return arr(str);
      case 0x03: return dekoduj(u64());
      case 0x04: return arr(() => dekoduj(u64()));
      case 0x05: return f32();
      case 0x06: return arr(f32);
      case 0x07: return pomin(8);
      case 0x08: return arr(() => pomin(8));
      case 0x09: return [f32(), f32(), f32()];
      case 0x0a: return arr(() => [f32(), f32(), f32()]);
      case 0x11: return [i32(), i32(), i32()];
      case 0x12: return arr(() => [i32(), i32(), i32()]);
      case 0x17: return pomin(16);
      case 0x18: return arr(() => pomin(16));
      case 0x19: return pomin(32);
      case 0x1a: return arr(() => pomin(32));
      case 0x25: return i32();
      case 0x26: return arr(i32);
      case 0x27: case 0x2f: return u32();
      case 0x28: return arr(u32);
      case 0x29: case 0x2b: return pomin(2);
      case 0x2a: case 0x2c: return arr(() => pomin(2));
      case 0x31: case 0x33: return pomin(8);
      case 0x32: case 0x34: return arr(() => pomin(8));
      case 0x35: return !!u8();
      case 0x36: return arr(() => !!u8());
      case 0x37: return u32();
      case 0x39: case 0x3b: case 0x3d: return id();
      case 0x3a: case 0x3c: case 0x3e: return arr(id);
      default: throw new Error(`BSII: nieznany typ 0x${t.toString(16)} @${o}`);
    }
  };
  const typy: Record<number, { nazwa: string; pola: { t: number; n: string }[] }> = {};
  const wynik: any[] = [];
  while (o < b.length) {
    const blok = u32();
    if (blok === 0) {
      if (!u8()) continue;
      const sid = u32(), nazwa = str(), pola: { t: number; n: string }[] = [];
      for (;;) {
        const t = u32();
        if (t === 0) break;
        const n = str();
        if (t === 0x37) { const c = u32(); for (let i = 0; i < c; i++) { u32(); str(); } }
        pola.push({ t, n });
      }
      typy[sid] = { nazwa, pola };
    } else {
      const s = typy[blok];
      if (!s) throw new Error(`BSII: brak struktury ${blok} @${o}`);
      const r: any = { _typ: s.nazwa, _id: id() };
      for (const p of s.pola) r[p.n] = wart(p.t);
      if (chceTypy.has(s.nazwa)) wynik.push(r);
    }
  }
  return wynik;
}

// ---- tekstowy SII (g_save_format 2) ----
function czytajTekst(t: string, chceTypy: Set<string>): any[] {
  const wynik: any[] = [];
  const re = /^\s*([a-z_]+)\s*:\s*([^\s{]+)\s*\{([\s\S]*?)^\s*\}/gm;
  for (const m of t.matchAll(re)) {
    if (!chceTypy.has(m[1])) continue;
    const r: any = { _typ: m[1], _id: m[2] };
    for (const l of m[3].split('\n')) {
      const p = /^\s*([a-z_]+)(\[\d*\])?\s*:\s*(.*?)\s*$/.exec(l);
      if (!p) continue;
      let v: any = p[3];
      const wek = /^\(([^)]*)\)$/.exec(v);
      if (wek) v = wek[1].split(',').map(s => Number(s.trim()));
      if (p[2] !== undefined) { if (p[2] !== '[]') (r[p[1]] ??= []).push(v); } else r[p[1]] = v;
    }
    wynik.push(r);
  }
  return wynik;
}

/** Cel GPS z zapisu: ostatni punkt „przed ciężarówką”. null = nawigacja w grze nie ustawiona. */
export function celZZapisu(plik: string): PunktGps | null {
  const d = odszyfruj(fs.readFileSync(plik));
  const typy = new Set(['economy', 'gps_waypoint_storage']);
  const sygn = d.toString('latin1', 0, 4);
  const jedn = sygn === 'BSII' ? czytajBsii(d, typy) : czytajTekst(d.toString('utf8'), typy);
  const ek = jedn.find(j => j._typ === 'economy');
  const przed: string[] = ek?.stored_gps_ahead_waypoints ?? [];
  if (!przed.length) return null;
  const ostatni = przed[przed.length - 1];
  const wp = jedn.find(j => j._typ === 'gps_waypoint_storage' && j._id === ostatni);
  const p = wp?.nav_node_position;
  if (!Array.isArray(p) || p.length < 3) return null;
  // pozycja węzła zapisana w 1/256 metra (sprawdzone: 0,00 m od węzła grafu)
  return { x: p[0] / 256, z: p[2] / 256 };
}

// ---- gdzie leżą zapisy ----
let _steam: string | null | undefined;
function folderSteam(): string | null {
  if (_steam !== undefined) return _steam; // reg.exe raz, nie co 10 s
  _steam = null;
  try {
    const w = execFileSync('reg', ['query', 'HKCU\\Software\\Valve\\Steam', '/v', 'SteamPath'], { encoding: 'utf8', windowsHide: true });
    const m = /SteamPath\s+REG_SZ\s+(.+)/.exec(w);
    if (m) _steam = m[1].trim();
  } catch { /* brak Steama */ }
  return _steam;
}

let _dok: string[] | undefined;
function folderDokumenty(): string[] {
  if (_dok) return _dok;
  const wynik = [path.join(os.homedir(), 'Documents'), path.join(os.homedir(), 'OneDrive', 'Documents')];
  try {
    const w = execFileSync('reg', ['query', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\User Shell Folders', '/v', 'Personal'], { encoding: 'utf8', windowsHide: true });
    const m = /Personal\s+REG_EXPAND_SZ\s+(.+)/.exec(w);
    if (m) wynik.unshift(m[1].trim().replace(/%([^%]+)%/g, (_, k) => process.env[k] ?? ''));
  } catch { /* zostają domyślne */ }
  return (_dok = [...new Set(wynik)]);
}

function podfoldery(p: string): string[] {
  try { return fs.readdirSync(p, { withFileTypes: true }).filter(e => e.isDirectory()).map(e => path.join(p, e.name)); } catch { return []; }
}

/** Wszystkie foldery profili (lokalne, steam_profiles, Steam Cloud). */
export function folderyProfili(map: 'usa' | 'europe'): string[] {
  const gra = map === 'usa' ? 'American Truck Simulator' : 'Euro Truck Simulator 2';
  const appid = map === 'usa' ? '270880' : '227300';
  const wynik: string[] = [];
  for (const dok of folderDokumenty()) {
    wynik.push(...podfoldery(path.join(dok, gra, 'profiles')), ...podfoldery(path.join(dok, gra, 'steam_profiles')));
  }
  const steam = folderSteam();
  if (steam) for (const u of podfoldery(path.join(steam, 'userdata'))) wynik.push(...podfoldery(path.join(u, appid, 'remote', 'profiles')));
  return wynik;
}

/** Najnowszy game.sii ze wszystkich profili. */
export function najnowszyZapis(map: 'usa' | 'europe'): { plik: string; czas: number } | null {
  let naj: { plik: string; czas: number } | null = null;
  for (const prof of folderyProfili(map)) {
    for (const z of podfoldery(path.join(prof, 'save'))) {
      const plik = path.join(z, 'game.sii');
      try {
        const czas = fs.statSync(plik).mtimeMs;
        if (!naj || czas > naj.czas) naj = { plik, czas };
      } catch { /* pusty slot */ }
    }
  }
  return naj;
}

// uruchomione bezpośrednio: npx tsx gk-zapis.mts usa  -> pokazuje cel z najnowszego zapisu
if (process.argv[1]?.endsWith('gk-zapis.mts')) {
  const map = (process.argv[2] ?? 'usa') as 'usa' | 'europe';
  const z = najnowszyZapis(map);
  console.log('zapis:', z?.plik, z && new Date(z.czas).toLocaleString());
  const t0 = Date.now();
  if (z) console.log('cel:', celZZapisu(z.plik), `(${Date.now() - t0} ms)`);
}
