"""Garaż Kuby Truck Panel: telefon jako panel do ETS2 i ATS.

Serwer w sieci domowej. Pokazuje telemetrię z wtyczki SCS, a stuknięcia w telefon
zamienia na klawisze w grze (SendInput, tylko gdy gra jest na pierwszym planie).
Start: python serwer.py albo TruckPanel.exe. Sam Python; pakiet winrt (opcjonalny) daje tytuł i okładkę muzyki.
"""
import base64
import ctypes
import gzip
import hmac
import ipaddress
import json
import math
import os
import secrets
import shutil
import socket
import struct
import urllib.request
import subprocess
import sys
import threading
import time
import webbrowser
import winreg
from ctypes import wintypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import gps
from media import Media

WERSJA = "0.9.0"
PORT = int(os.environ.get("PANEL_PORT", "8765"))
# w paczce .exe (PyInstaller) pliki leżą w katalogu tymczasowym _MEIPASS
KATALOG = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
WWW = KATALOG / "www"
WTYCZKA = KATALOG / "wtyczka" / "scs-telemetry.dll"
CZAS_STUKNIECIA = 0.06  # gry czytają klawiaturę co klatkę, za krótkie wciśnięcie potrafią przegapić
GRY = {"eurotrucks2.exe": "ets2", "amtrucks.exe": "ats"}
NAZWY_GIER = {"ets2": "Euro Truck Simulator 2", "ats": "American Truck Simulator"}

# Kody skanowania (zestaw 1). Rozszerzone (z prefiksem E0) mają flagę True.
KLAWISZE = {
    **{c: (k, False) for c, k in zip("1234567890", range(0x02, 0x0C))},
    "q": (0x10, False), "w": (0x11, False), "e": (0x12, False), "r": (0x13, False), "t": (0x14, False),
    "y": (0x15, False), "u": (0x16, False), "i": (0x17, False), "o": (0x18, False), "p": (0x19, False),
    "minus": (0x0C, False), "lbracket": (0x1A, False), "rbracket": (0x1B, False), "backslash": (0x2B, False),
    "a": (0x1E, False), "s": (0x1F, False), "d": (0x20, False), "f": (0x21, False), "g": (0x22, False),
    "h": (0x23, False), "j": (0x24, False), "k": (0x25, False), "l": (0x26, False),
    "semicolon": (0x27, False), "apostrophe": (0x28, False),
    "z": (0x2C, False), "x": (0x2D, False), "c": (0x2E, False), "v": (0x2F, False), "b": (0x30, False),
    "n": (0x31, False), "m": (0x32, False), "comma": (0x33, False), "period": (0x34, False), "slash": (0x35, False),
    "space": (0x39, False), "enter": (0x1C, False), "esc": (0x01, False), "tab": (0x0F, False), "backspace": (0x0E, False),
    "shift": (0x2A, False), "ctrl": (0x1D, False), "alt": (0x38, False),
    **{f"f{n}": (0x3A + n, False) for n in range(1, 11)}, "f11": (0x57, False), "f12": (0x58, False),
    # F13-F15: nie ma ich na zwykłej klawiaturze, więc nic z nimi nie koliduje (gra je rozpoznaje).
    # Autobusy: drzwi F13, światło wnętrza F14; F15 wolny dla własnych przycisków.
    "f13": (0x64, False), "f14": (0x65, False), "f15": (0x66, False),
    # Scroll Lock: centrowanie head trackingu (opentrack / TrackIR / KinectHead), przycisk przy joysticku
    "scrolllock": (0x46, False),
    "insert": (0x52, True), "delete": (0x53, True), "home": (0x47, True), "end": (0x4F, True),
    "pageup": (0x49, True), "pagedown": (0x51, True),
    "up": (0x48, True), "down": (0x50, True), "left": (0x4B, True), "right": (0x4D, True),
    # klawiatura numeryczna (bez rozszerzenia). Zawieszenie i szyby z koła zębatego: Num 0-3, Num +, F1.
    # Nie używamy Home (menu ReShade), Delete (okno SPF/MotionCab), Num - (zoom MotionCab), Num , (bez NumLocka = Delete).
    "num0": (0x52, False), "num1": (0x4F, False), "num2": (0x50, False), "num3": (0x51, False),
    "numperiod": (0x53, False), "numplus": (0x4E, False), "numminus": (0x4A, False),
    # reszta numerycznej i znaki: dla własnych przycisków (dowolny klawisz z listy)
    "num4": (0x4B, False), "num5": (0x4C, False), "num6": (0x4D, False), "num7": (0x47, False), "num8": (0x48, False),
    "num9": (0x49, False), "nummult": (0x37, False), "numdiv": (0x35, True), "numenter": (0x1C, True),
    "equals": (0x0D, False), "grave": (0x29, False),
}
MODYFIKATORY = ("ctrl", "shift", "alt")
MAKS_KLAWISZY_WLASNYCH = 3


def wlasne_klawisze(lista):
    """Własny przycisk z telefonu: najwyżej 3 klawisze z listy, modyfikatory na początku. Inaczej None."""
    if not isinstance(lista, list) or not 1 <= len(lista) <= MAKS_KLAWISZY_WLASNYCH:
        return None
    if any(not isinstance(k, str) or k not in KLAWISZE for k in lista) or len(set(lista)) != len(lista):
        return None
    if lista[-1] in MODYFIKATORY or any(k not in MODYFIKATORY for k in lista[:-1]):
        return None
    if "alt" in lista and lista[-1] in ("f4", "tab", "esc", "space") or lista[-1] == "esc" and "ctrl" in lista:
        return None  # skróty Windows (zamknij okno, przełącz okno, menu okna, Start), nie dla gry
    return lista

# --- SendInput -------------------------------------------------------------
KEYEVENTF_EXTENDEDKEY, KEYEVENTF_KEYUP, KEYEVENTF_SCANCODE = 0x1, 0x2, 0x8
ULONG_PTR = ctypes.c_size_t


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]


class MOUSEINPUT(ctypes.Structure):  # tylko po to, żeby unia miała właściwy rozmiar
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]


class INPUT(ctypes.Structure):
    class _U(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]
    _anonymous_ = ("u",)
    _fields_ = [("type", wintypes.DWORD), ("u", _U)]


class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                ("th32DefaultHeapID", ULONG_PTR), ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", wintypes.LONG), ("dwFlags", wintypes.DWORD),
                ("szExeFile", wintypes.WCHAR * 260)]


# Typy argumentów podane wprost, bo na 64 bitach ctypes domyślnie obcina uchwyty do int.
user32 = ctypes.WinDLL("user32", use_last_error=True)
user32.SendInput.argtypes = (wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int)
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.OpenFileMappingW.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR)
kernel32.OpenFileMappingW.restype = wintypes.HANDLE
kernel32.MapViewOfFile.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_size_t)
kernel32.MapViewOfFile.restype = ctypes.c_void_p
kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
kernel32.Process32FirstW.argtypes = (wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32W))
kernel32.Process32NextW.argtypes = (wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32W))
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
kernel32.QueryFullProcessImageNameW.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                                ctypes.POINTER(wintypes.DWORD))
kernel32.CreateMutexW.restype = wintypes.HANDLE
BEZ_OKNA = 0x08000000  # CREATE_NO_WINDOW: PowerShell, netsh i adb bez migającej konsoli


# Klawisze multimedialne Windows (kody VK, nie skanowania). Działają globalnie,
# więc wyjątkowo nie wymagają gry na pierwszym planie.
VK_MEDIA = {"nastepny": 0xB0, "poprzedni": 0xB1, "play": 0xB3, "wycisz": 0xAD, "ciszej": 0xAE, "glosniej": 0xAF}


