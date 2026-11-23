@echo off
cd /d "%~dp0"
if exist "%~dp0.venv\Scripts\python.exe" (
  "%~dp0.venv\Scripts\python.exe" "%~dp0serve_atlas.py"
) else (
  py -3 "%~dp0serve_atlas.py"
)
if errorlevel 1 pause
