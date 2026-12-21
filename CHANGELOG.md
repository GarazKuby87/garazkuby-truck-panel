# Zmiany / Changelog

## v0.9.0 (grudzień 2026)

GPS z prawdziwą mapą i nawigacją, zbudowany z plików Twojej gry, i kod QR z kluczem. Duży krok w stronę wersji 1.0.

### Nowe
- **Mapa GPS** w kaflu GPS albo na cały ekran: drogi, skrzyżowania, miasta, firmy, stacje, parkingi i serwisy z Twojej gry
  (z Twoimi DLC). Widok 2D/3D, obrót z jazdą albo północ, tryb nocny, przybliżenie BLISKO / ŚREDNIO / DALEKO.
- **Nawigacja zakręt po zakręcie**: fioletowa trasa i zielony pasek z następnym manewrem do firmy ze zlecenia
  albo do **celu ustawionego na mapie w grze** (swobodna jazda, cel czytany z zapisu gry). Przelicza się po zjechaniu z trasy.
- **Budowa mapy jednym przyciskiem** na stronie startowej (krok 3, ok. 3-4 min na grę) z paskiem postępu.
  Panel sam zauważa aktualizację gry albo DLC i podpowiada, żeby zbudować mapę od nowa.
- **Cały panel albo sam GPS**: przy pierwszym otwarciu na telefonie czy tablecie wybierasz, co pokazuje to urządzenie.
  Np. tablet z przyciskami i telefon z samą nawigacją. Zmiana w Dostosuj → GPS albo przyciskiem ⇄ na mapie.
- **Każdy przycisk da się ukryć** (prośba z komentarzy: kierunkowskazy na kierownicy). Światła, kierunki, awaryjne, kogut,
  zapłon i silnik są tylko domyślnie włączone.
- **GPS na stream**: Źródło przeglądarki w OBS `/gps?obs` (bez przycisków, ustawienia z adresu).
- **Kod QR z kluczem**: tylko telefon albo tablet, który zeskanował kod, może sterować grą i widzieć dane z gry.
  Obcy w tej samej sieci (hotel, akademik, praca) zobaczy tylko prośbę o zeskanowanie kodu. Przycisk na stronie startowej
  „Odłącz wszystkie telefony i tablety” robi nowy klucz.
- **Sam GPS na starszym, wąskim telefonie**: przyciski mapy mieszczą się w jednym rzędzie, a w 3D na pełnym ekranie
  mapa nie ucina się już czarnym pasem pod ciężarówką (sprawdzone na Motoroli One).
- Strona startowa: kafelek „Panel jest darmowy i taki zostanie” z linkami do subskrypcji na YouTube i do Tipply.

### Ważne
- **Po aktualizacji każde urządzenie raz skanuje nowy kod QR** (stary adres bez klucza pokaże instrukcję).
  Skrót na ekranie głównym usuń i dodaj na nowo po zeskanowaniu.
- Paczka ma teraz folder `gps\` (przenośny Node.js i narzędzia map). Rozpakuj **cały** zip, nie tylko exe.
- Silnik trasy działa w tle tylko podczas gry i zajmuje ok. 1,5 GB RAM; na słabszym komputerze wyłączysz go przełącznikiem
  „Licz trasę i zakręty” (zostaje sama mapa).
- Mapy i dane gry nie wychodzą z Twojego komputera.
- Zamknięcie czarnego okna zamyka też budowę mapy i silnik trasy (nic nie zostaje w tle).
- Własne przyciski nie wyślą już skrótów Windows (`Alt`+`F4`, `Alt`+`Tab`, `Ctrl`+`Esc`).

### Znane ograniczenia
- Brak dróg z modów map (ProMods itp.) i ze stref eventów. Ronda bywają opisane jako zwykłe skrzyżowanie.
- Cel zmieniony na mapie w grze w trakcie jazdy panel łapie przy najbliższym autozapisie (albo od razu po zapisie gry: szybki zapis, domyślnie `F6`, albo Esc → Zapisz grę).
- Trasę liczy panel, więc może się różnić od trasy z nawigacji w grze.
- **Radio w grze**: gra nie podaje, czy radio gra ani jaka stacja leci, więc panel pokazuje stan „wg panelu”
  (włącznik w kaflu radia i przycisk RADIO w kabinie mają wspólny stan) i potwierdza każde kliknięcie („▶ Następna stacja”).
  Jeśli radio włączysz klawiszem na klawiaturze, panel o tym nie wie: stuknij włącznik raz, żeby się zgadzało.

### Dla programistów
- Klucz: `%LOCALAPPDATA%\GarazKubyTruckPanel\klucz.txt`, nagłówek `X-Panel-Klucz` albo `?k=`; localhost (ten PC, OBS, USB) bez klucza.
- `app/gps.py`: budowa mapy (parser → mapa → eksport → graf) i silnik trasy uruchamiany przy grze.
- `gps/`: `eksport-mapy.mts`, `gk-nawigator.mts` (na nawigatorze truckermudgeon/maps), `gk-zapis.mts` (zapis gry: ScsC/BSII/SiiNunit),
  `spakuj-gps.mjs` (esbuild do paczki). Całe wydanie: `zrob-wydanie.bat <wersja>`.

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
