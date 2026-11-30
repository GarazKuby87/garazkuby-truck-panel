# Zmiany / Changelog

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

**v0.1.2:** ⚙ menu to pick which buttons are shown (new: suspension, windows, lift axle, diff lock, horns, retarder,
cruise +/−); step-by-step start page; game detection outside Steam plus a "Choose folder" button; detects and fixes a
Windows firewall block that caused phone timeouts; suspension/window keys moved off Home, Delete and Num - (clashed with ReShade and MotionCab); CSRF/DNS-rebinding protection; fewer requests on weak Wi-Fi.
**v0.1.1:** parking brake and trailer buttons (hold to activate), portrait layout fixes.
**v0.1.0:** first release.