def klawisz_multimedialny(nazwa):
    zdarzenia = (INPUT * 2)()
    for i, flaga in enumerate((0, KEYEVENTF_KEYUP)):
        zdarzenia[i].type = 1
        zdarzenia[i].ki = KEYBDINPUT(VK_MEDIA[nazwa], 0, KEYEVENTF_EXTENDEDKEY | flaga, 0, 0)
    user32.SendInput(2, zdarzenia, ctypes.sizeof(INPUT))


def wyslij(nazwy, wcisniety):
    """Puszczamy w odwrotnej kolejności: najpierw litera, potem ctrl."""
    kolejne = nazwy if wcisniety else list(reversed(nazwy))
    zdarzenia = (INPUT * len(kolejne))()
    for i, nazwa in enumerate(kolejne):
        kod, rozszerzony = KLAWISZE[nazwa]
        flagi = KEYEVENTF_SCANCODE | (0 if wcisniety else KEYEVENTF_KEYUP) | (KEYEVENTF_EXTENDEDKEY if rozszerzony else 0)
        zdarzenia[i].type = 1  # INPUT_KEYBOARD
        zdarzenia[i].ki = KEYBDINPUT(0, kod, flagi, 0, 0)
    user32.SendInput(len(kolejne), zdarzenia, ctypes.sizeof(INPUT))


# --- Profile ---------------------------------------------------------------
_akcje = {"czas": None, "mapa": {}}


def akcje():
    """Akcje z profile.json, wczytywane od nowa tylko po zmianie pliku (edycja bez restartu)."""
    czas = (WWW / "profile.json").stat().st_mtime
    if czas != _akcje["czas"]:
        _akcje["mapa"], _akcje["czas"] = wczytaj_akcje(), czas
    return _akcje["mapa"]


def wczytaj_akcje():
    """'profil/id' -> lista klawiszy. Telefon wysyła tylko id, więc nie wpisze nim dowolnego tekstu."""
    profile = json.loads((WWW / "profile.json").read_text(encoding="utf-8"))
    akcje = {}
    for nazwa_profilu, profil in profile.items():
        if nazwa_profilu.startswith("_"):
            continue
        # radio w grze z panelu multimediów: "radio": [{"id": "nastepna", "klawisz": [...]}, ...]
        przyciski = [p for s in profil["sekcje"] for p in s.get("przyciski", [])]  # sekcja z joystickiem nie ma przycisków
        przyciski += [{**r, "id": f"radio/{r['id']}"} for r in profil.get("radio", [])]
        for p in przyciski:
            nieznane = [k for k in p["klawisz"] + p.get("klawisz_wyl", []) if k not in KLAWISZE]
            if nieznane:
                raise SystemExit(f"profile.json: {nazwa_profilu}/{p['id']} ma nieznany klawisz {nieznane}")
            akcje[f"{nazwa_profilu}/{p['id']}"] = p["klawisz"]
            if "klawisz_wyl" in p:  # wyłączenie innym klawiszem niż włączenie (np. lusterko -> widok na wprost)
                akcje[f"{nazwa_profilu}/{p['id']}/wyl"] = p["klawisz_wyl"]
    return akcje


wcisniete = {}  # akcja -> (klawisze trzymane (typ "trzymaj"), od kiedy)
blokada = threading.Lock()
MAKS_TRZYMANIA_S = 15  # zgubione „puść” (Wi-Fi mrugnęło) nie może trzymać klaksonu w nieskończoność


def wykonaj_klawisze(akcja, klawisze, tryb):
    with blokada:
        if tryb == "stuknij":
            wyslij(klawisze, True)
            time.sleep(CZAS_STUKNIECIA)
            wyslij(klawisze, False)
        elif tryb == "wcisnij" and akcja not in wcisniete:
            wyslij(klawisze, True)
            wcisniete[akcja] = (klawisze, time.monotonic())
        elif tryb == "pusc" and akcja in wcisniete:
            wyslij(wcisniete.pop(akcja)[0], False)


def pusc_wszystko():
    with blokada:
        for klawisze, _ in wcisniete.values():
            wyslij(klawisze, False)
        wcisniete.clear()


def petla_trzymania():
    """Puszcza klawisze trzymane dłużej niż MAKS_TRZYMANIA_S (tablet zgubił połączenie przy puszczaniu)."""
    while True:
        time.sleep(1)
        with blokada:
            stare = [a for a, (_, od) in wcisniete.items() if time.monotonic() - od > MAKS_TRZYMANIA_S]
            for a in stare:
                wyslij(wcisniete.pop(a)[0], False)


# --- Rozglądanie (joystick na tablecie -> ruch myszy) ----------------------
# Telefon podaje cel w pikselach myszy od widoku na wprost. Pętla co 10 ms tam dojeżdża
# i liczy przesunięcie, żeby po puszczeniu kciuka wrócić dokładnie na środek.
MOUSEEVENTF_MOVE = 0x1
LIMIT_PATRZENIA = 3000   # px, na wypadek bzdur z sieci
KROK_PATRZENIA = 80      # px na takt: płynnie, ale bez szarpnięć
BEZ_SYGNALU_S = 1.0      # tablet zgasł albo zerwało połączenie -> wracamy na wprost
patrzenie = {"cel": [0, 0], "pozycja": [0, 0], "ostatnio": 0.0}
patrz_blokada = threading.Lock()
petla_patrzenia_dziala = False


def ruch_myszy(dx, dy):
    zdarzenie = INPUT()
    zdarzenie.type = 0  # INPUT_MOUSE
    zdarzenie.mi = MOUSEINPUT(dx, dy, 0, MOUSEEVENTF_MOVE, 0, 0)
    user32.SendInput(1, ctypes.byref(zdarzenie), ctypes.sizeof(INPUT))


def ustaw_patrzenie(x, y):
    with patrz_blokada:
        patrzenie["cel"] = [max(-LIMIT_PATRZENIA, min(LIMIT_PATRZENIA, int(x))),
                            max(-LIMIT_PATRZENIA, min(LIMIT_PATRZENIA, int(y)))]
        patrzenie["ostatnio"] = time.monotonic()


def zeruj_patrzenie():
    with patrz_blokada:
        patrzenie["cel"] = [0, 0]
        patrzenie["pozycja"] = [0, 0]


def petla_patrzenia():
    while True:
        time.sleep(0.01)
        with patrz_blokada:
            if patrzenie["cel"] != [0, 0] and time.monotonic() - patrzenie["ostatnio"] > BEZ_SYGNALU_S:
                patrzenie["cel"] = [0, 0]
            kroki = []
            for i in (0, 1):
                roznica = patrzenie["cel"][i] - patrzenie["pozycja"][i]
                krok = max(-KROK_PATRZENIA, min(KROK_PATRZENIA, round(roznica * 0.35))) or (roznica > 0) - (roznica < 0)
                patrzenie["pozycja"][i] += krok
                kroki.append(krok)
        if kroki != [0, 0]:
            ruch_myszy(*kroki)


