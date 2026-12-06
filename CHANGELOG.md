# Zmiany / Changelog

## v0.1.3 (06.12.2026)

Wersja z Waszych próśb z komentarzy: więcej na jednym ekranie, muzyka, rozglądanie i autobusy.

### Nowe
- **Wszystko na jednym ekranie**: przyciski u góry, GPS z boku, wskaźniki w środku, muzyka i joystick w rogu. Bez przełączania.
- **Menu Dostosuj** (zamiast koła zębatego ⚙): włączasz i wyłączasz moduły (GPS, wskaźniki, multimedia, rozglądanie),
  przenosisz multimedia na lewą stronę, wybierasz przyciski i **kolor każdego przycisku**.
- **Własne przyciski**: dowolny klawisz albo skrót do 3 klawiszy (np. `Ctrl`+`F15`), pod mody, Stream Decka i co tylko chcesz.
- **Muzyka z Windows**: tytuł, wykonawca, okładka i postęp z tego, co gra na PC (Spotify, YouTube w przeglądarce, Media Player…),
  pauza, następny, poprzedni. Działa też wtedy, gdy gra nie jest na wierzchu.
- **Radio w grze** zamiast muzyki z PC: stacje ◀ ▶ i głośność (`PgUp`/`PgDn`, `Ctrl`+`PgUp`/`PgDn`).
- **Joystick do rozglądania**: kciukiem obracasz głowę w kabinie, puszczasz i widok wraca na wprost. Czułość w Dostosuj.
- **Spalanie chwilowe** (gra podaje tylko średnie): liczone z ostatnich ~250 m. Do wyboru chwilowe, średnie albo oba.
- **Czas dojazdu „w realu”**: ile prawdziwych minut zostało do celu, a nie tylko czas w grze.
- **COACHES** (autobusy, DLC Coaches): trzecia pozycja obok ETS 2 / ATS. Na wierzchu Drzwi, Ręczny, Przyklęk, Poziom
  i Światło wnętrza. Drzwi i światło są pod `F13`/`F14`, przypisanie opisane w README.
  Nie mieliśmy jeszcze jak tego sprawdzić w autobusie, dajcie znać w komentarzach, czy działa.
- Przycisk **Wycentruj** przy joysticku (domyślnie ukryty, włączysz w Dostosuj → Rozglądanie):
  kamera na wprost albo klawisz centrowania head trackingu (`Scroll Lock` / `F15`, np. opentrack, TrackIR).

### Poprawione
- **Zapora: „Napraw” i nic dalej** (zgłoszenie widza): panel czekał za krótko na okienko Windows. Teraz sprawdza
  co 3 s przez półtorej minuty i mówi, jeśli w okienku kliknięto „Nie”.
- Przycisk na przytrzymanie (zawieszenie, klakson) nie zostanie wciśnięty na zawsze, gdy Wi-Fi zgubi moment puszczenia:
  komputer puszcza klawisz sam po 15 s.
- Tryb demo nie zapisuje już udawanych stanów przycisków (wcześniej po demo panel mógł pokazywać np. włączony silnik bez gry).
- Kafel muzyki nie gubi tytułu po zmianie układu, a przyciski muzyki i joystick nie wychodzą poza kafel na małych ekranach
  i w przeglądarce bez pełnego ekranu.
- Widok w pionie: więcej miejsca na GPS i wskaźniki, okrągły joystick.

### Dla programistów
- Nowy `app/media.py`: Windows GlobalSystemMediaTransportControls przez pakiety `winrt-*` (bez nich panel działa, tylko bez tytułu i okładki).
- Nowe trasy: `GET /media`, `GET /okladka`, `POST /media`, `POST /patrz`, `/coaches`. Ustawienia panelu w `localStorage` pod `panel013`
  (stary wybór przycisków przenosi się sam).
- `zbuduj.bat` instaluje pakiety winrt i dodaje je do exe.

---

## v0.1.2 (29.11.2026)

Poprawki po zgłoszeniach widzów: panel nie znajdował gry, a u części osób telefon nie mógł się połączyć.

### Nowe
- **Koło zębate ⚙** w stopce panelu: sam wybierasz, które przyciski widać. Wybór zapamiętuje telefon, osobno dla ETS 2 i ATS.
  Światła, kierunki, awaryjne, kogut, zapłon i silnik są zawsze.
