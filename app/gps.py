"""GPS w Truck Panelu: budowa mapy z plików gry gracza i silnik trasy.

Danych mapy nie ma w paczce (to pochodna plików gry SCS), więc każdy gracz buduje je u siebie
jednym przyciskiem na stronie startowej. Narzędzia leżą w folderze gps\\ obok TruckPanel.exe:
przenośny Node + spakowane skrypty (parser i generator truckermudgeon/maps, GPL-3.0, oraz nasze
eksport i nawigator).

Kroki budowy (ATS ok. 3 min, ETS2 ok. 4 min):
  1. parser   pliki gry -> dane (JSON, ok. 550 MB)
  2. mapa     dane -> drogi i skrzyżowania (geojson, tymczasowo)
  3. eksport  geojson -> lekki plik mapy dla telefonu (mapy\\mapa-<gra>.json, kilka MB)
  4. graf     dane -> graf dróg do liczenia trasy (ok. 90 MB)
Silnik trasy (nawigator.mjs, port 8766) startuje sam, gdy działa gra z gotowym grafem,
i gaśnie minutę po jej zamknięciu (trzyma ok. 1,3 GB RAM).
"""

import hashlib
import ctypes
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
from ctypes import wintypes
from pathlib import Path

BEZ_OKNA = 0x08000000  # CREATE_NO_WINDOW
FOLDER = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "GarazKubyTruckPanel"
MAPY = FOLDER / "mapy"
DANE = FOLDER / "gps"
MAPA_SCS = {"ats": "usa", "ets2": "europe"}
PORT_SILNIKA = 8766


# ---------------------------------------------------------------- procesy umierają razem z panelem
# Zamknięcie czarnego okna panelu nie zabija dzieci (node.exe) – silnik trasy trzymałby 1 GB RAM do restartu PC.
# Job Object z KILL_ON_JOB_CLOSE: Windows zabija wszystkie przypisane procesy, gdy panel się zamknie (też przy awarii).
class _LIMITY(ctypes.Structure):
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]


class _IO(ctypes.Structure):
    _fields_ = [(n, ctypes.c_uint64) for n in ("ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                                               "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]


class _LIMITY_ROZSZ(ctypes.Structure):
    _fields_ = [("BasicLimitInformation", _LIMITY), ("IoInfo", _IO), ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t)]


_k32 = ctypes.WinDLL("kernel32", use_last_error=True)
_k32.CreateJobObjectW.restype = wintypes.HANDLE
_k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
_k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
_JOB = None


def _do_joba(proc):
    """Przypina proces do Job Object panelu. Błąd = trudno, proces po prostu nie zginie z panelem."""
    global _JOB
    try:
        if _JOB is None:
            job = _k32.CreateJobObjectW(None, None)
            info = _LIMITY_ROZSZ()
            info.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            if not job or not _k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)):
                return
            _JOB = job  # uchwyt trzymamy do końca: zamknie go Windows przy wyjściu panelu
        _k32.AssignProcessToJobObject(_JOB, int(proc._handle))
    except (OSError, AttributeError, ValueError):
        pass


