DASHBOARD DE FINANZAS PERSONALES — PERÚ (S/)
==============================================
Modelo: dashboard interactivo tipo Excel (KPI cards, gráficos dinámicos,
navegación Dashboard / Tabla Resumen / Metas Financieras / Datos,
botones Actualizar, Pantalla completa y Proteger), convertido en
aplicación de escritorio con moneda peruana y base de datos SQLite.

CÓMO USARLO (Windows)
---------------------
1. Descomprime el ZIP en una carpeta (ej. Documentos).
2. Doble clic en  INSTALAR_Y_CREAR_EXE.bat
   - Si falta Python, lo instala automáticamente (winget o python.org).
   - Instala PyInstaller solo si falta.
   - Crea  DashboardFinanzasPersonales.exe  y lo abre.
3. De ahí en adelante usa solo el .exe: doble clic, sin Python,
   sin internet y sin instalar nada más.
   (EJECUTAR.bat también lo abre, y si el .exe no existe lo crea.)

Nota honesta: el .exe de Windows se genera en tu PC en ese primer paso,
porque un .exe solo puede compilarse en Windows. El instalador hace
todo solo; tú solo haces doble clic una vez.

QUÉ TRAE
--------
- 📊 Dashboard: KPI Ingresos, Gastos, Ahorro neto (+ tasa de ahorro),
  Inversión y Saldo disponible, todo en S/.
  Gráficos: Ingresos vs Gastos por mes, dona de gastos por categoría,
  saldo acumulado del año y top 5 categorías de gasto.
- 🧾 Tabla Resumen: resumen mensual tipo tabla dinámica (12 meses + total)
  y resumen por categoría con % del tipo.
- 🎯 Metas Financieras: crear metas en S/, aportar, barra de progreso,
  cuánto te falta y fecha límite. (Ej.: fondo de emergencia, laptop,
  viaje a Cusco, diplomado.)
- 🗂️ Datos: registrar/editar/eliminar movimientos, buscar, filtrar por
  tipo, exportar a CSV (se abre en Excel), recargar ejemplo o vaciar.
- Filtros por Año y Mes que actualizan todo el dashboard.
- 🔄 Actualizar (F5) • ⛶ Pantalla completa (F11, salir con Esc)
  • 🔒 Proteger datos con PIN (bloquea la edición).
- Categorías peruanas: Sueldo, Gratificación (jul/dic), Yape, Plin,
  BCP, BBVA, Interbank, CTS, alquiler, servicios, etc.
- Datos de ejemplo de un año completo para que veas los gráficos
  funcionando; bórralos en Datos > Vaciar todos los datos.

BASE DE DATOS
-------------
- finanzas.db (SQLite) se crea sola junto al .exe / main.py.
- Tablas: movimientos, metas, config (PIN protegido con hash).
- Para respaldar: copia finanzas.db. Para empezar de cero: bórrala
  (se recrea con datos de ejemplo) o usa Vaciar todos los datos.

ARCHIVOS / CÓDIGO FUENTE (para mejorar después)
-----------------------------------------------
- main.py        Interfaz y gráficos (Tkinter, librería estándar)
- database.py    SQLite, consultas, formato S/ y datos de ejemplo
- build_exe.py   Instala PyInstaller si falta y compila el .exe
- INSTALAR_Y_CREAR_EXE.bat   Instalador automático completo
- EJECUTAR.bat   Abre el .exe (o la app con Python si aún no existe)
- requirements.txt

Sin dependencias externas: la app corre con el Python estándar.
