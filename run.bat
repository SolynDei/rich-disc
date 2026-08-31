@echo off
title RICH DISC Launcher
echo ===================================
echo     Iniciando RICH DISC...
echo ===================================

:: Verificar si Python esta instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
echo Error: Python no esta instalado o no se encuentra en el PATH.
pause
exit /b
)

:: Instalar dependencias si faltan
echo Verificando dependencias...
pip install -r requirements.txt --quiet

:: Ejecutar la aplicacion
start "" pythonw main.py
exit
