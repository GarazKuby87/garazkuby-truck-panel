"""Muzyka z Windows na panelu: co gra (tytuł, wykonawca, okładka) i sterowanie.

Windows zbiera odtwarzacze (Spotify, YouTube w przeglądarce, Windows Media Player...) w jednym miejscu:
GlobalSystemMediaTransportControls. Czytamy je w osobnym wątku z własną pętlą asyncio, bo WinRT jest
asynchroniczne, a serwer HTTP nie. Bez pakietu winrt panel działa dalej, tylko bez tytułu i okładki;
sterowanie idzie wtedy samymi klawiszami multimedialnymi.
"""
import asyncio
import hashlib
import threading
import time

try:
    from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as _Menedzer
    from winrt.windows.storage.streams import Buffer, DataReader, InputStreamOptions
except ImportError:  # brak pakietu albo stary Windows
    _Menedzer = None

CO_ILE_S = 1.0
ODTWARZA = 4  # GlobalSystemMediaTransportControlsSessionPlaybackStatus.PLAYING
MAKS_OKLADKA = 2 * 1024 * 1024

# Nazwy aplikacji z identyfikatora sesji (AppUserModelID) do pokazania na panelu.
_APLIKACJE = {"spotify": "Spotify", "chrome": "Chrome", "msedge": "Edge", "firefox": "Firefox",
              "308046b0af4a39cb": "Firefox", "opera": "Opera", "brave": "Brave", "vlc": "VLC",
              "zunemusic": "Media Player", "microsoft.media.player": "Media Player", "tidal": "Tidal",
              "deezer": "Deezer", "aimp": "AIMP", "foobar2000": "foobar2000", "winamp": "Winamp",
              "applemusic": "Apple Music", "amazonmusic": "Amazon Music", "youtube": "YouTube Music"}


def nazwa_aplikacji(aumid):
    maly = (aumid or "").lower()
    for klucz, nazwa in _APLIKACJE.items():
        if klucz in maly:
            return nazwa
    nazwa = (aumid or "").split("!")[-1].split("\\")[-1]
    return nazwa[:-4] if nazwa.lower().endswith(".exe") else nazwa


class Media:
    def __init__(self, klawisz_multimedialny):
        """klawisz_multimedialny(nazwa): zapasowe sterowanie, gdy nie ma sesji albo winrt."""
        self._klawisz = klawisz_multimedialny
        self._blokada = threading.Lock()
        self._stan = {"dostepne": _Menedzer is not None, "jest": False}
        self._okladka = (None, None, None)  # (id, bajty, typ)
        self._petla = None
        self._menedzer = None
        self._ostatni_utwor = None

    # --- wątek z pętlą asyncio -------------------------------------------------
    def uruchom(self):
        if _Menedzer is None:
            return
        threading.Thread(target=self._watek, name="media", daemon=True).start()

    def _watek(self):
        self._petla = asyncio.new_event_loop()
        asyncio.set_event_loop(self._petla)
        self._petla.run_until_complete(self._odswiezaj())

    async def _odswiezaj(self):
        while True:
            try:
                if self._menedzer is None:
                    self._menedzer = await _Menedzer.request_async()
                await self._czytaj()
            except Exception:  # WinRT potrafi rzucić czymkolwiek przy zamykaniu odtwarzacza; próbujemy dalej
                with self._blokada:
                    self._stan = {"dostepne": True, "jest": False}
                self._menedzer = None
            await asyncio.sleep(CO_ILE_S)

    def _sesja(self):
        """Bieżąca sesja Windows, a jak jej nie ma (albo stoi), to pierwsza, która gra."""
        sesja = self._menedzer.get_current_session()
        if sesja and sesja.get_playback_info().playback_status == ODTWARZA:
            return sesja
        for s in self._menedzer.get_sessions():
            if s.get_playback_info().playback_status == ODTWARZA:
                return s
        return sesja

    async def _czytaj(self):
        sesja = self._sesja()
        if sesja is None:
            with self._blokada:
                self._stan = {"dostepne": True, "jest": False}
            return
        wl = await sesja.try_get_media_properties_async()
        info = sesja.get_playback_info()
        os_czasu = sesja.get_timeline_properties()
        utwor = (sesja.source_app_user_model_id, wl.title, wl.artist)
        id_okladki = self._okladka[0]
        if utwor != self._ostatni_utwor:
            self._ostatni_utwor = utwor
            id_okladki = await self._wczytaj_okladke(wl.thumbnail)
        dlugosc = os_czasu.end_time.total_seconds() - os_czasu.start_time.total_seconds() if os_czasu.end_time else 0
        pozycja = os_czasu.position.total_seconds() if os_czasu.position else 0
        gra = info.playback_status == ODTWARZA
        # Odtwarzacz podaje pozycję rzadko; dokładamy czas od jej ostatniej aktualizacji.
        if gra and os_czasu.last_updated_time and dlugosc > 0:
            try:
                pozycja += max(0.0, time.time() - os_czasu.last_updated_time.timestamp())
            except (OSError, ValueError, OverflowError):
                pass
        with self._blokada:
            self._stan = {
                "dostepne": True, "jest": True, "gra": gra,
                "aplikacja": nazwa_aplikacji(sesja.source_app_user_model_id),
                "tytul": wl.title or "", "wykonawca": wl.artist or wl.album_artist or "", "album": wl.album_title or "",
                "pozycja": round(min(pozycja, dlugosc) if dlugosc > 0 else 0, 1), "dlugosc": round(max(0, dlugosc), 1),
                "okladka": id_okladki,
            }

    async def _wczytaj_okladke(self, miniatura):
        if miniatura is None:
            self._okladka = (None, None, None)
            return None
        strumien = await miniatura.open_read_async()
        rozmiar = min(strumien.size, MAKS_OKLADKA)
        bufor = Buffer(rozmiar)
        await strumien.read_async(bufor, rozmiar, InputStreamOptions.READ_AHEAD)
        bajty = bytearray(bufor.length)
        DataReader.from_buffer(bufor).read_bytes(bajty)
        bajty = bytes(bajty)
        if not bajty:
            self._okladka = (None, None, None)
            return None
        typ = strumien.content_type or ("image/png" if bajty[:4] == b"\x89PNG" else "image/jpeg")
        ident = hashlib.sha1(bajty).hexdigest()[:12]
        self._okladka = (ident, bajty, typ)
        return ident

    # --- dla serwera HTTP ------------------------------------------------------
    def stan(self):
        with self._blokada:
            return dict(self._stan)

    def okladka(self):
        """(bajty, typ) albo (None, None)."""
        _, bajty, typ = self._okladka
        return bajty, typ

    def steruj(self, polecenie):
        """play / nastepny / poprzedni / glosniej / ciszej / wycisz. Zwraca False dla nieznanego."""
        if polecenie in ("glosniej", "ciszej", "wycisz"):
            self._klawisz(polecenie)  # głos_czasunos_czasuć całego Windows: klawisze, jak na klawiaturze multimedialnej
            return True
        metody = {"play": "try_toggle_play_pause_async", "nastepny": "try_skip_next_async",
                  "poprzedni": "try_skip_previous_async"}
        if polecenie not in metody:
            return False
        if self._petla and self._menedzer:
            async def wykonaj():
                sesja = self._sesja()
                return bool(sesja and await getattr(sesja, metody[polecenie])())
            try:
                if asyncio.run_coroutine_threadsafe(wykonaj(), self._petla).result(timeout=2):
                    self._ostatni_utwor = None  # po zmianie utworu od razu nowa okładka
                    return True
            except Exception:
                pass
        self._klawisz(polecenie)
        return True
