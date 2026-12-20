@echo off
setlocal
cd /d "%~dp0"
title VRC-Resources-Manager Setup
set PYTHONUTF8=1
if exist ".venv\Scripts\python.exe" goto deps
py -3 -c "import sys; assert sys.version_info >= (3,12)" >nul 2>nul
if errorlevel 1 goto fallback
py -3 -m venv .venv
if errorlevel 1 goto failed
goto deps
:fallback
python -c "import sys; assert sys.version_info >= (3,12)" >nul 2>nul
if errorlevel 1 (
  echo Install Python 3.12 or later from python.org, then reopen Setup.cmd.
  goto failed
)
python -m venv .venv
if errorlevel 1 goto failed
:deps
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -c "import library; library.initialize()"
if errorlevel 1 goto failed
echo Ready. Open Start.cmd to use VRC-Resources-Manager.
pause
exit /b 0
:failed
echo Setup failed. Check the messages above.
pause
exit /b 1
