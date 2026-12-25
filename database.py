"""
Base de datos SQLite - Dashboard de Finanzas Personales (Peru, PEN)
Solo usa la libreria estandar de Python: no necesita instalar nada.
"""
import os
import sys
import sqlite3
import hashlib
from datetime import date


def ruta_base():
    """Carpeta del .exe (si esta compilado) o del script."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


DB_PATH = os.path.join(ruta_base(), "finanzas.db")

TIPOS = ["Ingreso", "Gasto", "Ahorro", "Inversión"]

CATEGORIAS = {
    "Ingreso": ["Sueldo", "Negocio", "Freelance", "Alquiler recibido",
                "Intereses", "Bono / Gratificación", "Otros ingresos"],
    "Gasto": ["Alimentación", "Vivienda / Alquiler", "Transporte",
              "Servicios (luz, agua, internet)", "Salud", "Educación",
              "Entretenimiento", "Ropa", "Deudas / Préstamos", "Otros gastos"],
    "Ahorro": ["Fondo de emergencia", "Ahorro programado", "CTS", "Otros ahorros"],
    "Inversión": ["Fondos mutuos", "Bolsa / Acciones", "Negocio", "Cripto", "Otras inversiones"],
}

METODOS_PAGO = ["Efectivo", "Yape", "Plin", "Tarjeta de débito",
                "Tarjeta de crédito", "Transferencia BCP",
                "Transferencia BBVA", "Transferencia Interbank", "Otro"]

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
         "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


def soles(monto):
    """Formato moneda peruana: S/ 1,234.56  /  -S/ 1,234.56"""
    try:
        monto = float(monto or 0)
    except (TypeError, ValueError):
        monto = 0.0
    signo = "-" if monto < 0 else ""
    return f"{signo}S/ {abs(monto):,.2f}"


def conectar():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def init_db(cargar_ejemplo=True):
    con = conectar()
    cur = con.cursor()
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            tipo TEXT NOT NULL CHECK (tipo IN ('Ingreso','Gasto','Ahorro','Inversión')),
            categoria TEXT NOT NULL,
            descripcion TEXT DEFAULT '',
            monto REAL NOT NULL CHECK (monto > 0),
            metodo_pago TEXT DEFAULT 'Efectivo'
        );
        CREATE TABLE IF NOT EXISTS metas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            monto_objetivo REAL NOT NULL CHECK (monto_objetivo > 0),
            monto_actual REAL NOT NULL DEFAULT 0 CHECK (monto_actual >= 0),
            fecha_limite TEXT DEFAULT '',
            descripcion TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS config (
            clave TEXT PRIMARY KEY,
            valor TEXT DEFAULT ''
        );
    """)
    con.commit()
    vacia = cur.execute("SELECT COUNT(*) FROM movimientos").fetchone()[0] == 0
    if vacia and cargar_ejemplo:
        _datos_ejemplo(con)
    con.close()