def folder_narzedzi():
    """gps\\ obok TruckPanel.exe; przy uruchomieniu ze źródeł: PANEL_GPS albo paczka robocza."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent / "gps"
    return Path(os.environ.get("PANEL_GPS") or r"C:\Users\Simba\gps-ats-build\paczka-gps")


def narzedzia_ok():
    f = folder_narzedzi()
    return all((f / n).is_file() for n in ("node.exe", "parser.mjs", "generator.mjs", "eksport.mjs", "nawigator.mjs"))


def _ustawienia():
    try:
        return json.loads((DANE / "ustawienia.json").read_text("utf-8"))
    except (OSError, ValueError):
        return {}


def _zapisz_ustawienia(u):
    DANE.mkdir(parents=True, exist_ok=True)
    (DANE / "ustawienia.json").write_text(json.dumps(u, ensure_ascii=False, indent=1), "utf-8")


def licz_trase():
    return _ustawienia().get("trasa", True)


def ustaw_licz_trase(wl):
    u = _ustawienia()
    u["trasa"] = bool(wl)
    _zapisz_ustawienia(u)
    if not wl:
        SILNIK.zatrzymaj()


def odcisk_gry(katalog):
    """Pliki .scs gry i DLC (nazwa, rozmiar, data). Zmiana = gra albo DLC się zaktualizowały."""
    h = hashlib.sha1()
    try:
        for p in sorted(Path(katalog).glob("*.scs")):
            s = p.stat()
            h.update(f"{p.name}|{s.st_size}|{int(s.st_mtime)}\n".encode())
    except OSError:
        return None
    return h.hexdigest()[:16]


def _info_budowy(gra):
    try:
        return json.loads((DANE / gra / "zbudowano.json").read_text("utf-8"))
    except (OSError, ValueError):
        return None


def stan(znajdz_gre):
    """Dla strony startowej: co jest zbudowane, czy aktualne, czy trwa budowa."""
    wynik = {"narzedzia": narzedzia_ok(), "trasa": licz_trase(), "budowa": BUDOWA.stan(), "silnik": SILNIK.stan(), "gry": {}}
    for gra, mapa in MAPA_SCS.items():
        katalog, _ = znajdz_gre(gra)
        info = _info_budowy(gra)
        ma_mape = (MAPY / f"mapa-{gra}.json").is_file()
        ma_graf = (DANE / gra / f"{mapa}-graph.json").is_file()
        nieaktualna = bool(info and katalog and info.get("odcisk") != odcisk_gry(katalog))
        wynik["gry"][gra] = {"gra_jest": bool(katalog), "mapa": ma_mape, "graf": ma_graf,
                             "kiedy": info.get("kiedy") if info else None, "nieaktualna": nieaktualna}
    return wynik


# ---------------------------------------------------------------- budowa mapy
KROKI = [  # (nazwa, waga w pasku postępu, typowy czas w s – do płynnego paska w trakcie kroku)
    ("parser", 62, 130), ("mapa", 12, 25), ("eksport", 6, 10), ("graf", 20, 40),
]


class Budowa:
    def __init__(self):
        self._lock = threading.Lock()
        self._s = {"trwa": False}
        self._proc = None
        self._anuluj = False

    def stan(self):
        with self._lock:
            s = dict(self._s)
        if s.get("trwa"):
            s["sekundy"] = int(time.time() - s["start"])
            _, waga, typowo = KROKI[s["krok"]]
            w_kroku = min(0.95, (time.time() - s.get("start_kroku", s["start"])) / typowo)
            s["procent"] = int(s["procent"] + waga * w_kroku)
        return s

    def zacznij(self, gra, katalog):
        with self._lock:
            if self._s.get("trwa"):
                return "budowa już trwa"
            if gra not in MAPA_SCS:
                return "nieznana gra"
            if not narzedzia_ok():
                return "brak folderu gps obok TruckPanel.exe (rozpakuj całą paczkę)"
            if not katalog:
                return "nie znalazłem gry na tym komputerze"
            wolne = shutil.disk_usage(FOLDER.anchor if FOLDER.exists() else Path.home().anchor).free
            if wolne < 2 * 1024 ** 3:
                return "za mało miejsca na dysku (potrzeba ok. 2 GB na czas budowy)"
            self._anuluj = False
            self._s = {"trwa": True, "gra": gra, "krok": 0, "kroki": len(KROKI), "nazwa": KROKI[0][0],
                       "procent": 0, "start": time.time(), "blad": None, "koniec": None}
        threading.Thread(target=self._buduj, args=(gra, Path(katalog)), daemon=True).start()
        return None

    def anuluj(self):
        self._anuluj = True
        p = self._proc
        if p and p.poll() is None:
            p.kill()

    def _ustaw(self, **k):
        with self._lock:
            self._s.update(k)

    def _uruchom(self, argumenty, log, pamiec_mb):
        f = folder_narzedzi()
        env = dict(os.environ, NODE_OPTIONS=f"--max-old-space-size={pamiec_mb}")
        if self._anuluj:  # „Anuluj” kliknięte między krokami
            raise InterruptedError("anulowano")
        log.write(f"\n> {' '.join(argumenty)}\n")
        log.flush()
        self._proc = subprocess.Popen([str(f / "node.exe"), *argumenty], cwd=str(f), env=env, stdout=log,
                                      stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=BEZ_OKNA)
        _do_joba(self._proc)
        kod = self._proc.wait()
        if self._anuluj:
            raise InterruptedError("anulowano")
        if kod != 0:
            raise RuntimeError(f"krok zakończył się błędem (kod {kod}), szczegóły w {log.name}")

    def _buduj(self, gra, katalog):
        mapa = MAPA_SCS[gra]
        cel = DANE / gra
        tmp = DANE / f"{gra}-budowa"
        geo = DANE / f"{gra}-geo"
        DANE.mkdir(parents=True, exist_ok=True)
        MAPY.mkdir(parents=True, exist_ok=True)
        log_plik = DANE / f"budowa-{gra}.log"
        gotowe = 0
        try:
            with open(log_plik, "w", encoding="utf-8", errors="replace") as log:
                log.write(f"Truck Panel – budowa mapy GPS {gra} {time.strftime('%Y-%m-%d %H:%M')}\ngra: {katalog}\n")
                shutil.rmtree(tmp, ignore_errors=True)
                shutil.rmtree(geo, ignore_errors=True)
                kroki = [
                    (["parser.mjs", "-i", str(katalog), "-o", str(tmp)], 8192),  # zmierzone: ETS2 4,5 GB RAM, 84 s
                    (["generator.mjs", "map", "-m", mapa, "-i", str(tmp), "-o", str(geo), "-t", "geojson"], 8192),
                    (["eksport.mjs", str(geo / f"{gra}.geojson"), str(tmp), str(MAPY / f"mapa-{gra}.json.nowa"), mapa], 8192),
                    (["generator.mjs", "graph", "-m", mapa, "-i", str(tmp), "-o", str(tmp)], 4096),  # zmierzone: Europa 1,2 GB, 7 s
                ]
                if not licz_trase():
                    kroki = kroki[:3]
                for i, (arg, mb) in enumerate(kroki):
                    self._ustaw(krok=i, nazwa=KROKI[i][0], procent=gotowe, start_kroku=time.time())
                    self._uruchom(arg, log, mb)
                    gotowe += KROKI[i][1]
                    self._ustaw(procent=gotowe)
                # podmiana na gotowe dopiero na końcu: przerwana budowa nie psuje starej mapy
                if gra == SILNIK.gra():
                    SILNIK.zatrzymaj()
                os.replace(MAPY / f"mapa-{gra}.json.nowa", MAPY / f"mapa-{gra}.json")
                shutil.rmtree(cel, ignore_errors=True)
                os.replace(tmp, cel)
                shutil.rmtree(geo, ignore_errors=True)
                shutil.rmtree(cel / "icons", ignore_errors=True)  # ikony parsera nie są potrzebne (14 MB)
                (cel / "zbudowano.json").write_text(json.dumps(
                    {"kiedy": time.strftime("%Y-%m-%d %H:%M"), "odcisk": odcisk_gry(katalog), "katalog": str(katalog)},
                    ensure_ascii=False), "utf-8")
            self._ustaw(trwa=False, procent=100, koniec="ok")
        except Exception as e:  # noqa: BLE001 – każdy błąd ma trafić na stronę startową, nie w próżnię
            shutil.rmtree(tmp, ignore_errors=True)
            shutil.rmtree(geo, ignore_errors=True)
            try:
                (MAPY / f"mapa-{gra}.json.nowa").unlink(missing_ok=True)
            except OSError:
                pass
            self._ustaw(trwa=False, koniec="anulowano" if isinstance(e, InterruptedError) else "blad", blad=str(e))
        finally:
            self._proc = None


BUDOWA = Budowa()


# ---------------------------------------------------------------- silnik trasy
class Silnik:
    def __init__(self):
        self._proc = None
        self._gra = None
        self._log = None
        self._bez_gry_od = None
        self._ostatni_start = -1e9
        self._wstrzymaj_do = -1e9

    def gra(self):
        return self._gra if self._proc and self._proc.poll() is None else None

    def stan(self):
        return {"dziala": self.gra() is not None, "gra": self.gra()}

    def zatrzymaj(self):
        p = self._proc
        if p and p.poll() is None:
            p.kill()
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                pass
        self._proc = None
        self._gra = None
        if self._log:
            self._log.close()
            self._log = None

    @staticmethod
    def _cudzy_silnik():
        """Coś już odpowiada na porcie 8766 (np. silnik odpalony ręcznie) – wtedy nie startujemy drugiego."""
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT_SILNIKA}/nawigacja", timeout=0.5):
                return True
        except (OSError, ValueError):
            return False

    def _start(self, gra):
        mapa = MAPA_SCS[gra]
        f = folder_narzedzi()
        self._log = open(DANE / "silnik-trasy.log", "a", encoding="utf-8", errors="replace")
        self._log.write(f"\n=== start {time.strftime('%Y-%m-%d %H:%M:%S')} {gra} ===\n")
        self._log.flush()
        env = dict(os.environ, NODE_OPTIONS="--max-old-space-size=4096")
        self._proc = subprocess.Popen([str(f / "node.exe"), "nawigator.mjs", str(DANE / gra), mapa], cwd=str(f), env=env,
                                      stdout=self._log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                      creationflags=BEZ_OKNA)
        _do_joba(self._proc)
        self._gra = gra

    def pilnuj(self, dzialajaca_gra):
        """Co kilka sekund: gra działa i ma graf -> silnik dla niej; gry nie ma od minuty -> gasimy."""
        while True:
            try:
                gra = dzialajaca_gra()
                if gra in MAPA_SCS and licz_trase() and narzedzia_ok() and not BUDOWA.stan().get("trwa") \
                        and (DANE / gra / f"{MAPA_SCS[gra]}-graph.json").is_file():
                    self._bez_gry_od = None
                    if self._proc and self._proc.poll() is not None:  # silnik sam padł
                        if time.monotonic() - self._ostatni_start < 60:  # zaraz po starcie (np. za mało RAM): odczekaj 2 min
                            self._wstrzymaj_do = time.monotonic() + 120
                        self.zatrzymaj()
                    if self.gra() != gra:
                        if self._proc:
                            self.zatrzymaj()  # inna gra: od nowa
                        if time.monotonic() > self._wstrzymaj_do and not self._cudzy_silnik():
                            self._ostatni_start = time.monotonic()
                            self._start(gra)
                elif self._proc:
                    if gra in MAPA_SCS and gra != self._gra:
                        self.zatrzymaj()  # przesiadka na grę bez grafu: silnik starej gry niepotrzebny
                    else:
                        self._bez_gry_od = self._bez_gry_od or time.monotonic()
                        if not licz_trase() or (gra not in MAPA_SCS and time.monotonic() - self._bez_gry_od > 60):
                            self.zatrzymaj()
            except Exception as e:  # noqa: BLE001 – pętla pilnująca nie może umrzeć
                print("silnik trasy:", e)
            time.sleep(5)


SILNIK = Silnik()


def uruchom(dzialajaca_gra):
    threading.Thread(target=SILNIK.pilnuj, args=(dzialajaca_gra,), daemon=True).start()
