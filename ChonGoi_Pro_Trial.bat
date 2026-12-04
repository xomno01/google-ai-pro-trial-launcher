@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"
title Google AI Pro Trial - Pixel Launcher

set "PY="
for %%P in (py.exe) do if not defined PY if exist "%%~$PATH:P" set "PY=py -3"
if not defined PY for %%P in (python.exe) do if not defined PY if exist "%%~$PATH:P" set "PY=python"
if not defined PY (
  echo [X] Khong tim thay Python. Cai Python 3.9+ truoc nhe.
  pause & exit /b 1
)

%PY% "pro_trials_tui.py"

echo.
pause