def _datos_ejemplo(con):
    """Datos de ejemplo realistas en soles (ene-dic del anio actual)."""
    anio = date.today().year
    filas = []
    # variacion simple por mes para que los graficos se vean vivos
    alim = [720, 690, 760, 710, 735, 800, 780, 745, 715, 760, 730, 890]
    trans = [180, 165, 190, 175, 185, 170, 210, 195, 180, 175, 185, 220]
    entre = [150, 120, 180, 140, 200, 160, 260, 190, 150, 170, 210, 320]
    freelance = [0, 450, 0, 600, 350, 0, 800, 400, 0, 550, 700, 900]
    for m in range(1, 13):
        f = lambda d: f"{anio}-{m:02d}-{d:02d}"
        filas += [
            (f(1), "Ingreso", "Sueldo", "Sueldo mensual", 3800, "Transferencia BCP"),
            (f(2), "Gasto", "Vivienda / Alquiler", "Alquiler departamento", 900, "Transferencia BCP"),
            (f(5), "Gasto", "Alimentación", "Mercado y supermercado", alim[m-1], "Yape"),
            (f(8), "Gasto", "Transporte", "Pasajes y combustible", trans[m-1], "Efectivo"),
            (f(10), "Gasto", "Servicios (luz, agua, internet)", "Luz, agua e internet", 225, "Plin"),
            (f(12), "Gasto", "Entretenimiento", "Salidas y streaming", entre[m-1], "Tarjeta de débito"),
            (f(15), "Ahorro", "Fondo de emergencia", "Ahorro mensual programado", 500, "Transferencia BCP"),
        ]
        if freelance[m-1]:
            filas.append((f(20), "Ingreso", "Freelance", "Proyecto independiente",
                          freelance[m-1], "Yape"))
        if m in (7, 12):  # gratificacion Peru: julio y diciembre
            filas.append((f(15), "Ingreso", "Bono / Gratificación",
                          "Gratificación", 3800, "Transferencia BCP"))
        if m % 2 == 0:
            filas.append((f(25), "Inversión", "Fondos mutuos", "Aporte fondo mutuo",
                          300, "Transferencia BBVA"))
        if m in (3, 6, 9):
            filas.append((f(18), "Gasto", "Salud", "Consulta y farmacia", 160, "Tarjeta de débito"))
        if m in (4, 8):
            filas.append((f(22), "Gasto", "Educación", "Curso de especialización", 350, "Tarjeta de crédito"))
    con.executemany(
        "INSERT INTO movimientos (fecha,tipo,categoria,descripcion,monto,metodo_pago)"
        " VALUES (?,?,?,?,?,?)", filas)
    metas = [
        ("Fondo de emergencia", 10000, 6500, f"{anio+1}-06-30", "6 meses de gastos"),
        ("Laptop nueva", 4500, 3200, f"{anio+1}-03-31", "Equipo para trabajo"),
        ("Viaje a Cusco", 3000, 1350, f"{anio+1}-07-28", "Fiestas Patrias"),
        ("Diplomado / Maestría", 6000, 1800, f"{anio+1}-12-31", "Especialización profesional"),
    ]
    con.executemany(
        "INSERT INTO metas (nombre,monto_objetivo,monto_actual,fecha_limite,descripcion)"
        " VALUES (?,?,?,?,?)", metas)
    con.commit()


# ---------------- Movimientos ----------------
def _filtro(anio=None, mes=None):
    sql, params = "", []
    if anio:
        sql += " AND strftime('%Y', fecha) = ?"
        params.append(str(anio))
    if mes:
        sql += " AND strftime('%m', fecha) = ?"
        params.append(f"{int(mes):02d}")
    return sql, params


def listar_movimientos(anio=None, mes=None, tipo=None, busqueda=""):
    sql = "SELECT * FROM movimientos WHERE 1=1"
    f, p = _filtro(anio, mes)
    sql += f
    params = list(p)
    if tipo and tipo != "Todos":
        sql += " AND tipo = ?"
        params.append(tipo)
    if busqueda:
        sql += " AND (descripcion LIKE ? OR categoria LIKE ?)"
        params += [f"%{busqueda}%", f"%{busqueda}%"]
    sql += " ORDER BY fecha DESC, id DESC"
    con = conectar()
    filas = [dict(r) for r in con.execute(sql, params).fetchall()]
    con.close()
    return filas


def agregar_movimiento(fecha, tipo, categoria, descripcion, monto, metodo_pago):
    con = conectar()
    con.execute(
        "INSERT INTO movimientos (fecha,tipo,categoria,descripcion,monto,metodo_pago)"
        " VALUES (?,?,?,?,?,?)",
        (fecha, tipo, categoria, descripcion, float(monto), metodo_pago))
    con.commit()
    con.close()


def actualizar_movimiento(id_, fecha, tipo, categoria, descripcion, monto, metodo_pago):
    con = conectar()
    con.execute(
        "UPDATE movimientos SET fecha=?,tipo=?,categoria=?,descripcion=?,monto=?,"
        "metodo_pago=? WHERE id=?",
        (fecha, tipo, categoria, descripcion, float(monto), metodo_pago, id_))
    con.commit()
    con.close()


def eliminar_movimiento(id_):
    con = conectar()
    con.execute("DELETE FROM movimientos WHERE id=?", (id_,))
    con.commit()
    con.close()


def anios_disponibles():
    con = conectar()
    filas = con.execute(
        "SELECT DISTINCT strftime('%Y', fecha) a FROM movimientos ORDER BY a DESC"
    ).fetchall()
    con.close()
    anios = [int(r[0]) for r in filas if r[0]]
    return anios or [date.today().year]