# --- Telemetria ETS2 -------------------------------------------------------
# scs-sdk-plugin (RenCloud, v1.12.1) wystawia stan ciężarówki w pamięci współdzielonej.
# Przesunięcia ze scs-telemetry-common.hpp (bool od 1500, float od 700).
MMF_NAZWA = "Local\\SCSTelemetry"
MMF_ROZMIAR = 32 * 1024
POLA_ETS2 = {
    "reczny": 1566, "hamulec_silnikowy": 1567, "zaplon": 1575, "silnik": 1576, "lewy": 1578, "prawy": 1579,  # lewy/prawy = włączony, nie "akurat świeci"
    "postojowe": 1582, "mijania": 1583, "drogowe": 1584, "kogut": 1585, "cofanie": 1587, "awaryjne": 1588, "tempomat": 1589,
}
# liczby do klastra (float, strefa od 700): m/s, metry, sekundy, litry, psi, °C, V, km, 0-1
LICZBY_ETS2 = {
    "skala_czasu": 700,  # ile sekund gry na sekundę w realu (zwykle 19, w trybie bez skali 1)
    "paliwo_max": 704, "adblue_max": 712, "obroty_max": 740, "masa_kg": 748,
    "predkosc": 948, "obroty": 952, "tempomat_kmh": 988, "powietrze_psi": 992,
    "paliwo": 1000, "spalanie_lkm": 1004, "zasieg": 1008, "adblue": 1012,
    "olej_psi": 1016, "olej_c": 1020, "woda_c": 1024, "akumulator_v": 1028,
    "zuz_silnik": 1036, "zuz_skrzynia": 1040, "zuz_kabina": 1044, "zuz_podwozie": 1048, "zuz_kola": 1052,
    "przebieg": 1056, "dystans": 1060, "czas": 1064, "limit": 1068,
}
# ostrzeżenia z deski (bool) i reszta: liczby całkowite, napisy po 64 B, zarobek (u64)
OSTRZEZENIA_ETS2 = {"powietrze": 1568, "powietrze_alarm": 1569, "paliwo": 1570, "adblue": 1571,
                    "olej": 1572, "woda": 1573, "akumulator": 1574}
CZAS_GRY, TERMIN, TRASA_KM, BIEG = 64, 88, 100, 508   # minuty od początku gry / km / bieg z deski
NAPISY_ETS2 = {"ladunek": 2620, "cel_miasto": 2748, "cel_firma": 2876, "start_miasto": 3004}
ZAROBEK, NA_ZLECENIU = 4000, 4300
PSI_NA_BAR = 0.0689476
POZYCJA_X, POZYCJA_Z = 2200, 2216  # double, metry w świecie gry (truck_dp.coordinateX / Z)
KURS = 2224  # double, truck_dp.rotationX = heading 0..1 (0 = północ, rośnie w lewo)
CEL_ID = {"cel_miasto_id": 2684, "cel_firma_id": 2812}  # tokeny z gry (cityDstId / compDstId) do mapy GPS

# --- Gdzie jestem: współrzędne gry -> stopnie geograficzne -> najbliższe miejsce z mapy ETS2 ---
# Rzutowanie z def/climate.sii (stożkowe Lamberta), jak w projekcie truckermudgeon/maps (libs/map/projections.ts).
# miejsca_ets2.json = [dł, szer, kod kraju, nazwa] miast, firm, krajobrazów (z truckermudgeon.github.io/ets2-search.geojson).
KRAJE = {"AL": "Albania", "AT": "Austria", "BA": "Bośnia i Hercegowina", "BE": "Belgia", "BG": "Bułgaria",
         "CH": "Szwajcaria", "CZ": "Czechy", "DE": "Niemcy", "DK": "Dania", "EE": "Estonia", "ES": "Hiszpania",
         "FI": "Finlandia", "FR": "Francja", "GB": "Wielka Brytania", "GR": "Grecja", "HR": "Chorwacja",
         "HU": "Węgry", "IS": "Islandia", "IT": "Włochy", "LT": "Litwa", "LU": "Luksemburg", "LV": "Łotwa",
         "ME": "Czarnogóra", "MK": "Macedonia Płn.", "NL": "Holandia", "NO": "Norwegia", "PL": "Polska",
         "PT": "Portugalia", "RO": "Rumunia", "RS": "Serbia", "RU": "Rosja", "SE": "Szwecja", "SI": "Słowenia",
         "SK": "Słowacja", "TR": "Turcja", "XK": "Kosowo"}
# ATS: stany USA (miejsca_ats.json z truckermudgeon.github.io/ats-search.geojson, ten sam format)
STANY = {"AR": "Arkansas", "AZ": "Arizona", "CA": "Kalifornia", "CO": "Kolorado", "IA": "Iowa", "ID": "Idaho",
         "IL": "Illinois", "KS": "Kansas", "LA": "Luizjana", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska",
         "NM": "Nowy Meksyk", "NV": "Nevada", "OK": "Oklahoma", "OR": "Oregon", "SD": "Dakota Płd.", "TX": "Teksas",
         "UT": "Utah", "WA": "Waszyngton", "WY": "Wyoming", "ND": "Dakota Płn.", "MN": "Minnesota", "WI": "Wisconsin"}
_R = 6_370_997
_STOPIEN = _R * math.pi / 180


def _lcc(fi1, fi2, fi0, lambda0):
    """Stałe stożkowego Lamberta (sfera) z def/climate.sii: n, F, rho0, południk środkowy."""
    fi1, fi2, fi0 = (math.radians(v) for v in (fi1, fi2, fi0))
    n = math.log(math.cos(fi1) / math.cos(fi2)) / math.log(math.tan(math.pi / 4 + fi2 / 2) / math.tan(math.pi / 4 + fi1 / 2))
    f = math.cos(fi1) * math.tan(math.pi / 4 + fi1 / 2) ** n / n
    return n, f, _R * f / math.tan(math.pi / 4 + fi0 / 2) ** n, math.radians(lambda0)


_LCC = {"ets2": _lcc(37, 65, 50, 15), "ats": _lcc(33, 45, 39, -96)}
_miejsca = {}


def gra_na_geo(x, y, gra="ets2"):
    """(x, z) z gry -> (długość, szerokość) w stopniach."""
    if gra == "ats":
        lx, ly = x * 0.000176689948 * _STOPIEN, y * -0.00017706234 * _STOPIEN
    else:
        sx, sy = math.floor(x / 4000), math.floor(y / 4000)
        x, y = x - 16660, y - 4150
        if sx <= -8 and sy <= -2 and not (sx == -8 and sy == -2):  # Wyspy Brytyjskie mają w grze inną skalę
            x, y = (x - 31100 / 2) * 0.75, (y - 5500 / 2) * 0.75
        lx, ly = x * 0.0001729241463 * _STOPIEN, y * -0.000171570875 * _STOPIEN
    n, f, rho0, lambda0 = _LCC[gra]
    rho = math.copysign(math.hypot(lx, rho0 - ly), n)
    theta = math.atan2(lx, rho0 - ly)
    szer = 2 * math.atan((_R * f / rho) ** (1 / n)) - math.pi / 2
    return math.degrees(lambda0 + theta / n), math.degrees(szer)


def gdzie_jestem(x, y, gra="ets2"):
    gra = "ats" if gra == "ats" else "ets2"
    if gra not in _miejsca:
        _miejsca[gra] = json.loads((WWW / f"miejsca_{gra}.json").read_text(encoding="utf-8"))
    dl, sz = gra_na_geo(x, y, gra)
    kos = math.cos(math.radians(sz))
    odl2, m = min((((p[0] - dl) * kos) ** 2 + (p[1] - sz) ** 2, p) for p in _miejsca[gra])
    nazwy = STANY if gra == "ats" else KRAJE
    return {"kraj_kod": m[2], "kraj": nazwy.get(m[2], m[2]), "w_poblizu": m[3],
            "odl_km": round(math.sqrt(odl2) * 111.2), "geo": [round(dl, 4), round(sz, 4)]}


FILE_MAP_READ = 0x4
widok_ets2 = None  # adres zmapowanej pamięci; uchwyt trzymamy do końca, restart gry go nie psuje


