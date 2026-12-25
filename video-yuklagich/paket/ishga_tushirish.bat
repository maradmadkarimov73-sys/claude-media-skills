@echo off
cd /d "%~dp0"
if not exist "python\pythonw.exe" (
  echo.
  echo   Avval ZIP faylni to'liq oching: ustiga o'ng tugma - "Extract All" / "Izvlech vse".
  echo   Keyin ochilgan papkadagi shu faylni qayta bosing.
  echo.
  pause
  exit /b 1
)
start "" "python\pythonw.exe" -m dastur
