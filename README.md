# Dashboard de Finanzas Personales — Perú (S/)

Aplicación de escritorio para gestionar finanzas personales: dashboard interactivo con KPIs y gráficos, tabla resumen mensual, metas financieras y registro de movimientos. Funciona sin internet y usa SQLite.

## Descargar ejecutable (Windows)

**[Descargar DashboardFinanzasPersonales.exe](https://github.com/jefreycount16-hash/dashboard-finanzas-personales/releases/download/v1.0.0/DashboardFinanzasPersonales.exe)** (v1.0.0, 64 bits, ~14 MB)

No necesitas instalar Python ni nada más:
1. Descarga el `.exe` y colócalo en una carpeta (junto a `finanzas.db`, si lo tienes).
2. Doble clic en `DashboardFinanzasPersonales.exe`.

Si `finanzas.db` no existe, la app la crea automáticamente con datos de ejemplo.

## Desde el código fuente

Ejecuta `python main.py` (solo librería estándar de Python 3, incluye Tkinter y SQLite), o `INSTALAR_Y_CREAR_EXE.bat` para compilar el `.exe` en tu PC con `build_exe.py`.

Ver `README.txt` para el detalle completo de funciones y uso.