def telemetria_ets2(gra="ets2"):
    """Stany z gry albo None, gdy wtyczka milczy. ATS ma ten sam układ pamięci, różni się tylko mapą."""
    global widok_ets2
    if widok_ets2 is None:
        uchwyt = kernel32.OpenFileMappingW(FILE_MAP_READ, False, MMF_NAZWA)
        if not uchwyt:
            return None
        widok_ets2 = kernel32.MapViewOfFile(uchwyt, FILE_MAP_READ, 0, 0, MMF_ROZMIAR)
        if not widok_ets2:
            widok_ets2 = None
            return None
    dane = ctypes.string_at(widok_ets2, 4400)
    if not dane[0]:  # sdkActive
        return None
    stany = {nazwa: dane[przes] for nazwa, przes in POLA_ETS2.items()}
    # przycisk świateł w panelu ma kolejne stany WYŁ / POSTÓJ / MIJANIA
    mijania, postojowe = stany.pop("mijania"), stany.pop("postojowe")
    stany["swiatla"] = 2 if mijania else 1 if postojowe else 0
    stany["info"] = info_ets2(dane, gra)
    return stany


def info_ets2(dane, gra="ets2"):
    """Dane do klastra na dole panelu (deska rozdzielcza + GPS), już w jednostkach do pokazania."""
    f = {nazwa: struct.unpack_from("<f", dane, przes)[0] for nazwa, przes in LICZBY_ETS2.items()}
    u = lambda o: struct.unpack_from("<I", dane, o)[0]
    zuzycie = max(f["zuz_silnik"], f["zuz_skrzynia"], f["zuz_kabina"], f["zuz_podwozie"], f["zuz_kola"])
    return {
        "kmh": round(abs(f["predkosc"]) * 3.6),
        "limit": round(f["limit"] * 3.6),
        "tempomat_kmh": round(f["tempomat_kmh"] * 3.6),
        "bieg": struct.unpack_from("<i", dane, BIEG)[0],
        "obroty": round(f["obroty"]), "obroty_max": round(f["obroty_max"]),
        "paliwo_l": round(f["paliwo"]), "paliwo_max": round(f["paliwo_max"]),
        "spalanie_l100": round(f["spalanie_lkm"] * 100, 1),
        "spalanie_chwilowe": spalanie_chwilowe(f["predkosc"], f["paliwo"]),
        "skala_czasu": round(f["skala_czasu"], 2),
        "zasieg_km": round(f["zasieg"]),
        "adblue_l": round(f["adblue"]), "adblue_max": round(f["adblue_max"]),
        "powietrze_bar": round(f["powietrze_psi"] * PSI_NA_BAR, 2),
        "olej_bar": round(f["olej_psi"] * PSI_NA_BAR, 1),
        "olej_c": round(f["olej_c"]), "woda_c": round(f["woda_c"]),
        "akumulator_v": round(f["akumulator_v"], 1),
        "zuzycie_proc": round(zuzycie * 100),
        "przebieg_km": round(f["przebieg"], 1),
        "do_celu_km": round(f["dystans"] / 1000, 1),
        "do_celu_min": round(f["czas"] / 60),
        "czas_gry": u(CZAS_GRY), "termin": u(TERMIN), "trasa_km": u(TRASA_KM),
        "na_zleceniu": bool(dane[NA_ZLECENIU]),
        "masa_t": round(f["masa_kg"] / 1000, 1),
        "zarobek": struct.unpack_from("<Q", dane, ZAROBEK)[0],
        **{nazwa: _napis(dane, przes, 64) for nazwa, przes in NAPISY_ETS2.items()},
        "ostrzezenia": [nazwa for nazwa, przes in OSTRZEZENIA_ETS2.items() if dane[przes]],
        "miejsce": _miejsce(dane, gra),
        "poz": _pozycja(dane),
        **{nazwa: _napis(dane, przes, 64) for nazwa, przes in CEL_ID.items()},
    }


# --- Spalanie chwilowe ------------------------------------------------------------
# Gra podaje tylko średnią z komputera pokładowego. Chwilowe liczymy sami: ubytek paliwa
# na odcinek przejechany w ostatnich sekundach. Dystans z prędkości (dokładna), nie z licznika
# kilometrów (float przy 180 tys. km skacze co ~15 m).
OKNO_SPALANIA_M = 250     # tyle drogi bierzemy do średniej (krócej = nerwowo, dłużej = spóźnia się)
OKNO_SPALANIA_S = 20      # i nie starsze niż tyle sekund
_spalanie = {"probki": [], "droga_m": 0.0, "czas": None}
_spalanie_blokada = threading.Lock()


def spalanie_chwilowe(predkosc_ms, paliwo_l):
    """l/100 km z ostatnich ~250 m albo None (postój, za mało danych, tankowanie)."""
    teraz = time.monotonic()
    with _spalanie_blokada:
        s = _spalanie
        dt = teraz - s["czas"] if s["czas"] else 0
        s["czas"] = teraz
        if dt > 2 or (s["probki"] and paliwo_l > s["probki"][-1][2] + 0.05):  # przerwa w odczytach albo tankowanie
            s["probki"].clear()
            dt = 0
        s["droga_m"] += abs(predkosc_ms) * dt
        s["probki"].append((teraz, s["droga_m"], paliwo_l))
        while len(s["probki"]) > 2 and (s["droga_m"] - s["probki"][1][1] >= OKNO_SPALANIA_M
                                        or teraz - s["probki"][0][0] > OKNO_SPALANIA_S):
            s["probki"].pop(0)
        t0, droga0, paliwo0 = s["probki"][0]
        droga = s["droga_m"] - droga0
        if abs(predkosc_ms) < 1.5 or droga < 40:  # stoi albo toczy się: l/100 km nie ma sensu
            return None
        return round(max(0.0, (paliwo0 - paliwo_l) / droga * 100_000), 1)


def _miejsce(dane, gra="ets2"):
    x, z = struct.unpack_from("<d", dane, POZYCJA_X)[0], struct.unpack_from("<d", dane, POZYCJA_Z)[0]
    if x == 0 and z == 0:
        return None
    try:
        return gdzie_jestem(x, z, gra)
    except (OSError, ValueError, ZeroDivisionError):
        return None


def _pozycja(dane):
    """[x, z, kurs, y] do mapy GPS: x/z w układzie gry (jak pliki mapy), kurs 0..1, y = wysokość (nawigacja)."""
    x, z, kurs, y = (struct.unpack_from("<d", dane, o)[0] for o in (POZYCJA_X, POZYCJA_Z, KURS, POZYCJA_X + 8))
    if x == 0 and z == 0:
        return None
    return [round(x, 1), round(z, 1), round(kurs, 4), round(y, 1)]


def _napis(dane, przes, dlugosc):
    return dane[przes:przes + dlugosc].split(b"\0")[0].decode("utf-8", "replace")


# --- Która gra działa i czy jest na pierwszym planie -------------------------
TH32CS_SNAPPROCESS = 0x2
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000


def dzialajaca_gra():
    """'ets2', 'ats' albo None."""
    migawka = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if not migawka or migawka == ctypes.c_void_p(-1).value:
        return None
    try:
        wpis = PROCESSENTRY32W()
        wpis.dwSize = ctypes.sizeof(wpis)
        ok = kernel32.Process32FirstW(migawka, ctypes.byref(wpis))
        while ok:
            gra = GRY.get(wpis.szExeFile.lower())
            if gra:
                _folder_z_procesu(gra, wpis.th32ProcessID)
                return gra
            ok = kernel32.Process32NextW(migawka, ctypes.byref(wpis))
    finally:
        kernel32.CloseHandle(migawka)
    return None


def sciezka_procesu(pid):
    proces = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not proces:
        return None
    try:
        bufor = ctypes.create_unicode_buffer(1024)
        rozmiar = wintypes.DWORD(len(bufor))
        return bufor.value if kernel32.QueryFullProcessImageNameW(proces, 0, bufor, ctypes.byref(rozmiar)) else None
    finally:
        kernel32.CloseHandle(proces)


