@echo off
cd /d "%~dp0"
title ROB RUN Koleksiyon Isaretleyici - kurulum
if exist ".ortam\Scripts\python.exe" goto paket
set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY python --version >nul 2>&1 && set "PY=python"
if not defined PY (
  echo Python not found. Install it from python.org and tick "Add python.exe to PATH".
  echo Python bulunamadi. python.org adresinden kur, kurulumda "Add python.exe to PATH" kutusunu isaretle.
  pause
  exit /b 1
)
%PY% -m venv .ortam || goto hata
:paket
if exist ".ortam\surum2.txt" goto ac
echo Downloading required packages (about 150 MB, one time only). Do not close this window...
echo Gerekli parcalar indiriliyor (yaklasik 150 MB, tek seferlik). Pencereyi kapatma...
".ortam\Scripts\python.exe" -m pip install --disable-pip-version-check -r gereksinimler.txt || goto hata
echo tamam> ".ortam\surum2.txt"
:ac
start "" ".ortam\Scripts\pythonw.exe" robrun_isaretleyici.py
exit /b 0
:hata
echo.
echo Something went wrong. Copy the text in this window and report it.
echo Bir hata olustu. Bu penceredeki yaziyi kopyalayip gonder.
pause
exit /b 1
