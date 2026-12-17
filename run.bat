@echo off
title RICH DISC v3.0 Launcher
cd /d "%~dp0"

if exist "dist\RichDisc.exe" (
    start "" "dist\RichDisc.exe"
    exit /b 0
)

if exist ".venv\Scripts\pythonw.exe" (
    start "" ".venv\Scripts\pythonw.exe" main.py
    exit /b 0
)

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python no esta instalado y no existe dist\RichDisc.exe.
    pause
    exit /b 1
)

pip install -r requirements.txt --quiet
start "" pythonw main.py
exit /b 0