def _folder_z_procesu(gra, pid):
    """Nie znamy folderu gry, a gra chodzi? To bierzemy go z jej exe i zapamiętujemy."""
    if _pamiec_szukania["wynik"].get(gra, (None, None))[0] or wczytaj_ustawienia().get(gra):
        return
    exe = sciezka_procesu(pid)
    katalog = folder_gry(exe, gra) if exe else None
    if katalog:
        try:
            zapisz_folder(gra, katalog)
        except OSError:
            pass


def gra_na_pierwszym_planie():
    """Bez tego stuknięcie w telefon wpisałoby literę np. w okno czatu."""
    okno = user32.GetForegroundWindow()
    if not okno:
        return False
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(okno, ctypes.byref(pid))
    exe = sciezka_procesu(pid.value)
    return bool(exe) and Path(exe).name.lower() in GRY


# --- Gdzie są gry i wtyczka telemetrii -----------------------------------------
# Kolejność: folder wskazany ręcznie, biblioteki Steama, wpisy deinstalacji w rejestrze
# (wersje spoza Steama), typowe foldery na wszystkich dyskach lokalnych.
EXE_GIER = {gra: exe for exe, gra in GRY.items()}
USTAWIENIA = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "GarazKubyTruckPanel" / "gry.json"
_pamiec_szukania = {"czas": 0.0, "wynik": {}}
# Mapy GPS gracz buduje u siebie z plików gry (przycisk na stronie startowej, moduł gps.py). Nie ma ich w paczce: to pochodna plików SCS.
MAPY = USTAWIENIA.parent / "mapy"

# --- Klucz parowania (od v0.9) ------------------------------------------------
# Kod QR prowadzi na adres z kluczem (?k=...). Telefon go zapamiętuje i dokleja do każdego zapytania.
# Bez klucza urządzenie z sieci nie wciśnie klawisza i nie zobaczy danych z gry. Ten komputer (strona startowa,
# OBS) i kabel USB (adb reverse = połączenie z localhost) klucza nie potrzebują.
PLIK_KLUCZA = USTAWIENIA.parent / "klucz.txt"
ZNAKI_KLUCZA = "abcdefghjkmnpqrstuvwxyz23456789"  # bez 0/o, 1/l/i: da się przepisać z ekranu


def _nowy_klucz():
    klucz = "".join(secrets.choice(ZNAKI_KLUCZA) for _ in range(8))  # 31^8 ≈ 850 mld kombinacji
    PLIK_KLUCZA.parent.mkdir(parents=True, exist_ok=True)
    PLIK_KLUCZA.write_text(klucz, "utf-8")
    return klucz


def _wczytaj_klucz():
    try:
        klucz = PLIK_KLUCZA.read_text("utf-8").strip()
        if len(klucz) >= 8 and all(c in ZNAKI_KLUCZA for c in klucz):
            return klucz
    except OSError:
        pass
    return _nowy_klucz()


KLUCZ = {"wartosc": None}  # wczytywany w main(), żeby import modułu nie tworzył plików
_mapy_gz = {}  # gra -> (czas zmiany pliku, bajty gzip)


def mapa_gz(gra):
    """Plik mapy dla telefonu, skompresowany raz i trzymany w pamięci (4 MB -> ok. 1 MB)."""
    plik = MAPY / f"mapa-{gra}.json"
    try:
        zmiana = plik.stat().st_mtime
    except OSError:
        return None
    if gra not in _mapy_gz or _mapy_gz[gra][0] != zmiana:
        _mapy_gz[gra] = (zmiana, gzip.compress(plik.read_bytes(), 6))
    return _mapy_gz[gra][1]


def _rejestr(korzen, klucz, wartosc):
    for widok in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
        try:
            with winreg.OpenKey(korzen, klucz, 0, winreg.KEY_READ | widok) as k:
                return winreg.QueryValueEx(k, wartosc)[0]
        except OSError:
            continue
    return None


