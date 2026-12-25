@echo off
chcp 65001 >nul
title Dashboard Finanzas Personales - Instalador automatico
cd /d "%~dp0"
echo ============================================================
echo   DASHBOARD DE FINANZAS PERSONALES - PERU (S/)
echo   Instalador automatico: instala lo necesario, crea el
echo   ejecutable .exe y lo abre. Solo la primera vez.
echo ============================================================
echo.

rem ---------- 1. Buscar Python ----------
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
    where python >nul 2>nul && set "PY=python"
)
if defined PY goto :python_ok

rem ---------- 2. Instalar Python automaticamente ----------
echo Python no esta instalado. Instalando automaticamente...
where winget >nul 2>nul
if %errorlevel%==0 (
    winget install -e --id Python.Python.3.12 --silent --accept-package-agreements --accept-source-agreements
)
where py >nul 2>nul && set "PY=py -3"
if defined PY goto :python_ok

echo Descargando Python desde python.org...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.7/python-3.12.7-amd64.exe' -OutFile '%TEMP%\python-installer.exe'"
if exist "%TEMP%\python-installer.exe" (
    "%TEMP%\python-installer.exe" /quiet InstallAllUsers=0 PrependPath=1 Include_tk=1 Include_pip=1
)
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
    where python >nul 2>nul && set "PY=python"
)
if not defined PY (
    echo.
    echo No se pudo instalar Python automaticamente.
    echo Instalalo manualmente desde https://www.python.org/downloads/
    echo marcando "Add python.exe to PATH" y vuelve a ejecutar este archivo.
    pause
    exit /b 1
)

:python_ok
echo Python encontrado:
%PY% --version
echo.

rem ---------- 3. Crear el .exe (instala PyInstaller solo si falta) ----------
if exist "DashboardFinanzasPersonales.exe" (
    echo El ejecutable ya existe, no hace falta recrearlo.
) else (
    %PY% build_exe.py
)

rem ---------- 4. Abrir la aplicacion ----------
echo.
if exist "DashboardFinanzasPersonales.exe" (
    echo Abriendo DashboardFinanzasPersonales.exe ...
    start "" "DashboardFinanzasPersonales.exe"
) else (
    echo No se pudo crear el .exe, abriendo con Python...
    %PY% main.py
)
echo.
echo Listo. De ahora en adelante usa solo DashboardFinanzasPersonales.exe
pause
