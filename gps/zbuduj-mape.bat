@echo off
rem Garaz Kuby Truck Panel - budowa mapy GPS z plikow gry (wersja robocza, PC Jakuba).
rem Uzycie: zbuduj-mape.bat ats   albo   zbuduj-mape.bat ets2
rem Trwa ok. 3 min. Wynik: %LOCALAPPDATA%\GarazKubyTruckPanel\mapy\mapa-<gra>.json
rem Narzedzia (Node przenosny + parser truckermudgeon/maps) leza lokalnie w C:\Users\Simba\gps-ats-build,
rem bo node_modules na Dysku Google sie sypie.
setlocal
set GRA=%1
if "%GRA%"=="" set GRA=ats
set BUD=C:\Users\Simba\gps-ats-build
set PATH=%BUD%\node;%PATH%
set NODE_OPTIONS=--max-old-space-size=8192

if /i "%GRA%"=="ats" (
  set GAME=D:\SteamLibrary\steamapps\common\American Truck Simulator
  set MAP=usa
  set GEO=ats.geojson
) else (
  set GAME=D:\SteamLibrary\steamapps\common\Euro Truck Simulator 2
  set MAP=europe
  set GEO=ets2.geojson
)

echo [1/3] Czytam pliki gry (%GAME%)...
pushd "%BUD%\maps\packages\clis\parser"
call npx tsx index.ts -i "%GAME%" -o "%BUD%\dane-%GRA%" || goto blad
popd

echo [2/3] Skladam drogi i skrzyzowania...
pushd "%BUD%\maps\packages\clis\generator"
call npx tsx index.ts map -m %MAP% -i "%BUD%\dane-%GRA%" -o "%BUD%\geo-%GRA%" -t geojson || goto blad
popd

echo [3/3] Robie lekki plik dla telefonu...
pushd "%BUD%\maps"
call npx tsx "%~dp0eksport-mapy.mts" "%BUD%\geo-%GRA%\%GEO%" "%BUD%\dane-%GRA%" "%LOCALAPPDATA%\GarazKubyTruckPanel\mapy\mapa-%GRA%.json" %MAP% || goto blad
popd
echo Gotowe. Odswiez strone /gps na telefonie.
exit /b 0

:blad
popd
echo BLAD - mapa nie zbudowana.
exit /b 1