def katalogi_steam():
    """Biblioteki Steama z rejestru (użytkownik i cały komputer) + libraryfolders.vdf."""
    kandydaci = [_rejestr(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
                 _rejestr(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam", "InstallPath")]
    biblioteki = []
    for steam in filter(None, kandydaci):
        steam = Path(steam)
        biblioteki.append(steam)
        for vdf in (steam / "steamapps" / "libraryfolders.vdf", steam / "config" / "libraryfolders.vdf"):
            try:
                for linia in vdf.read_text(encoding="utf-8", errors="replace").splitlines():
                    czesci = linia.strip().split('"')
                    if len(czesci) >= 4 and czesci[1] == "path":
                        biblioteki.append(Path(czesci[3].replace("\\\\", "\\")))
            except OSError:
                pass
    return list(dict.fromkeys(biblioteki))


def _z_deinstalacji(nazwa):
    """Wersje spoza Steama (sklep SCS, płyta) zostawiają folder we wpisach deinstalacji."""
    wynik = []
    for korzen in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        for widok in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
            try:
                glowny = winreg.OpenKey(korzen, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", 0,
                                        winreg.KEY_READ | widok)
            except OSError:
                continue
            with glowny:
                i = 0
                while True:
                    try:
                        podklucz = winreg.EnumKey(glowny, i)
                    except OSError:
                        break
                    i += 1
                    try:
                        with winreg.OpenKey(glowny, podklucz) as k:
                            if nazwa.lower() not in str(winreg.QueryValueEx(k, "DisplayName")[0]).lower():
                                continue
                            for pole in ("InstallLocation", "Inno Setup: App Path"):
                                try:
                                    wynik.append(Path(str(winreg.QueryValueEx(k, pole)[0]).strip('" ')))
                                except OSError:
                                    pass
                    except OSError:
                        pass
    return wynik


def _dyski_lokalne():
    maska = kernel32.GetLogicalDrives()
    dyski = [f"{chr(65 + i)}:\\" for i in range(26) if maska >> i & 1]
    return [d for d in dyski if kernel32.GetDriveTypeW(d) == 3]  # 3 = dysk lokalny (bez sieci i płyt)


def _typowe_foldery(nazwa):
    wynik = []
    for dysk in _dyski_lokalne():
        d = Path(dysk)
        for sciezka in ("Program Files", "Program Files (x86)", "Games", "Gry", "Gra", "", "SCS Software",
                        r"Program Files\SCS Software", r"Program Files (x86)\SCS Software",
                        r"SteamLibrary\steamapps\common", r"Steam\steamapps\common", r"Games\Steam\steamapps\common",
                        r"Program Files (x86)\Steam\steamapps\common", r"Program Files\Steam\steamapps\common"):
            wynik.append(d / sciezka / nazwa)
        # dowolny folder na dysku: X\gra, X\steamapps\common\gra, X\SteamLibrary\..., X\Steam\...
        try:
            with os.scandir(d) as wpisy:
                for w in wpisy:
                    if w.is_dir(follow_symlinks=False) and not w.name.startswith(("$", "Windows")):
                        x = Path(w.path)
                        wynik += [x / nazwa, x / "steamapps" / "common" / nazwa,
                                  x / "SteamLibrary" / "steamapps" / "common" / nazwa, x / "Steam" / "steamapps" / "common" / nazwa]
        except OSError:
            pass
    return wynik


def folder_gry(sciezka, gra):
    """Folder główny gry albo None. Przyjmuje też wskazanie bin, bin\\win_x64, plugins albo samego exe."""
    try:
        p = Path(sciezka)
        if p.suffix.lower() == ".exe":
            p = p.parent
        for kandydat in [p, *list(p.parents)[:3]]:
            if (kandydat / "bin" / "win_x64" / EXE_GIER[gra]).is_file():
                return kandydat
    except (OSError, ValueError, TypeError):
        pass
    return None


def wczytaj_ustawienia():
    try:
        return json.loads(USTAWIENIA.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def zapisz_folder(gra, katalog):
    ustawienia = wczytaj_ustawienia()
    ustawienia[gra] = str(katalog)
    USTAWIENIA.parent.mkdir(parents=True, exist_ok=True)
    USTAWIENIA.write_text(json.dumps(ustawienia, ensure_ascii=False, indent=1), encoding="utf-8")
    _pamiec_szukania["czas"] = 0.0


def znajdz_gre(gra):
    """Kolejność: wskazany/zapamiętany folder (też z uruchomionej gry), Steam, rejestr, foldery na dyskach."""
    nazwa = NAZWY_GIER[gra]
    reczny = wczytaj_ustawienia().get(gra)
    if reczny and folder_gry(reczny, gra):
        return folder_gry(reczny, gra), "recznie"
    for b in katalogi_steam():
        if folder_gry(b / "steamapps" / "common" / nazwa, gra):
            return b / "steamapps" / "common" / nazwa, "steam"
    for p in _z_deinstalacji(nazwa) + _typowe_foldery(nazwa):
        katalog = folder_gry(p, gra)
        if katalog:
            return katalog, "inne"
    return None, None


def stan_gier():
    """Dla każdej gry: gdzie jest i czy ma wtyczkę telemetrii. Szukanie po dyskach co najwyżej co 30 s."""
    if time.monotonic() - _pamiec_szukania["czas"] > 30:
        _pamiec_szukania["wynik"] = {gra: znajdz_gre(gra) for gra in NAZWY_GIER}
        _pamiec_szukania["czas"] = time.monotonic()
    wynik = {}
    for gra, nazwa in NAZWY_GIER.items():
        katalog, zrodlo = _pamiec_szukania["wynik"].get(gra, (None, None))
        wtyczki = katalog / "bin" / "win_x64" / "plugins" if katalog else None
        wynik[gra] = {"nazwa": nazwa, "katalog": str(katalog) if katalog else None, "zrodlo": zrodlo,
                      "wtyczka": bool(wtyczki and (wtyczki / "scs-telemetry.dll").exists())}
    return wynik


def znajdz_gre_pamiec(gra):
    """Jak znajdz_gre, ale z pamięci stan_gier (szukanie po dyskach najwyżej co 30 s)."""
    stan_gier()
    return _pamiec_szukania["wynik"].get(gra, (None, None))


_okno_wyboru = threading.Lock()  # tylko jedno okno wyboru folderu naraz


def wskaz_folder(gra):
    """Okno wyboru folderu Windows (PowerShell, bez dodatkowych bibliotek). Zwraca (ok, błąd)."""
    if gra not in NAZWY_GIER:
        return False, "nieznana gra"
    # Bez pokazanego (przezroczystego) okna-właściciela dialog z procesu w tle otwiera się niewidoczny.
    skrypt = ("Add-Type -AssemblyName System.Windows.Forms;"
              "$o=New-Object System.Windows.Forms.Form -Property @{TopMost=$true;ShowInTaskbar=$true;"
              f"Text='{NAZWY_GIER[gra]}';Opacity=0;StartPosition='CenterScreen';Width=1;Height=1}};"
              "$o.Show();$o.Activate();"
              "$d=New-Object System.Windows.Forms.FolderBrowserDialog;"
              f"$d.Description='{NAZWY_GIER[gra]}: wskaz folder gry (ten z folderem bin)';"
              "$r=$d.ShowDialog($o);$o.Close();"
              "if($r -eq 'OK'){[Console]::OutputEncoding=[Text.Encoding]::UTF8;$d.SelectedPath}")
    if not _okno_wyboru.acquire(blocking=False):
        return False, "okno wyboru folderu jest już otwarte (sprawdź pasek zadań)"
    try:
        wynik = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", skrypt], capture_output=True,
                               timeout=600, creationflags=BEZ_OKNA)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, f"nie udało się otworzyć okna wyboru: {e}"
    finally:
        _okno_wyboru.release()
    sciezka = wynik.stdout.decode("utf-8", errors="replace").strip()
    if not sciezka:
        return False, None  # anulowane
    katalog = folder_gry(sciezka, gra)
    if not katalog:
        return False, f"w tym folderze nie ma gry ({sciezka}). Wskaż folder, w którym jest folder bin."
    try:
        zapisz_folder(gra, katalog)
    except OSError as e:
        return False, f"nie udało się zapamiętać folderu: {e}"
    return True, None


def zainstaluj_wtyczke(gra):
    stan = stan_gier().get(gra)
    if not stan or not stan["katalog"]:
        return "nie znaleziono gry: kliknij Wskaż folder"
    if dzialajaca_gra() == gra:
        return "zamknij grę i spróbuj jeszcze raz"
    cel = Path(stan["katalog"]) / "bin" / "win_x64" / "plugins"
    try:
        cel.mkdir(exist_ok=True)
        shutil.copy2(WTYCZKA, cel / "scs-telemetry.dll")
    except PermissionError:
        return (f"Windows nie pozwolił zapisać do {cel}. Zamknij panel i uruchom TruckPanel.exe prawym "
                "przyciskiem: Uruchom jako administrator. Może to też blokować antywirus.")
    except OSError as e:
        return f"nie udało się skopiować: {e}"
    return None


# --- Sieć i zapora ------------------------------------------------------------
def dozwolony_adres(adres):
    """Tylko sieć domowa i ten komputer. Z internetu panel nie odpowiada."""
    ip = ipaddress.ip_address(adres)
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return ip.is_loopback or ip.is_private or ip.is_link_local


def adres_lan():
    """Adres komputera w sieci domowej (connect na UDP nic nie wysyła)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.0.2.1", 9))  # RFC 5737, adres do testów
            ip = s.getsockname()[0]
            if ipaddress.ip_address(ip).is_private:
                return ip
    except OSError:
        pass
    return "127.0.0.1"


NAZWA_REGULY = "Panel ETS2 ATS"


def adresy_lan():
    """Wszystkie prywatne IPv4, główny pierwszy. Przy VPN albo Hyper-V/WSL główny bywa zły."""
    wynik = [adres_lan()]
    try:
        for *_, adres in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = adres[0]
            if ipaddress.ip_address(ip).is_private and not ip.startswith("127.") and ip not in wynik:
                wynik.append(ip)
    except OSError:
        pass
    return [ip for ip in wynik if ip != "127.0.0.1"] or ["127.0.0.1"]


def _powershell(skrypt, admin=False):
    """PowerShell bez okna. admin=True: przez UAC (jedno okienko Tak/Nie), bez czekania na wynik."""
    zakodowany = base64.b64encode(skrypt.encode("utf-16-le")).decode()
    argumenty = f"-NoProfile -NonInteractive -WindowStyle Hidden -EncodedCommand {zakodowany}"
    if admin:
        return ctypes.windll.shell32.ShellExecuteW(None, "runas", "powershell", argumenty, None, 0) > 32
    wynik = subprocess.run(["powershell", *argumenty.split()], capture_output=True, timeout=20,
                           creationflags=BEZ_OKNA)
    return wynik.stdout.decode("utf-8", "replace").strip()


_FILTR_BLOKAD = ("Get-NetFirewallApplicationFilter -Program '{exe}' -ErrorAction SilentlyContinue | Get-NetFirewallRule | "
                 "Where-Object {{ $_.Direction -eq 'Inbound' -and $_.Action -eq 'Block' -and $_.Enabled -eq 'True' }}")
_pamiec_blokady = {"czas": -1e9, "wynik": False}


def program_zablokowany():
    """Zamknięcie okienka „Zezwolić na dostęp?” tworzy w Windows regułę BLOKUJĄCĄ dla exe.
    Blokada wygrywa z naszą regułą, a telefon widzi tylko przekroczenie czasu."""
    # Zaraz po „Napraw” sprawdzamy co 3 s: okno UAC i PowerShell potrzebują chwili, a stary wynik
    # zapamiętany na 30 s wyglądał jak „naprawa nie działa” (zgłoszenie widza 02.12.2026).
    waznosc = 3 if time.monotonic() < _pamiec_blokady.get("naprawa_do", 0) else 30
    if time.monotonic() - _pamiec_blokady["czas"] > waznosc:
        try:
            exe = sys.executable.replace("'", "''")
            _pamiec_blokady["wynik"] = _powershell("(@(" + _FILTR_BLOKAD.format(exe=exe) + ")).Count") not in ("", "0")
        except (OSError, subprocess.TimeoutExpired):
            _pamiec_blokady["wynik"] = False
        _pamiec_blokady["czas"] = time.monotonic()
    return _pamiec_blokady["wynik"]


def jest_regula_zapory():
    wynik = subprocess.run(["netsh", "advfirewall", "firewall", "show", "rule", f"name={NAZWA_REGULY}"],
                           capture_output=True, creationflags=BEZ_OKNA)
    return wynik.returncode == 0


def dodaj_regule_zapory():
    """Jedno okienko UAC: zdejmuje blokady dla exe i otwiera port panelu dla adresów prywatnych.
    Profil Any, bo Windows często bierze sieć domową za publiczną. Zakresy prywatne oprócz LocalSubnet,
    bo telefon bywa w innej podsieci (drugi router, mesh)."""
    exe = sys.executable.replace("'", "''")
    skrypt = (_FILTR_BLOKAD.format(exe=exe) + " | Remove-NetFirewallRule;"
              f"Remove-NetFirewallRule -DisplayName '{NAZWA_REGULY}' -ErrorAction SilentlyContinue;"
              f"New-NetFirewallRule -DisplayName '{NAZWA_REGULY}' -Direction Inbound -Action Allow -Protocol TCP "
              f"-LocalPort {PORT} -RemoteAddress LocalSubnet,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16 -Profile Any")
    _pamiec_blokady["czas"] = -1e9
    _pamiec_blokady["naprawa_do"] = time.monotonic() + 90
    return _powershell(skrypt, admin=True)  # False = kliknięte „Nie” w UAC albo brak uprawnień


# --- USB (opcjonalnie): adb reverse --------------------------------------------
def znajdz_adb():
    for kandydat in (KATALOG / "adb" / "adb.exe", Path(sys.executable).parent / "adb" / "adb.exe"):
        if kandydat.exists():
            return str(kandydat)
    return shutil.which("adb")


def petla_usb():
    """Telefon z debugowaniem USB dostaje tunel adb reverse, wtedy localhost:PORT działa bez Wi-Fi."""
    adb = znajdz_adb()
    if not adb:
        return
    znane = set()
    while True:
        try:
            wynik = subprocess.run([adb, "devices"], capture_output=True, text=True, timeout=10, creationflags=BEZ_OKNA)
            urzadzenia = {l.split("\t")[0] for l in wynik.stdout.splitlines()[1:] if l.endswith("\tdevice")}
            for nowe in urzadzenia - znane:
                subprocess.run([adb, "-s", nowe, "reverse", f"tcp:{PORT}", f"tcp:{PORT}"],
                               capture_output=True, timeout=10, creationflags=BEZ_OKNA)
            znane = urzadzenia
        except (OSError, subprocess.SubprocessError):
            pass
        time.sleep(5)


# --- HTTP ---------------------------------------------------------------------
TYPY = {".html": "text/html; charset=utf-8", ".json": "application/json; charset=utf-8", ".js": "text/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png", ".woff2": "font/woff2"}
TRASY = {"/": "panel.html", "/ets2": "panel.html", "/ats": "panel.html", "/coaches": "panel.html", "/start": "start.html", "/gps": "gps.html",
         "/manifest.json": "manifest.json"}


class Obsluga(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # keep-alive, szybciej przy częstych stuknięciach

    def _dozwolony(self):
        # GET można otworzyć z linku na innej stronie; zmiany (POST) tylko z naszej strony
        z_naszej = self.command != "POST" or self._nasza_strona()
        if dozwolony_adres(self.client_address[0]) and self._nasz_host() and z_naszej:
            return True
        self.close_connection = True
        self.send_error(403)
        return False

    def _nasz_host(self):
        # Host musi być adresem IP albo localhost. Chroni przed DNS rebinding,
        # czyli obcą domeną podpiętą pod 127.0.0.1.
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
        if host == "localhost":
            return True
        try:
            ipaddress.ip_address(host)
            return True
        except ValueError:
            return False

    def _nasza_strona(self):
        # Inna strona otwarta w przeglądarce nie może klikać w panel (CSRF).
        # Przeglądarka sama dokleja Origin i Sec-Fetch-Site, strona nie może ich podrobić.
        if self.headers.get("Sec-Fetch-Site") in ("cross-site", "same-site"):
            return False
        origin = self.headers.get("Origin")
        return origin is None or origin == f"http://{self.headers.get('Host')}"

    def _klucz_ok(self):
        """Ten komputer i USB (localhost) bez klucza; reszta sieci: nagłówek X-Panel-Klucz albo ?k= w adresie."""
        if self._z_tego_komputera():
            return True
        podany = self.headers.get("X-Panel-Klucz") or ""
        if not podany and "?" in self.path:
            for para in self.path.split("?", 1)[1].split("&"):
                if para.startswith("k="):
                    podany = para[2:]
        return bool(KLUCZ["wartosc"]) and hmac.compare_digest(podany.encode(), KLUCZ["wartosc"].encode())

    def _bez_klucza(self):
        time.sleep(0.3)  # zgadywanie klucza po sieci ma być powolne
        self._json({"blad": "klucz", "opis": "zeskanuj kod QR ze strony startowej panelu"}, 401)

    def _z_tego_komputera(self):
        return ipaddress.ip_address(self.client_address[0]).is_loopback

    def _odpowiedz(self, kod, tresc=b"", typ="text/plain; charset=utf-8"):
        self.send_response(kod)
        self.send_header("Content-Type", typ)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(tresc)))
        self.end_headers()
        self.wfile.write(tresc)

    def _json(self, obiekt, kod=200):
        self._odpowiedz(kod, json.dumps(obiekt, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def _plik(self, sciezka):
        nazwa = TRASY.get(sciezka) or sciezka.lstrip("/")
        plik = (WWW / nazwa).resolve()
        if WWW.resolve() not in plik.parents or not plik.is_file():  # bez wychodzenia poza www/
            return self.send_error(404)
        self._odpowiedz(200, plik.read_bytes(), TYPY.get(plik.suffix, "application/octet-stream"))

    def do_GET(self):
        if not self._dozwolony():
            return
        sciezka = self.path.split("?")[0]
        # pliki strony (html, czcionki, ikony) są dla wszystkich; dane z gry i komputera tylko z kluczem
        if sciezka not in TRASY and not (WWW / sciezka.lstrip("/")).is_file() and not self._klucz_ok():
            return self._bez_klucza()
        if sciezka == "/gra":  # panel sam przełącza się na grę, która właśnie działa
            return self._json({"gra": dzialajaca_gra()})
        if sciezka == "/telemetria":
            return self._json({"ets2": telemetria_ets2(dzialajaca_gra() or "ets2")})
        if sciezka == "/nawigacja":  # trasa i manewry z silnika nawigacji (gps/nawigator, port 8766), jeśli działa
            try:
                with urllib.request.urlopen("http://127.0.0.1:8766/nawigacja", timeout=1.5) as o:
                    return self._odpowiedz(200, o.read(), "application/json; charset=utf-8")
            except (OSError, ValueError):
                return self._json({"trasa": None, "brak_silnika": True})
        if sciezka in ("/mapa/ats", "/mapa/ets2"):  # dane mapy GPS (zbudowane u gracza)
            bajty = mapa_gz(sciezka.rsplit("/", 1)[1])
            if bajty is None:
                return self._json({"blad": "brak mapy"}, 404)
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Encoding", "gzip")  # każda przeglądarka to rozpakuje
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(bajty)))
            self.end_headers()
            return self.wfile.write(bajty)
        if sciezka == "/media":  # co gra w Windows (Spotify, przeglądarka...)
            return self._json(MEDIA.stan())
        if sciezka == "/okladka":  # ?id=... tylko po to, żeby przeglądarka wiedziała, że to nowy obrazek
            bajty, typ = MEDIA.okladka()
            return self._odpowiedz(200, bajty, typ) if bajty else self.send_error(404)
        if sciezka == "/gps/stan":  # mapa GPS: zbudowana? aktualna? trwa budowa? (strona startowa)
            return self._json(gps.stan(znajdz_gre_pamiec))
        if sciezka == "/info":  # dla strony startowej
            return self._json({"wersja": WERSJA, "port": PORT, "adres": f"http://{adres_lan()}:{PORT}/?k={KLUCZ['wartosc']}",
                               "klucz": KLUCZ["wartosc"],
                               "gra": dzialajaca_gra(), "gry": stan_gier(), "zapora": jest_regula_zapory(),
                               "blokada": program_zablokowany(), "adresy": [f"http://{ip}:{PORT}/?k={KLUCZ['wartosc']}" for ip in adresy_lan()],
                               "adb": bool(znajdz_adb())})
        self._plik(sciezka)

    def do_POST(self):
        if not self._dozwolony():
            return
        if not self._klucz_ok():
            return self._bez_klucza()
        try:
            dlugosc = int(self.headers.get("Content-Length") or 0)
            if not 0 <= dlugosc <= 4096:  # panel wysyła kilkadziesiąt bajtów
                return self._odpowiedz(413, b"za duzo")
            dane = json.loads(self.rfile.read(dlugosc) or b"{}")
            if not isinstance(dane, dict):
                raise ValueError
        except ValueError:
            return self._odpowiedz(400, b"zle dane")
        if self.path in ("/wtyczka", "/zapora", "/wskaz", "/gps/zbuduj", "/gps/anuluj", "/gps/trasa", "/klucz/nowy"):
            # zmiany na komputerze tylko ze strony otwartej na nim samym
            if not self._z_tego_komputera():
                return self._odpowiedz(403, b"tylko z tego komputera")
            if self.path == "/klucz/nowy":  # odłącza wszystkie telefony i tablety: trzeba zeskanować nowy kod QR
                KLUCZ["wartosc"] = _nowy_klucz()
                return self._json({"ok": True})
            if self.path == "/gps/zbuduj":
                gra = dane.get("gra")
                katalog = znajdz_gre(gra)[0] if gra in NAZWY_GIER else None
                blad = gps.BUDOWA.zacznij(gra, katalog)
                return self._json({"ok": blad is None, "blad": blad})
            if self.path == "/gps/anuluj":
                gps.BUDOWA.anuluj()
                return self._json({"ok": True})
            if self.path == "/gps/trasa":
                gps.ustaw_licz_trase(dane.get("wl") is True)
                return self._json({"ok": True})
            if self.path == "/zapora":
                return self._json({"ok": dodaj_regule_zapory()})
            if self.path == "/wskaz":
                ok, blad = wskaz_folder(dane.get("gra"))
                return self._json({"ok": ok, "blad": blad})
            blad = zainstaluj_wtyczke(dane.get("gra"))
            return self._json({"ok": blad is None, "blad": blad})
        if self.path == "/patrz":
            if dane.get("zeruj") is True:  # „Wycentruj” bez trackingu: gra sama ustawia głowę na wprost, my zapominamy przesunięcie
                zeruj_patrzenie()
                return self._odpowiedz(204)
            try:
                ustaw_patrzenie(dane["x"], dane["y"]) if gra_na_pierwszym_planie() else None
            except (KeyError, TypeError, ValueError, OverflowError):  # OverflowError: Infinity z JSON
                return self._odpowiedz(400, b"zle dane")
            return self._odpowiedz(204)
        if self.path == "/media":  # muzyka w tle działa też, gdy gra nie jest na pierwszym planie
            if not MEDIA.steruj(dane.get("polecenie")):
                return self._odpowiedz(400, b"zle polecenie")
            return self._odpowiedz(204)
        if self.path != "/akcja":
            return self.send_error(404)
        try:
            if dane.get("tryb") == "pusc_wszystko":
                pusc_wszystko()
                return self._odpowiedz(204)
            if dane["tryb"] not in ("stuknij", "wcisnij", "pusc"):
                return self._odpowiedz(400, b"zla akcja")
            if "klawisze" in dane:  # własny przycisk: klawisze z listy, sprawdzone
                klawisze = wlasne_klawisze(dane["klawisze"])
                if not klawisze:
                    return self._odpowiedz(400, b"zle klawisze")
                akcja = "wlasny/" + "+".join(klawisze)
            else:
                mapa = akcje()
                if dane["akcja"] not in mapa:
                    return self._odpowiedz(400, b"zla akcja")
                akcja, klawisze = dane["akcja"], mapa[dane["akcja"]]
            if dane["tryb"] != "pusc" and not gra_na_pierwszym_planie():
                return self._json({"blad": "gra nie jest na pierwszym planie"}, 409)
            wykonaj_klawisze(akcja, klawisze, dane["tryb"])
        except (KeyError, TypeError):
            return self._odpowiedz(400, b"zle dane")
        except (SystemExit, ValueError) as e:  # zepsuty profile.json w trakcie edycji: zgłoś, ale nie wyłączaj serwera
            return self._odpowiedz(500, str(e).encode())
        self._odpowiedz(204)

    def log_message(self, fmt, *args):
        pass


MEDIA = Media(klawisz_multimedialny)


class Serwer(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        """Zerwane połączenia (uśpiony telefon, zamknięta karta) to norma, nie sypiemy błędami."""
        if isinstance(sys.exc_info()[1], (ConnectionResetError, ConnectionAbortedError, BrokenPipeError, TimeoutError)):
            return
        super().handle_error(request, client_address)


def main():
    kernel32.CreateMutexW(None, False, "Local\\PanelETS2ATS")
    if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS: panel już działa, tylko pokaż stronę startową
        webbrowser.open(f"http://localhost:{PORT}/start")
        return
    KLUCZ["wartosc"] = _wczytaj_klucz()
    serwer = Serwer(("0.0.0.0", PORT), Obsluga)
    akcje()  # błąd w profile.json ma wyjść od razu przy starcie, a nie przy pierwszym stuknięciu
    threading.Thread(target=petla_patrzenia, daemon=True).start()
    threading.Thread(target=petla_trzymania, daemon=True).start()
    threading.Thread(target=petla_usb, daemon=True).start()
    MEDIA.uruchom()
    gps.uruchom(dzialajaca_gra)  # silnik trasy startuje sam, gdy działa gra z gotową mapą
    print(f"Panel ETS2/ATS {WERSJA}\n  telefon w tej samej sieci: http://{adres_lan()}:{PORT}/?k={KLUCZ['wartosc']}\n"
          f"  telefon po USB (adb):      http://localhost:{PORT}\n  Zamknij to okno, żeby wyłączyć panel.")
    if "--bez-strony" not in sys.argv:
        webbrowser.open(f"http://localhost:{PORT}/start")
    try:
        serwer.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        pusc_wszystko()


if __name__ == "__main__":
    main()
