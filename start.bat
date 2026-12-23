@echo off
cd /d "%~dp0"
title ROB RUN Collection Marker - setup
if exist ".venv\Scripts\python.exe" goto paket
set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY python --version >nul 2>&1 && set "PY=python"
if not defined PY (
  echo Python not found. Install it from python.org and tick "Add python.exe to PATH".
  echo Python bulunamadi. python.org adresinden kur, kurulumda "Add python.exe to PATH" kutusunu isaretle.
  pause
  exit /b 1
)
%PY% -c "import sys; sys.exit(sys.version_info < (3, 10))" || (
  echo Python 3.10 or later is required. Install the latest version from python.org.
  echo Python 3.10 veya ustu gerekli. python.org adresinden son surumu kur.
  pause
  exit /b 1
)
%PY% -m venv .venv || goto hata
:paket
if exist ".venv\installed.txt" goto ac
echo Downloading required packages (about 150 MB, one time only). Do not close this window...
echo Gerekli parcalar indiriliyor (yaklasik 150 MB, tek seferlik). Pencereyi kapatma...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt || goto hata
echo ok> ".venv\installed.txt"
:ac
start "" ".venv\Scripts\pythonw.exe" main.py
exit /b 0
:hata
echo.
echo Something went wrong. Copy the text in this window and report it.
echo Bir hata olustu. Bu penceredeki yaziyi kopyalayip gonder.
pause
exit /b 1
