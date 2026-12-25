@echo off
chcp 65001 >nul
title Dashboard Finanzas Personales
cd /d "%~dp0"
if exist "DashboardFinanzasPersonales.exe" (
    start "" "DashboardFinanzasPersonales.exe"
    exit /b 0
)
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 main.py
    exit /b 0
)
where python >nul 2>nul
if %errorlevel%==0 (
    python main.py
    exit /b 0
)
echo No se encontro el .exe ni Python.
echo Ejecutando el instalador automatico...
call INSTALAR_Y_CREAR_EXE.bat
