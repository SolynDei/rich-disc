@echo off
title Compilar RICH DISC v3.0 (.exe)
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] No se encontro .venv\Scripts\python.exe
    pause
    exit /b 1
)

echo Generando icono...
".venv\Scripts\python.exe" tools\make_icon.py

echo Compilando RichDisc.exe con PyInstaller...
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean ^
    --onefile --windowed ^
    --name "RichDisc" ^
    --icon "assets\icon.ico" ^
    --add-data "assets;assets" ^
    --add-data "src\ui;src\ui" ^
    --hidden-import "pystray._win32" ^
    --hidden-import "PIL._tkinter_finder" ^
    main.py

if %errorlevel%==0 (
    echo.
    echo [OK] Compilado correctamente en: dist\RichDisc.exe
) else (
    echo.
    echo [ERROR] Fallo la compilacion con codigo %errorlevel%.
)
pause
