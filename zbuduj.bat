@echo off
rem Buduje jeden plik dist\TruckPanel.exe (Python 3.12+ i PyInstaller).
rem Pakiety winrt: kafel muzyki (tytuł, okładka, sterowanie odtwarzaczem).
cd /d "%~dp0app"
python -m pip install --upgrade pyinstaller winrt-Windows.Media.Control winrt-Windows.Storage.Streams winrt-Windows.Foundation winrt-Windows.Foundation.Collections || exit /b 1
python -m PyInstaller --noconfirm --onefile --console --name TruckPanel ^
  --add-data "%~dp0app\www;www" --add-data "%~dp0app\wtyczka;wtyczka" ^
  --hidden-import winrt.windows.media.control --hidden-import winrt.windows.storage.streams ^
  --hidden-import winrt.windows.foundation --hidden-import winrt.windows.foundation.collections ^
  --collect-submodules winrt.runtime ^
  --distpath "%~dp0dist" --workpath "%TEMP%\truckpanel-build" --specpath "%TEMP%\truckpanel-build" ^
  serwer.py
