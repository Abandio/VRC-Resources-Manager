@echo off
setlocal
cd /d "%~dp0"
title VRC-Resources-Manager
set PYTHONUTF8=1
if not exist ".venv\Scripts\python.exe" (
  echo Run Setup.cmd first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" library.py
if errorlevel 1 pause
