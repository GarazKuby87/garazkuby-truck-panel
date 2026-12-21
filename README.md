# Garaż Kuby Truck Panel (ETS 2 / ATS)

**Darmowy panel na telefon albo tablet do Euro Truck Simulator 2 i American Truck Simulator.**
Przyciski jak w kabinie (światła, kierunki, awaryjne, zapłon, silnik, hamulce, naczepa, tempomat, kamera, radio),
deska z danymi prosto z gry i **mapa GPS z nawigacją zakręt po zakręcie**, zbudowana z plików Twojej gry.

Na telefonie nic nie instalujesz: panel działa w zwykłej przeglądarce (Chrome, Brave, Safari).

**🎬 [Instalacja krok po kroku na YouTube](https://youtu.be/JBZ3biccBOA)** · **[Wszystkie filmy o panelu](https://www.youtube.com/@garazKuby)** · **[▶ Subskrybuj](https://www.youtube.com/@garazKuby?sub_confirmation=1)** · **[☕ Postaw kawę](https://tipply.pl/@garazkuby)** · **[💬 Discord](https://discord.gg/2VcKmcDTuc)**

> Panel jest darmowy i taki zostanie. Robię go sam po godzinach w garażu, a nowe wersje powstają z Waszych komentarzy na YouTube.
> Sub albo kawa to dla mnie sygnał, że warto robić dalej. 🚛

![Panel z mapą GPS (ATS)](podglad/panel_mapa.png)

| Sam GPS na tablecie (3D) | Sam GPS na telefonie | Tryb nocny |
|---|---|---|
| ![GPS w 3D](podglad/gps_3d.png) | ![GPS na telefonie](podglad/gps_telefon.png) | ![GPS nocą](podglad/gps_noc.png) |

| ETS 2 | COACHES (autobusy) | Menu Dostosuj |
|---|---|---|
| ![Panel w ETS 2](podglad/ets2.png) | ![Panel COACHES](podglad/coaches.png) | ![Menu Dostosuj](podglad/dostosuj.png) |

*A free phone/tablet dashboard for ETS 2 and ATS: cab switches, live telemetry and a turn-by-turn GPS built from your own game files. [English below](#english).*

---

## 🆕 Co nowego w wersji 0.9

To największa aktualizacja od początku i duży krok w stronę wersji 1.0:

- **🗺️ GPS z prawdziwą mapą.** Drogi, miasta, firmy i stacje z **Twojej** gry, razem z Twoimi DLC. Trasa i zakręty do firmy
  ze zlecenia albo do miejsca, które zaznaczysz na mapie w grze (także w swobodnej jeździe).
- **📱 Cały panel albo sam GPS.** Na każdym urządzeniu wybierasz, co ma pokazywać. Np. tablet z przyciskami przy kierownicy,
  a telefon z nawigacją przy szybie.
- **🔑 Kod QR z kluczem.** Grą sterują tylko Twoje telefony i tablety, nikt obcy w tej samej sieci.
- **👁️ Każdy przycisk da się ukryć**, także kierunkowskazy (dla tych, co mają je na kierownicy).

Wszystkie zmiany: [CHANGELOG](CHANGELOG.md).

> **Aktualizujesz ze starszej wersji?** Rozpakuj nowy zip (stary folder możesz skasować), uruchom TruckPanel.exe,
> zbuduj mapę GPS (krok 3) i **raz zeskanuj nowy kod QR** każdym telefonem i tabletem. Stary adres bez klucza pokaże,
> co zrobić. Ustawienia przycisków zostają w telefonie.

---

## ⬇️ Pobierz

### [Pobierz Garaz-Kuby-Truck-Panel.zip](https://github.com/GarazKuby87/garazkuby-truck-panel/releases/latest/download/Garaz-Kuby-Truck-Panel.zip)

Wszystkie wersje: [Releases](https://github.com/GarazKuby87/garazkuby-truck-panel/releases)

**Potrzebne:**
- komputer z Windows 10 lub 11,
- ETS 2 i/lub ATS (Steam albo wersja spoza Steama),
- telefon albo tablet w **tej samej sieci Wi-Fi** co komputer.

**Do GPS dodatkowo** (GPS jest opcjonalny, panel działa i bez niego):
- ok. 700 MB wolnego miejsca na dysku na każdą grę,
- ok. 5 GB wolnego RAM-u **tylko na czas budowy mapy** (3-4 min). Masz 8 GB? Zamknij na ten czas grę,
- ok. 1,5 GB RAM-u w trakcie gry na liczenie trasy. Na słabszym komputerze wyłączysz samo liczenie trasy, mapa zostanie.

---

## 🛠️ Instalacja krok po kroku

Cała instalacja to jedna strona w przeglądarce na komputerze. Robisz kroki od góry: **pomarańczowa ramka** pokazuje,
co teraz, a **zielony ptaszek**, że gotowe.

<img src="podglad/start.png" alt="Strona startowa: kroki od góry, po prawej kod QR" width="480" align="right">

### 1. Rozpakuj i uruchom
1. Rozpakuj **cały** pobrany plik `.zip`, np. do folderu Pobrane. Folder `gps` musi zostać obok `TruckPanel.exe`.
2. Uruchom **TruckPanel.exe**.
3. Windows może pokazać niebieskie okno **„System Windows ochronił ten komputer”** (SmartScreen).
   To normalne przy nowych programach bez płatnego certyfikatu. Kliknij **Więcej informacji → Uruchom mimo to**.
4. Jeśli Windows zapyta o dostęp do sieci, zezwól. Telefon łączy się z panelem przez Twoje Wi-Fi.
5. Otworzy się czarne okno programu i strona startowa w przeglądarce.
   **Nie zamykaj czarnego okna**, dopóki grasz. Zamknięcie go wyłącza panel.

### 2. Gra i wtyczka
1. Panel sam szuka gry (Steam, inne sklepy, wszystkie dyski). Nie znalazł? Kliknij **Wskaż folder** i wybierz folder gry,
   czyli ten, w którym jest folder `bin`.
2. Przy wtyczce kliknij **Zainstaluj** przy swojej grze. **Gra musi być wtedy wyłączona.**
3. Przy pierwszym uruchomieniu gry pojawi się pytanie o **zaawansowane funkcje SDK**. Kliknij **OK**.
   Bez tego panel nie dostanie danych z gry.

### 3. Zbuduj mapę GPS (opcjonalnie, 3-4 min)
1. Przy swojej grze kliknij **Zbuduj mapę**. Gra może być wyłączona.
2. Pasek pokazuje postęp. W tym czasie spokojnie rób kolejne kroki.
3. Gdy gra albo DLC dostaną aktualizację, strona podpowie **Zbuduj od nowa**: nowe drogi trafią na mapę.

Dlaczego mapy nie ma w paczce? Bo to pochodna plików gry SCS, więc każdy buduje ją u siebie, ze swoich DLC.
Nie chcesz GPS? Kliknij **pomiń**.

### 4. Wpuść telefon przez zaporę Windows
Kliknij **Dodaj regułę** i potwierdź okienko Windows (**Tak**). Reguła wpuszcza tylko urządzenia z Twojej sieci domowej.

### 5. Zeskanuj kod QR telefonem albo tabletem
1. Telefon w tym samym Wi-Fi co komputer, nie na danych komórkowych.
2. Zeskanuj aparatem **kod QR** z prawej strony. Panel otworzy się w przeglądarce.
3. Wskazówka: w menu przeglądarki wybierz **„Dodaj do ekranu głównego”**. Panel będzie się otwierał jak aplikacja.

<br clear="right">

Za pierwszym razem panel zapyta, **co ma pokazywać to urządzenie**:

![Wybór: cały panel albo sam GPS](podglad/wybor.png)

- **Cały panel:** przyciski, wskaźniki, muzyka i mapa razem. Na tablet przy kierownicy.
- **Sam GPS:** mapa z nawigacją na cały ekran. Na drugi telefon albo uchwyt przy szybie.

Każde urządzenie pamięta swój wybór. Zmienisz go w **Dostosuj → GPS** albo przyciskiem **⇄** na mapie.
Na górze panelu przełączysz język **PL / EN** i pełny ekran.

### 6. Graj
1. Uruchom ETS 2 albo ATS. Panel sam rozpozna grę (w ATS pokazuje mile, galony, °F i dolary).
2. Przyciski działają, gdy **okno gry jest aktywne** na komputerze (kliknij w grę).
3. Panel sam dopasowuje się do ekranu: telefon, tablet, poziomo albo pionowo.

---

## 🔑 Kod QR z kluczem, czyli kto może sterować Twoją grą

Kod QR ze strony startowej ma w sobie **klucz**, czyli 8 losowych znaków. Telefon zapamiętuje go przy skanowaniu.
Grą sterują i dane z gry widzą **tylko urządzenia, które zeskanowały kod**.

Po co? Panel słucha w sieci, do której jest podłączony komputer. W domu to tylko Twoje urządzenia, ale w hotelu, akademiku
czy w pracy w tej samej sieci są obcy. Bez klucza zobaczą tylko to:

<img src="podglad/bez_klucza.png" alt="Ekran: to urządzenie nie jest połączone z panelem" width="260">

- **Zgubiłeś telefon albo ktoś zeskanował kod bez pytania?** Na stronie startowej kliknij
  **Odłącz wszystkie telefony i tablety**. Powstanie nowy klucz, a Twoje urządzenia zeskanują nowy kod.
- **Ten komputer, OBS i kabel USB** klucza nie potrzebują: łączą się z samym komputerem, nie przez sieć.
- Klucz jest zapisany w `%LOCALAPPDATA%\GarazKubyTruckPanel\klucz.txt`.

---

## ⌨️ Jednorazowo: przypisz kilka klawiszy w grze

Przyciski panelu naciskają klawisze w grze. Większość to domyślne klawisze, ale kilka akcji nie ma domyślnego klawisza.
W grze wejdź w **Opcje → Sterowanie**, znajdź akcję i przypisz klawisz:

| Przycisk w panelu | Akcja w grze | Klawisz |
|---|---|---|
| Zapłon | Elektryka / zapłon (*Electricity / ignition*) | `\` (klawisz **nad Enterem**, z `\|`, nie `/`) |
| Hamulec silnikowy | Hamulec silnikowy: przełącz (*Engine brake toggle*) | `J` |
| Kamera | Przełączanie kamer (*Cycle cameras*) | `9` |
| Wznów (tempomat) | Tempomat: wznów (*Cruise control resume*) | `/` |
| Radio | Radio (*Radio*) | `F8` |
| Radio w grze na panelu: stacja ◀ / ▶ | Poprzednia / następna stacja (*Previous / Next radio station*) | `PgUp` / `PgDn` |
| Radio w grze na panelu: głośność − / + | Radio: ciszej / głośniej (*Radio volume down / up*) | `Ctrl`+`PgDn` / `Ctrl`+`PgUp` |
| COACHES: Drzwi | Otwieranie i zamykanie drzwi wejściowych (*Open and close entrance doors*) | `F13` * |
| COACHES: Światło wnętrza | Oświetlenie kabiny (*Cabin light*) | `F14` * |

\* `F13` i `F14` są poza zwykłą klawiaturą, więc nie gryzą się z niczym. Jak je przypisać: w **Opcje → Sterowanie** kliknij pole akcji,
a potem stuknij przycisk **Drzwi** / **Światło wnętrza** na panelu (COACHES): panel sam wciśnie klawisz.

**COACHES (autobusy, DLC Coaches):** trzecia pozycja u góry panelu obok ETS 2 / ATS. Na wierzchu przyciski autobusu:
Drzwi, Ręczny, Przyklęk (przód w dół, trzymaj), Poziom (reset zawieszenia) i Światło wnętrza. Drzwi otwierają się tylko na postoju.
Działa w tej grze, która jest uruchomiona (jednostki też z niej).

Przycisk **Silnik** to rozruch (`E`, domyślny klawisz gry). Silnik gaśnie, gdy wyłączysz **Zapłon**.
**Ręczny** (`Spacja`) i **Naczepa** (`T`, podepnij/odepnij) to domyślne klawisze gry. Oba działają po **przytrzymaniu** (ok. pół sekundy, na dole przycisku rośnie pasek), żeby przypadkowe puknięcie w trasie nic nie zrobiło.

**Masz kierownicę albo panel przycisków (PXN, Moza, Fanatec, Thrustmaster...)?**
Gdy w grze przypisujesz akcję do przycisku kierownicy, gra często usuwa przy tym klawisz z klawiatury.
Wtedy ten przycisk w panelu przestaje działać. Rozwiązanie: w **Opcje → Sterowanie** dopisz klawisz
w drugim (alternatywnym) polu tej akcji. Przycisk na kierownicy zostaje.

---

## ⚙️ Dostosuj panel pod siebie

Na dole panelu jest przycisk **Dostosuj**. W nim:
- **Układ:** włączasz i wyłączasz GPS, wskaźniki, multimedia i joystick. Wyłączony moduł oddaje miejsce sąsiadom.
  Multimedia i joystick możesz przenieść na lewą stronę.
- **Przyciski:** zaznaczasz, które chcesz widzieć. **Każdy da się ukryć** (światła, kierunkowskazy, awaryjne, kogut, zapłon i silnik
  są tylko domyślnie włączone). Możesz też dołożyć np. **zawieszenie**, **szyby**, oś, blokadę mostu, klakson, retarder
  i zmianę prędkości tempomatu. Każdemu przyciskowi wybierasz **kolor**.
- **Własne przyciski:** dowolny klawisz albo skrót (do 3 klawiszy, np. `Ctrl`+`F15`), np. pod mody albo Stream Decka.
  Skrótów Windows (`Alt`+`F4`, `Alt`+`Tab`, `Ctrl`+`Esc`) panel nie wyśle, żeby przypadkiem nie zamknąć gry.
- **GPS:** mapa w kaflu GPS (albo sam tekst z celem), czas „w realu”, przełączenie urządzenia na **sam GPS**.
- **Wskaźniki:** które kafle pokazać, spalanie chwilowe / średnie / oba.
- **Multimedia:** muzyka z Windows albo radio w grze.
- **Rozglądanie:** czułość joysticka i opcjonalny przycisk **Wycentruj**.

Wszystko zapamiętuje telefon, przyciski osobno dla ETS 2, ATS i COACHES. Gdy wybierzesz dużo przycisków, panel sam układa je ciaśniej.

### 🎵 Muzyka z Windows albo radio w grze
Kafel **Muzyka z Windows** pokazuje, co gra na komputerze (Spotify, YouTube w przeglądarce, Windows Media Player i inne):
tytuł, wykonawcę, okładkę i postęp, a przyciski pauzują i przełączają utwory. Działa też wtedy, gdy gra nie jest na wierzchu.
W **Dostosuj → Multimedia** przełączysz go na **radio w grze** (stacje i głośność, klawisze w tabeli wyżej).

### 🕹️ Joystick do rozglądania
Przesuń kciukiem, a głowa w kabinie obróci się w tę stronę (panel porusza myszką). Puść, a widok wróci na wprost.
Dla każdego, kto nie ma TrackIR-a ani myszki przy kierownicy.

### Dodatkowe przyciski
Część dodatków ma domyślny klawisz w grze i działa od razu: **Oś** `U`, **Blokada mostu** `V`, **Klakson** `H`,
**Pneumatyczny** `N`, **Retarder +/−** `;` i `'`, **Tempo +/−** `.` i `,`.
Zawieszenie i szyby nie mają domyślnych klawiszy, więc przypisz je raz w **Opcje → Sterowanie**:

| Przycisk w panelu | Akcja w grze | Klawisz |
|---|---|---|
| Zawieszenie: Przód ▲ / ▼ | Zawieszenie przednie w górę / w dół (*Front suspension up / down*) | `Num 1` / `End` |
| Zawieszenie: Tył ▲ / ▼ | Zawieszenie tylne w górę / w dół (*Rear suspension up / down*) | `Insert` / `Num 2` |
| Zawieszenie: Reset | Zawieszenie: reset (*Suspension reset*) | `-` (minus obok zera) |
| Szyby: Lewa ▼ / ▲ | Lewe okno: otwórz / zamknij (*Left window open / close*) | `Num 0` / `Num 3` |
| Szyby: Prawa ▼ / ▲ | Prawe okno: otwórz / zamknij (*Right window open / close*) | `F1` / `Num +` |

Przyciski zawieszenia i szyb działają **dopóki trzymasz palec**, jak w ciężarówce.
Klawisze są dobrane tak, żeby nie gryzły się z ReShade (menu pod `Home`) ani z MotionCab/SPF.

---

## 🗺️ GPS z nawigacją

- **Mapa jedzie razem z ciężarówką.** Widok 2D albo 3D (kamera nisko za ciężarówką), obrót z jazdą albo północ u góry,
  tryb nocny, przybliżenie BLISKO / ŚREDNIO / DALEKO (przy większej prędkości mapa sama się oddala).
- **Trasa i zakręty:** fioletowa linia i zielony pasek „za 300 m w prawo”, a tuż przed zakrętem także następny manewr. Prowadzi do:
  - **firmy ze zlecenia**, także gdy zlecenie było wzięte, zanim włączyłeś panel,
  - **miejsca zaznaczonego na mapie w grze** w swobodnej jeździe. Gra nie podaje go w telemetrii, więc panel czyta je
    z ostatniego zapisu gry (tylko czyta, niczego w zapisie nie zmienia). Po ustawieniu albo zmianie celu zapisz grę: `F6`
    (szybki zapis) albo **Esc → Zapisz grę** (działa zawsze, nawet gdy szybki zapis masz pod innym klawiszem). Autozapis gry też zadziała, ale dopiero po kilku minutach.
- **Zjedziesz z trasy?** Policzy się od nowa. Po dostawie trasa znika.
- Na dole: cel, kilometry, czas w grze i „w realu”, zarobek ze zlecenia.

**Warto wiedzieć:**
- Trasę liczy panel, nie gra, więc czasem może wybrać inną drogę niż nawigacja w grze.
- Brak dróg z modów map (ProMods itp.) i ze stref eventów. Ronda bywają opisane jako zwykłe skrzyżowanie.
- Silnik trasy włącza się sam, gdy uruchomisz grę, i wyłącza minutę po jej zamknięciu.

**📺 GPS na streamie:** w OBS dodaj **Źródło przeglądarki** z adresem `http://localhost:8765/gps?obs&3d=1&zoom=1`
(bez przycisków). Opcje w adresie: `zoom=0..2`, `3d=0/1`, `noc=0/1`, `polnoc=1`.

---

## ❓ Coś nie działa?

Nie ma tu Twojego problemu? Napisz na **[Discordzie Garaż Kuby](https://discord.gg/2VcKmcDTuc)** albo w komentarzu pod filmem.

| Problem | Co zrobić |
|---|---|
| Na telefonie: **„To urządzenie nie jest połączone z panelem”** | Zeskanuj kod QR ze strony startowej jeszcze raz. Masz skrót na ekranie głównym ze starszej wersji? Usuń go i dodaj na nowo po zeskanowaniu. |
| Strona na telefonie ładuje się i kończy „przekroczeniem czasu” | Telefon nie dociera do komputera. 1) Przy zaporze ma być „gotowe”, a przy „Windows blokuje program” kliknij **Napraw**. 2) Antywirus z własną zaporą (ESET, Norton, Bitdefender, Kaspersky, Avast, AVG): zezwól w nim na TruckPanel.exe. 3) Wyłącz VPN. 4) Spróbuj innego adresu spod kodu QR. 5) Sieć gościnna i „izolacja klientów” (AP isolation) w routerze blokują połączenia między urządzeniami. |
| Przy grze „gra nie znaleziona” | Kliknij **Wskaż folder** i wybierz folder gry (ten z folderem `bin`) albo wgraj wtyczkę [ręcznie](#instalacja-wtyczki-bez-programu). |
| Zainstaluj pokazuje błąd zapisu | Uruchom TruckPanel.exe prawym przyciskiem: **Uruchom jako administrator**. Zapis może też blokować antywirus (np. „Kontrolowany dostęp do folderów” w Windows Defender). |
| Panel się otwiera, ale nie ma danych z gry | Wtyczka niezainstalowana albo w grze nie kliknięto **OK** przy pytaniu o SDK. Zainstaluj wtyczkę i uruchom grę ponownie. |
| Przyciski nic nie robią | Kliknij w okno gry, żeby było aktywne. Sprawdź klawisze z tabeli powyżej. |
| Działa wszystko poza jednym przyciskiem | Masz tę akcję na kierownicy i gra skasowała klawisz: dopisz go w drugim polu. |
| Zapłon z panelu nie działa przy podłączonej kierownicy | Stacyjka w kierownicy (np. PXN) to przełącznik, który cały czas „trzyma” zapłon. Wtedy gra słucha jej, a nie klawisza. |
| Budowa mapy kończy się błędem | Zamknij grę i inne duże programy (budowa potrzebuje ok. 5 GB RAM) i kliknij jeszcze raz. Szczegóły są w pliku `%LOCALAPPDATA%\GarazKubyTruckPanel\gps\budowa-ats.log` (albo `budowa-ets2.log`). |
| GPS pokazuje mapę, ale bez trasy | Sprawdź, czy na stronie startowej jest zaznaczone **Licz trasę i zakręty**. Cel z mapy w grze: zapisz grę, szybkim zapisem (domyślnie `F6`) albo w menu Esc → Zapisz grę. Celu w strefie eventu albo na drodze z moda panel nie zna. |
| Zamknąłem stronę startową | Wejdź w przeglądarce na `http://localhost:8765/start` albo uruchom TruckPanel.exe ponownie. |
| Antywirus blokuje TruckPanel.exe | To fałszywy alarm, częsty przy programach spakowanych PyInstallerem. Kod jest w tym repozytorium, możesz go przejrzeć albo zbudować exe sam (niżej). |
| VirusTotal pokazuje kilka wykryć | Kilka z ok. 70 silników (zwykle mniejsze, oceniające heurystyką/AI) oznacza TruckPanel.exe, a duże (Microsoft, Avast, BitDefender, Avira, ClamAV) pokazują czysto. Powody: exe spakowany PyInstallerem, bez płatnego podpisu, a do tego szuka gry w rejestrze, kopiuje wtyczkę DLL do folderu gry i dodaje regułę zapory. Nie ufasz? Przejrzyj kod, zbuduj exe sam albo uruchom `python app/serwer.py`. |

### Instalacja wtyczki bez programu
1. Pobierz [scs-telemetry.dll](https://github.com/GarazKuby87/garazkuby-truck-panel/raw/main/app/wtyczka/scs-telemetry.dll).
2. Otwórz folder gry. W Steamie: prawy klik na grze → **Zarządzaj → Przeglądaj pliki lokalne**.
3. Wejdź w `bin\win_x64` i utwórz tam folder `plugins`, jeśli go nie ma. Wrzuć do niego `scs-telemetry.dll`.
4. Uruchom grę i przy pytaniu o **zaawansowane funkcje SDK** kliknij **OK**.

### Połączenie kablem USB (opcjonalnie, Android)
Zamiast Wi-Fi możesz podłączyć telefon z Androidem kablem. Potrzebne:
- włączone **debugowanie USB** w telefonie: [instrukcja Google](https://developer.android.com/studio/debug/dev-options?hl=pl),
- `adb\adb.exe` w folderze obok TruckPanel.exe ([Android SDK Platform Tools](https://developer.android.com/tools/releases/platform-tools)).

Wtedy panel działa w telefonie pod adresem `http://localhost:8765`, bez klucza.

### Jak usunąć panel całkiem
Usuń folder z rozpakowanym panelem, folder `%LOCALAPPDATA%\GarazKubyTruckPanel` (mapy GPS, klucz i ustawienia, ok. 0,7 GB na grę)
oraz wtyczkę `scs-telemetry.dll` z `bin\win_x64\plugins` w folderze gry. Regułę zapory „Panel ETS2 ATS” usuniesz w Zaporze Windows.

---

## 🤓 Dla ciekawskich: jak to jest zbudowane

W skrócie: na komputerze działa mały serwer, telefon wyświetla zwykłą stronę internetową, a mapa i trasa powstają z plików gry.
Wszystko zostaje u Ciebie: panel nic nie wysyła do internetu, nie ma kont ani reklam.

### Szkielet

```mermaid
flowchart LR
  subgraph PC["💻 Komputer z grą"]
    GRA["ETS 2 / ATS"] -->|"pamięć współdzielona<br>(wtyczka telemetrii)"| SRV
    SRV["TruckPanel.exe<br>serwer w Pythonie<br>port 8765"] -->|"SendInput<br>(klawisze, mysz)"| GRA
    PLIKI[("pliki gry .scs<br>+ Twoje DLC")] -->|"parser → generator<br>(raz, 3-4 min)"| MAPA[("mapa + graf dróg<br>%LOCALAPPDATA%")]
    ZAPIS[("zapis gry<br>game.sii")] -->|"cel z mapy w grze"| NAWI
    MAPA --> NAWI["silnik trasy<br>Node.js, port 8766<br>tylko podczas gry"]
    SRV -->|"pozycja"| NAWI
    NAWI -->|"trasa i manewry"| SRV
    WIN["Windows: co gra<br>(Spotify, YouTube…)"] --> SRV
  end
  SRV <-->|"Wi-Fi, HTTP + klucz z QR"| TEL["📱 telefon / tablet<br>przeglądarka"]
  SRV -->|"localhost"| OBS["🎥 OBS<br>/gps?obs"]
```

### Z czego jest zrobiony

| Część | Język i technologia | Co robi |
|---|---|---|
| `app/serwer.py` | **Python 3.12**, biblioteka standardowa + `ctypes` (Windows API) | serwer HTTP, czyta telemetrię, naciska klawisze, strona startowa, zapora, wtyczka, klucz |
| `app/gps.py` | **Python** | budowa mapy w tle (4 kroki z paskiem postępu), pilnowanie silnika trasy |
| `app/media.py` | **Python** + PyWinRT | „co teraz gra” w Windows i sterowanie odtwarzaczem |
| `app/www/*.html` | **HTML + CSS + czysty JavaScript**, bez frameworków | panel, GPS i strona startowa. Mapa rysowana na `<canvas>` w rytmie odświeżania ekranu, widok 3D z własnej perspektywy |
| `gps/*.mts` | **TypeScript** (Node.js 24) | silnik trasy, czytnik zapisu gry, eksport mapy dla telefonu |
| narzędzia map | **TypeScript + C/C++** (dodatki natywne) | [truckermudgeon/maps](https://github.com/truckermudgeon/maps): parser plików gry i generator |
| wtyczka telemetrii | **C++** | [RenCloud scs-sdk-plugin](https://github.com/RenCloud/scs-sdk-plugin): wystawia dane gry w pamięci współdzielonej |
| paczka | PyInstaller, esbuild, Batch, PowerShell | `TruckPanel.exe` i folder `gps\` z przenośnym Node.js |

Kod samego panelu to ok. 5 tys. linii: Python ok. 1,7 tys., strony ok. 2,5 tys., TypeScript ok. 0,8 tys.

### Skąd panel wie, co się dzieje w grze
SCS udostępnia w grze **SDK telemetrii**. Wtyczka RenCloud (`scs-telemetry.dll`) wkłada dane do **pamięci współdzielonej** Windows
(`Local\SCSTelemetry`). Serwer czyta z niej bajty pod znanymi przesunięciami: prędkość, paliwo, światła, pozycję, cel zlecenia.
Telefon pyta serwer kilka razy na sekundę, a mapa między odczytami sama dopowiada ruch, żeby jechała płynnie.

### Jak panel wciska klawisze
Przez funkcję Windows `SendInput` z **kodami skanowania**, czyli tak, jakby wciskała je prawdziwa klawiatura (gry często nie reagują
na same „wirtualne” klawisze). Klawisze idą tylko wtedy, gdy na wierzchu jest okno gry, i tylko z listy dozwolonych.
Joystick do rozglądania porusza myszą w ten sam sposób.

### Skąd jest mapa: parser truckermudgeon/maps
Pliki gry to archiwa `.scs` w formacie **HashFS**: zamiast nazw plików trzymają ich skróty **CityHash64**, a nowsza wersja
(HashFS v2) pakuje tekstury kompresją **GDeflate** (tą samą, której używa DirectStorage). Dlatego parser ma dwa malutkie dodatki
w C/C++: `cityhash.node` i `gdeflate.node`.

Parser napisał **truckermudgeon** (projekt open source na licencji GPL-3.0). Wyciąga z archiwów definicje dróg,
prefabów (gotowych skrzyżowań i zjazdów), miast i firm. Generator robi z nich dwie rzeczy:
- **mapę** (GeoJSON), którą panel odchudza do jednego pliku dla telefonu,
- **graf dróg**: węzły i połączenia z kierunkami jazdy i pasami, czyli to, po czym liczy się trasa.

Wszystkie narzędzia spakowaliśmy **esbuildem** do kilku plików `.mjs` z przenośnym `node.exe`, więc nic nie musisz instalować.

### Jak liczy się trasa
Silnik trasy to osobny proces Node.js na tym samym komputerze (port 8766, tylko `127.0.0.1`). Bierze pozycję ciężarówki i cel,
a trasę szuka algorytmem **A\*** z kolejką priorytetową. W trybie „najszybsza” działa bez heurystyki, czyli jak klasyczny
**Dijkstra**. Potem z geometrii skrzyżowań wylicza manewry („w prawo”, „lekko w lewo”, „zjazd”) i odległość do nich.
Trasa liczy się zwykle w ułamku sekundy. Zjedziesz z niej, policzy się od nowa.

### Jak panel zna cel z mapy w grze
Telemetria podaje tylko cel zlecenia. Miejsce zaznaczone na mapie w swobodnej jeździe gra trzyma w **zapisie gry** (`game.sii`).
Zapis jest zaszyfrowany (**AES-256-CBC**, potem kompresja **zlib**), a w środku siedzi binarny format SCS **BSII**:
najpierw definicje struktur, potem dane. Panel znajduje najnowszy zapis (Steam Cloud albo Dokumenty), odszyfrowuje go
w pamięci (ok. 30 ms), czyta tylko punkty GPS i nigdy niczego nie zapisuje. Ostatni punkt trafia dokładnie w węzeł grafu dróg.

### Bezpieczeństwo w skrócie
- **Klucz z kodu QR** (8 znaków, ok. 850 mld kombinacji, każda zła próba czeka 0,3 s) dla urządzeń z sieci.
- Serwer odpowiada tylko adresom z sieci lokalnej i sprawdza nagłówek `Host` (ochrona przed tzw. DNS rebinding).
- Inne strony otwarte w przeglądarce nie mogą wysłać poleceń do panelu (sprawdzanie `Sec-Fetch-Site` / `Origin`).
- Zmiany na komputerze (wtyczka, zapora, budowa mapy, nowy klucz) tylko ze strony otwartej na samym komputerze.
- Klawisze tylko z listy dozwolonych i tylko do okna gry, bez skrótów Windows.
- Procesy w tle (budowa mapy, silnik trasy) są podpięte pod **Job Object** Windows: zamkniesz panel, zamkną się razem z nim.
- Silnik trasy słucha tylko na `127.0.0.1`, więc z sieci nie da się do niego dostać.

### Liczby
| | |
|---|---|
| Paczka do pobrania | ok. 46 MB (po rozpakowaniu ok. 105 MB, z czego Node.js 87 MB) |
| Budowa mapy | ATS ok. 3 min, ETS 2 ok. 2,5 min, szczyt ok. 4,5 GB RAM |
| Mapa + graf na dysku | ATS ok. 580 MB, ETS 2 ok. 540 MB |
| Silnik trasy podczas gry | ok. 1-1,5 GB RAM |
| Odczyt celu z zapisu gry | ok. 30 ms |

---

## Budowanie ze źródeł
- **Panel bez budowania:** `python app/serwer.py` (Python 3.12+). Kafel muzyki potrzebuje pakietów `winrt-Windows.Media.Control`
  i `winrt-Windows.Storage.Streams`, bez nich panel działa, tylko bez tytułu i okładki.
- **TruckPanel.exe:** `zbuduj.bat`, gotowy plik w `dist\TruckPanel.exe`.
- **Narzędzia GPS (`gps\`):** sklonuj [truckermudgeon/maps](https://github.com/truckermudgeon/maps), zbuduj dodatki parsera
  (`node-gyp`, VS Build Tools), potem `node gps\spakuj-gps.mjs <folder>` pakuje je esbuildem i zbiera licencje bibliotek.
- **Całe wydanie** (exe + gps + zip + sha256): `zrob-wydanie.bat <wersja>`.

## Licencja
GNU GPL v3, pełny tekst w pliku [`LICENSE`](LICENSE). Cudze składniki (wtyczka telemetrii RenCloud, generator QR,
czcionki, Node.js, narzędzia map z truckermudgeon/maps i ich biblioteki) mają swoje licencje opisane w [`THIRD_PARTY.md`](THIRD_PARTY.md) i katalogu `licencje/`.
Danych mapy nie rozpowszechniamy: każdy buduje je u siebie z własnej kopii gry.

Euro Truck Simulator 2 i American Truck Simulator to znaki towarowe SCS Software. Projekt nie jest z nimi powiązany.

**Podziękowania:** truckermudgeon za parser i nawigację map, RenCloud za wtyczkę telemetrii i Wam za komentarze, z których powstaje każda wersja. 🚛

---

## English

**Garaż Kuby Truck Panel** is a free phone/tablet dashboard for Euro Truck Simulator 2 and American Truck Simulator:
cab switches (lights, indicators, hazards, ignition, engine, engine brake, cruise control, camera, radio), live data
(speed and limit, fuel, air pressure, temperatures, odometer) and a **GPS map with turn-by-turn navigation** built from your own game files.
Nothing to install on the phone.

The panel is free and will stay free. I build it alone after hours in my garage. If it helps you: **[▶ subscribe on YouTube](https://www.youtube.com/@garazKuby?sub_confirmation=1)** or **[☕ buy me a coffee](https://tipply.pl/@garazkuby)**.

**New in 0.9:** real GPS map and routing (to your job's company or to the destination set on the in-game map, also in free roam),
**full panel or GPS only** per device, **QR code with a pairing key** (only your devices can control the game) and every button can be hidden.
*Updating?* Unzip the new version, build the GPS map (step 3) and **scan the new QR code once** on every phone and tablet.

1. [Download the .zip](https://github.com/GarazKuby87/garazkuby-truck-panel/releases/latest/download/Garaz-Kuby-Truck-Panel.zip), unzip **all of it** and run **TruckPanel.exe**
   (SmartScreen: *More info → Run anyway*). Keep the black window open while you play.
2. On the start page click **Install** next to your game (telemetry plugin; the game must be closed). On first game launch accept the **advanced SDK** prompt.
   *Game not found?* Click **Choose folder** and pick the game folder (the one containing `bin`), or copy
   [scs-telemetry.dll](https://github.com/GarazKuby87/garazkuby-truck-panel/raw/main/app/wtyczka/scs-telemetry.dll)
   by hand into `bin\win_x64\plugins` inside the game folder.
3. Optional: **Build map** for GPS (3-4 min per game, about 700 MB of disk and about 5 GB of free RAM while building, so close the game
   on an 8 GB PC; routing needs about 1.5 GB of RAM while playing and can be turned off). Rebuild after game/DLC updates.
4. Click **Add rule** for the Windows Firewall and confirm the Windows prompt.
5. Scan the **QR code** with a phone on the same Wi-Fi. The first time you choose what this device shows: the **full panel** or **GPS only**.
   Switch to **EN** at the top.
6. Start the game. Buttons work while the game window is active.

**Pairing key:** the QR code contains an 8-character key that your phone remembers. Devices on the same network without it
(hotel, dorm, office Wi-Fi) only see a "scan the QR code" screen. *Disconnect all phones and tablets* on the start page makes a new key.
This PC, OBS and USB (adb) need no key.

Bind once in *Options → Controls*: Electricity/ignition `\` (key above Enter), Engine brake toggle `J`, Cycle cameras `9`,
Cruise control resume `/`, Radio `F8`. Parking brake (`Space`) and trailer (`T`) need a short **hold**.
Using a wheel or button box? Add the keyboard key in the second (alternative) slot, the game often removes it when you bind a wheel button.
Suspension and windows: front up/down `Num 1`/`End`, rear up/down `Insert`/`Num 2`, reset `-`,
left window open/close `Num 0`/`Num 3`, right `F1`/`Num +`. COACHES: doors `F13`, cabin light `F14` (tap the panel button while binding).

**GPS:** the route goes to your job's company, or in free roam to the destination set on the in-game map (read from your latest save:
after changing it while driving, press `F6` or wait for the autosave). It is our own routing, so it can differ from the in-game route.
No roads from map mods (ProMods…) or event zones. For OBS add a Browser Source `http://localhost:8765/gps?obs&3d=1&zoom=1`.

**Under the hood:** a Python HTTP server reads the SCS telemetry shared memory (RenCloud plugin) and presses keys with `SendInput` scan codes;
the phone UI is plain HTML/CSS/JS with a canvas map. The map and road graph are built locally by the
[truckermudgeon/maps](https://github.com/truckermudgeon/maps) parser (HashFS archives, CityHash64, GDeflate) bundled with esbuild and a portable Node.js;
routing is A\* on that graph in a local Node process (127.0.0.1:8766, only while the game runs). The free-roam destination is read
from the encrypted save (AES-256-CBC + zlib, BSII binary), read-only. Nothing is sent to the internet.

**VirusTotal shows a few detections?** A handful of heuristic/ML engines flag the exe because it is packed with PyInstaller, unsigned, reads the registry to find the game, copies the plugin DLL and adds a firewall rule. These are false positives; you can review the code, build the exe yourself or run `python app/serwer.py`.

Not affiliated with SCS Software. License: GPL-3.0.