- Nowe przyciski do włączenia w ⚙:
  - **Zawieszenie**: przód i tył w górę/w dół, reset,
  - **Szyby**: lewa i prawa, otwórz/zamknij,
  - **Dodatki**: podnoszona oś, blokada mostu, klakson, klakson pneumatyczny, retarder +/−, tempomat +/−.

  Zawieszenie i szyby nie mają w grze domyślnych klawiszy, trzeba je raz przypisać (tabela w README).
- **Strona startowa w 5 krokach** (Gra, Wtyczka, Zapora, Telefon, Graj): zielony = zrobione, pomarańczowa ramka = co teraz.
  Do tego rozwijana tabela klawiszy i „Coś nie działa?”.

### Poprawione
- **Wykrywanie gry.** Wcześniej panel szukał tylko w Steamie. Teraz sprawdza też rejestr Windows (wersje spoza Steama),
  typowe foldery na wszystkich dyskach i folder uruchomionej gry (wystarczy raz ją odpalić).
- **Wskaż folder**: gdy gry nie znajdzie, możesz wskazać folder ręcznie. Działa też wskazanie `bin\win_x64`.
  Okno wyboru otwiera się na wierzchu.
- **Telefon nie łączy się / przekroczenie czasu**: strona startowa wykrywa, że Windows zablokował program
  (po zamknięciu okienka „Zezwolić na dostęp?”), a przycisk **Napraw** zdejmuje blokadę.
  Pod kodem QR widać też inne adresy komputera (przy VPN albo kartach wirtualnych).
- Czytelny komunikat, gdy Windows nie pozwala skopiować wtyczki (uruchom jako administrator albo sprawdź antywirus).
- Panel na telefonie nie zasypuje komputera zapytaniami przy słabym Wi-Fi.
- README: co zrobić, gdy zapłon z panelu nie działa przy podłączonej kierownicy ze stacyjką.
- Nowe klawisze zawieszenia i szyb, bo stare gryzły się z ReShade i MotionCab: zawieszenie przód ▲ `Num 1` (było `Home`, menu ReShade),
  tył ▼ `Num 2` (było `Delete`, okno SPF), szyba lewa ▲ `Num 3`, szyba prawa ▼ `F1` (było `Num -`, zoom MotionCab).

### Bezpieczeństwo
- Inna strona otwarta w przeglądarce nie może już wysyłać poleceń do panelu (ochrona przed CSRF i DNS rebinding).
- Limit wielkości zapytań do serwera.

### Dla programistów
- `profile.json` jest wczytywany ponownie tylko po zmianie pliku, a nie przy każdym stuknięciu.
- Porządki w `serwer.py`: deklaracje WinAPI w jednym miejscu, bez powtórzonego kodu, krótsze komentarze.

---

## v0.1.1 (27.11.2026)
- Przyciski **Ręczny** i **Naczepa**, oba na przytrzymanie, żeby nie włączyć ich przypadkiem.
- Równe rzędy przycisków i poprawiony kafel GPS w widoku pionowym.

## v0.1.0 (26.11.2026)
- Pierwsze wydanie: panel ETS 2 i ATS w przeglądarce telefonu, telemetria z gry, kod QR, przełącznik PL/EN,
  jednostki amerykańskie w ATS, instalacja wtyczki i reguły zapory ze strony startowej.

---

## English summary

**v0.1.3:** everything on one screen; **Customize** menu (modules on/off, button colors, your own buttons with any key or shortcut);
**music from Windows** (Spotify, YouTube…: title, cover, play/pause/next/previous) or the in-game radio; **look-around joystick**;
instant fuel consumption; ETA in real-world minutes; **COACHES** profile for buses (doors `F13`, interior light `F14`, kneel, level; not yet
tested on a bus, feedback welcome); optional Recenter button; firewall "Fix" now waits for the Windows prompt; held keys are released
automatically after 15 s if the phone loses the release; demo mode no longer overwrites saved button states; layout fixes for small screens and portrait.
**v0.1.2:** ⚙ menu to pick which buttons are shown (new: suspension, windows, lift axle, diff lock, horns, retarder,
cruise +/−); step-by-step start page; game detection outside Steam plus a "Choose folder" button; detects and fixes a
Windows firewall block that caused phone timeouts; suspension/window keys moved off Home, Delete and Num - (clashed with ReShade and MotionCab); CSRF/DNS-rebinding protection; fewer requests on weak Wi-Fi.
**v0.1.1:** parking brake and trailer buttons (hold to activate), portrait layout fixes.
**v0.1.0:** first release.