def totales(anio=None, mes=None):
    f, p = _filtro(anio, mes)
    con = conectar()
    resultado = {t: 0.0 for t in TIPOS}
    for r in con.execute(
            f"SELECT tipo, COALESCE(SUM(monto),0) s FROM movimientos WHERE 1=1{f} GROUP BY tipo", p):
        resultado[r["tipo"]] = float(r["s"])
    con.close()
    resultado["Saldo"] = resultado["Ingreso"] - resultado["Gasto"] \
        - resultado["Ahorro"] - resultado["Inversión"]
    resultado["Ahorro_neto"] = resultado["Ingreso"] - resultado["Gasto"]
    resultado["Tasa_ahorro"] = (resultado["Ahorro_neto"] / resultado["Ingreso"] * 100
                                if resultado["Ingreso"] else 0.0)
    return resultado


def por_mes(anio):
    """12 meses: dict mes -> {tipo: total}"""
    con = conectar()
    datos = {m: {t: 0.0 for t in TIPOS} for m in range(1, 13)}
    for r in con.execute(
            "SELECT CAST(strftime('%m',fecha) AS INTEGER) m, tipo, SUM(monto) s "
            "FROM movimientos WHERE strftime('%Y',fecha)=? GROUP BY m, tipo",
            (str(anio),)):
        datos[r["m"]][r["tipo"]] = float(r["s"])
    con.close()
    return datos


def por_categoria(anio=None, mes=None, tipo="Gasto"):
    f, p = _filtro(anio, mes)
    con = conectar()
    filas = [(r["categoria"], float(r["s"])) for r in con.execute(
        f"SELECT categoria, SUM(monto) s FROM movimientos "
        f"WHERE tipo=?{f} GROUP BY categoria ORDER BY s DESC",
        [tipo] + p)]
    con.close()
    return filas


def resumen_categorias(anio=None, mes=None):
    f, p = _filtro(anio, mes)
    con = conectar()
    filas = [dict(r) for r in con.execute(
        f"SELECT tipo, categoria, COUNT(*) n, SUM(monto) total FROM movimientos "
        f"WHERE 1=1{f} GROUP BY tipo, categoria ORDER BY tipo, total DESC", p)]
    con.close()
    return filas


def vaciar_datos():
    con = conectar()
    con.execute("DELETE FROM movimientos")
    con.execute("DELETE FROM metas")
    con.commit()
    con.close()


def recargar_ejemplo():
    vaciar_datos()
    con = conectar()
    _datos_ejemplo(con)
    con.close()


# ---------------- Metas ----------------
def listar_metas():
    con = conectar()
    filas = [dict(r) for r in con.execute("SELECT * FROM metas ORDER BY id").fetchall()]
    con.close()
    return filas


def agregar_meta(nombre, objetivo, actual, fecha_limite, descripcion):
    con = conectar()
    con.execute(
        "INSERT INTO metas (nombre,monto_objetivo,monto_actual,fecha_limite,descripcion)"
        " VALUES (?,?,?,?,?)",
        (nombre, float(objetivo), float(actual), fecha_limite, descripcion))
    con.commit()
    con.close()


def actualizar_meta(id_, nombre, objetivo, actual, fecha_limite, descripcion):
    con = conectar()
    con.execute(
        "UPDATE metas SET nombre=?,monto_objetivo=?,monto_actual=?,fecha_limite=?,"
        "descripcion=? WHERE id=?",
        (nombre, float(objetivo), float(actual), fecha_limite, descripcion, id_))
    con.commit()
    con.close()


def aportar_meta(id_, monto):
    con = conectar()
    con.execute("UPDATE metas SET monto_actual = monto_actual + ? WHERE id=?",
                (float(monto), id_))
    con.commit()
    con.close()


def eliminar_meta(id_):
    con = conectar()
    con.execute("DELETE FROM metas WHERE id=?", (id_,))
    con.commit()
    con.close()


# ---------------- Proteccion con PIN ----------------
def _hash(pin):
    return hashlib.sha256(f"finanzas-pe::{pin}".encode()).hexdigest()


def pin_configurado():
    con = conectar()
    r = con.execute("SELECT valor FROM config WHERE clave='pin'").fetchone()
    con.close()
    return bool(r and r[0])


def guardar_pin(pin):
    con = conectar()
    con.execute("INSERT OR REPLACE INTO config (clave,valor) VALUES ('pin',?)",
                (_hash(pin),))
    con.commit()
    con.close()


def verificar_pin(pin):
    con = conectar()
    r = con.execute("SELECT valor FROM config WHERE clave='pin'").fetchone()
    con.close()
    return bool(r) and r[0] == _hash(pin)
