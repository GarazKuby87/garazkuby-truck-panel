# Cudze składniki / Third-party components

Garaż Kuby Truck Panel jest na licencji GNU GPL v3 (plik `LICENSE`). W paczce są też cudze składniki na ich własnych licencjach:

| Składnik | Gdzie | Licencja | Tekst licencji |
|---|---|---|---|
| scs-sdk-plugin (RenCloud), `scs-telemetry.dll` v1.12.1 | `app/wtyczka/` | MIT | `licencje/scs-sdk-plugin-MIT.txt` |
| qrcode-generator (Kazuhiko Arase) | `app/www/qrcode.min.js` | MIT | `licencje/qrcode-generator-MIT.txt` |
| Barlow Semi Condensed | `app/www/fonts/` | SIL OFL 1.1 | `licencje/BarlowSemiCondensed-OFL.txt` |
| Saira Condensed | `app/www/fonts/` | SIL OFL 1.1 | `licencje/SairaCondensed-OFL.txt` |
| PyWinRT (`winrt-runtime`, `winrt-Windows.Media.Control`, `winrt-Windows.Storage.Streams` i zależności), kafel muzyki | w `TruckPanel.exe` | MIT | `licencje/pywinrt-MIT.txt` |
| truckermudgeon/maps: parser plików gry, generator mapy i grafu, nawigator (spakowane esbuildem) | `gps/parser.mjs`, `gps/generator.mjs`, `gps/nawigator.mjs`, `gps/eksport.mjs`, `gps/cityhash.node`, `gps/gdeflate.node` | GPL-3.0 | `LICENSE` |
| Biblioteki npm spakowane w powyższych plikach (yargs, chevrotain, ajv, @mapbox/polyline i inne, 59 szt.) | `gps/*.mjs` | MIT / ISC / Apache-2.0 / BSD | `gps/LICENCJE-bibliotek.txt` |
| Node.js (przenośny) | `gps/node.exe` | MIT (+ licencje składników) | `gps/LICENCJA-node.txt` |
| Natural Earth, populated places | `gps/resources/` | domena publiczna | – |
| Nazwy i położenia miast z projektu truckermudgeon/maps | `app/www/miejsca_ets2.json`, `app/www/miejsca_ats.json` | GPL-3.0 | `LICENSE` |

Źródła:
- https://github.com/RenCloud/scs-sdk-plugin
- https://github.com/kazuhikoarase/qrcode-generator
- https://github.com/jpt/barlow
- https://github.com/google/fonts/tree/main/ofl/sairacondensed
- https://github.com/pywinrt/pywinrt
- https://github.com/truckermudgeon/maps
- https://nodejs.org
- https://www.naturalearthdata.com

Euro Truck Simulator 2 i American Truck Simulator to znaki towarowe SCS Software. Ten projekt nie jest z nimi powiązany.
*Not affiliated with SCS Software.*
