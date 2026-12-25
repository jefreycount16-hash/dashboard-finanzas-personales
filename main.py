"""
Dashboard de Finanzas Personales - Peru (PEN / S/)
Clon funcional del modelo de dashboard en Excel:
  Dashboard | Tabla Resumen | Metas Financieras | Datos
  KPI cards + graficos dinamicos + botones Actualizar / Pantalla completa / Proteger
Base de datos: SQLite (finanzas.db, se crea sola)
Solo libreria estandar de Python (Tkinter): no requiere internet.
"""
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import date, datetime

import database as db

# ---------- Paleta ----------
NAVY = "#0F2040"
NAVY2 = "#16305E"
BG = "#F2F5F9"
CARD = "#FFFFFF"
TEXTO = "#1E293B"
GRIS = "#64748B"
TEAL = "#0FB5A8"
VERDE = "#16A34A"
ROJO = "#E11D48"
AZUL = "#2563EB"
MORADO = "#7C3AED"
NARANJA = "#F59E0B"
PALETA = ["#0FB5A8", "#2563EB", "#F59E0B", "#E11D48", "#7C3AED",
          "#16A34A", "#0EA5E9", "#EC4899", "#64748B", "#84CC16"]
COLOR_TIPO = {"Ingreso": VERDE, "Gasto": ROJO, "Ahorro": AZUL, "Inversión": MORADO}
MESES_CORTO = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
               "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def fuente(size=10, bold=False):
    return ("Segoe UI", size, "bold" if bold else "normal")


# ================= Graficos en Canvas =================
def dibujar_barras_mensuales(canvas, datos_mes):
    canvas.delete("all")
    w, h = canvas.winfo_width(), canvas.winfo_height()
    if w < 80 or h < 80:
        return
    ml, mr, mt, mb = 58, 14, 18, 30
    pw, ph = w - ml - mr, h - mt - mb
    valores = [max(datos_mes[m]["Ingreso"], datos_mes[m]["Gasto"]) for m in range(1, 13)]
    vmax = max(valores) * 1.15 if max(valores) > 0 else 100
    for i in range(5):  # lineas de guia + eje Y en S/
        y = mt + ph - ph * i / 4
        canvas.create_line(ml, y, ml + pw, y, fill="#E2E8F0")
        canvas.create_text(ml - 6, y, anchor="e", fill=GRIS, font=fuente(8),
                           text=f"S/ {vmax * i / 4:,.0f}")
    grupo = pw / 12
    ancho = min(16, grupo * 0.32)
    for m in range(1, 13):
        cx = ml + grupo * (m - 0.5)
        for j, tipo in enumerate(["Ingreso", "Gasto"]):
            v = datos_mes[m][tipo]
            bh = ph * v / vmax if vmax else 0
            x0 = cx - ancho + j * ancho
            canvas.create_rectangle(x0, mt + ph - bh, x0 + ancho - 2, mt + ph,
                                    fill=COLOR_TIPO[tipo], outline="")
        canvas.create_text(cx, mt + ph + 14, text=MESES_CORTO[m - 1],
                           fill=GRIS, font=fuente(8))
    canvas.create_rectangle(ml, 2, ml + 10, 12, fill=VERDE, outline="")
    canvas.create_text(ml + 14, 7, anchor="w", text="Ingresos", font=fuente(8), fill=TEXTO)
    canvas.create_rectangle(ml + 82, 2, ml + 92, 12, fill=ROJO, outline="")
    canvas.create_text(ml + 96, 7, anchor="w", text="Gastos", font=fuente(8), fill=TEXTO)


def dibujar_dona(canvas, categorias):
    canvas.delete("all")
    w, h = canvas.winfo_width(), canvas.winfo_height()
    if w < 80 or h < 80:
        return
    total = sum(v for _, v in categorias)
    if total <= 0:
        canvas.create_text(w / 2, h / 2, text="Sin gastos en el periodo",
                           fill=GRIS, font=fuente(10))
        return
    d = min(h - 30, 190)
    x0, y0 = 18, (h - d) / 2
    inicio = 90
    for i, (nombre, valor) in enumerate(categorias[:8]):
        extent = -360 * valor / total
        canvas.create_arc(x0, y0, x0 + d, y0 + d, start=inicio, extent=extent,
                          fill=PALETA[i % len(PALETA)], outline="white", width=2,
                          style="pieslice")
        inicio += extent
    r = d * 0.30
    cx, cy = x0 + d / 2, y0 + d / 2
    canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=CARD, outline="")
    canvas.create_text(cx, cy - 9, text="Gastos", fill=GRIS, font=fuente(8))
    canvas.create_text(cx, cy + 9, text=db.soles(total), fill=TEXTO, font=fuente(10, True))
    lx = x0 + d + 22
    ly = max(16, (h - min(len(categorias), 8) * 24) / 2)
    for i, (nombre, valor) in enumerate(categorias[:8]):
        y = ly + i * 24
        canvas.create_rectangle(lx, y - 6, lx + 11, y + 5,
                                fill=PALETA[i % len(PALETA)], outline="")
        etiqueta = nombre if len(nombre) <= 26 else nombre[:25] + "…"
        canvas.create_text(lx + 17, y, anchor="w", fill=TEXTO, font=fuente(8),
                           text=f"{etiqueta}  {valor / total * 100:.1f}%")


def dibujar_linea_saldo(canvas, datos_mes):
    canvas.delete("all")
    w, h = canvas.winfo_width(), canvas.winfo_height()
    if w < 80 or h < 80:
        return
    acumulado, saldo = [], 0.0
    for m in range(1, 13):
        d = datos_mes[m]
        saldo += d["Ingreso"] - d["Gasto"] - d["Ahorro"] - d["Inversión"]
        acumulado.append(saldo)
    ml, mr, mt, mb = 62, 16, 16, 30
    pw, ph = w - ml - mr, h - mt - mb
    vmax = max(max(acumulado), 0) * 1.15 or 100
    vmin = min(min(acumulado), 0) * 1.15
    rango = (vmax - vmin) or 100

    def Y(v):
        return mt + ph - (v - vmin) / rango * ph

    for i in range(5):
        v = vmin + rango * i / 4
        canvas.create_line(ml, Y(v), ml + pw, Y(v), fill="#E2E8F0")
        canvas.create_text(ml - 6, Y(v), anchor="e", fill=GRIS, font=fuente(8),
                           text=f"S/ {v:,.0f}")
    puntos = []
    for i, v in enumerate(acumulado):
        x = ml + pw * i / 11
        puntos += [x, Y(v)]
        canvas.create_text(x, mt + ph + 14, text=MESES_CORTO[i],
                           fill=GRIS, font=fuente(8))
    if len(puntos) >= 4:
        canvas.create_polygon([ml, Y(0)] + puntos + [ml + pw, Y(0)],
                              fill="#CCFBF1", outline="")
        canvas.create_line(*puntos, fill=TEAL, width=3, smooth=True)
    for i, v in enumerate(acumulado):
        x = ml + pw * i / 11
        canvas.create_oval(x - 4, Y(v) - 4, x + 4, Y(v) + 4,
                           fill=TEAL, outline="white", width=2)


# ================= Dialogos =================
class DialogoMovimiento(tk.Toplevel):
    def __init__(self, master, movimiento=None):
        super().__init__(master)
        self.title("Editar movimiento" if movimiento else "Nuevo movimiento")
        self.resizable(False, False)
        self.configure(bg=CARD)
        self.resultado = None
        self.movimiento = movimiento
        m = movimiento or {}
        pad = {"padx": 14, "pady": 5, "sticky": "w"}

        tk.Label(self, text="Fecha (AAAA-MM-DD)", bg=CARD, font=fuente(9, True)).grid(row=0, column=0, **pad)
        self.fecha = tk.Entry(self, width=32, font=fuente(10))
        self.fecha.insert(0, m.get("fecha", date.today().isoformat()))
        self.fecha.grid(row=0, column=1, **pad)

        tk.Label(self, text="Tipo", bg=CARD, font=fuente(9, True)).grid(row=1, column=0, **pad)
        self.tipo = ttk.Combobox(self, values=db.TIPOS, state="readonly", width=30)
        self.tipo.set(m.get("tipo", "Gasto"))
        self.tipo.grid(row=1, column=1, **pad)
        self.tipo.bind("<<ComboboxSelected>>", self._categorias)

        tk.Label(self, text="Categoría", bg=CARD, font=fuente(9, True)).grid(row=2, column=0, **pad)
        self.categoria = ttk.Combobox(self, width=30)
        self.categoria.grid(row=2, column=1, **pad)
        self._categorias()
        if m.get("categoria"):
            self.categoria.set(m["categoria"])

        tk.Label(self, text="Descripción", bg=CARD, font=fuente(9, True)).grid(row=3, column=0, **pad)
        self.descripcion = tk.Entry(self, width=32, font=fuente(10))
        self.descripcion.insert(0, m.get("descripcion", ""))
        self.descripcion.grid(row=3, column=1, **pad)

        tk.Label(self, text="Monto (S/)", bg=CARD, font=fuente(9, True)).grid(row=4, column=0, **pad)
        self.monto = tk.Entry(self, width=32, font=fuente(10))
        self.monto.insert(0, str(m.get("monto", "")))
        self.monto.grid(row=4, column=1, **pad)

        tk.Label(self, text="Método de pago", bg=CARD, font=fuente(9, True)).grid(row=5, column=0, **pad)
        self.metodo = ttk.Combobox(self, values=db.METODOS_PAGO, width=30)
        self.metodo.set(m.get("metodo_pago", "Efectivo"))
        self.metodo.grid(row=5, column=1, **pad)

        botones = tk.Frame(self, bg=CARD)
        botones.grid(row=6, column=0, columnspan=2, pady=14)
        tk.Button(botones, text="Guardar", bg=TEAL, fg="white", font=fuente(10, True),
                  relief="flat", padx=22, pady=6, command=self._guardar).pack(side="left", padx=6)
        tk.Button(botones, text="Cancelar", bg="#E2E8F0", font=fuente(10),
                  relief="flat", padx=18, pady=6, command=self.destroy).pack(side="left", padx=6)
        self.transient(master)
        self.grab_set()

    def _categorias(self, _=None):
        valores = db.CATEGORIAS.get(self.tipo.get(), [])
        self.categoria["values"] = valores
        if self.categoria.get() not in valores and valores:
            self.categoria.set(valores[0])

    def _guardar(self):
        try:
            datetime.strptime(self.fecha.get().strip(), "%Y-%m-%d")
            monto = float(self.monto.get().replace(",", ".").replace("S/", "").strip())
            if monto <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos inválidos",
                                 "Revisa la fecha (AAAA-MM-DD) y que el monto en S/ sea mayor que 0.",
                                 parent=self)
            return
        self.resultado = (self.fecha.get().strip(), self.tipo.get(),
                          self.categoria.get().strip() or "Otros",
                          self.descripcion.get().strip(), monto, self.metodo.get())
        self.destroy()


class DialogoMeta(tk.Toplevel):
    def __init__(self, master, meta=None):
        super().__init__(master)
        self.title("Editar meta" if meta else "Nueva meta financiera")
        self.resizable(False, False)
        self.configure(bg=CARD)
        self.resultado = None
        m = meta or {}
        campos = [("Nombre de la meta", m.get("nombre", "")),
                  ("Monto objetivo (S/)", m.get("monto_objetivo", "")),
                  ("Monto actual (S/)", m.get("monto_actual", "0")),
                  ("Fecha límite (AAAA-MM-DD)", m.get("fecha_limite", "")),
                  ("Descripción", m.get("descripcion", ""))]
        self.entradas = []
        for i, (etiqueta, valor) in enumerate(campos):
            tk.Label(self, text=etiqueta, bg=CARD, font=fuente(9, True)).grid(
                row=i, column=0, padx=14, pady=5, sticky="w")
            e = tk.Entry(self, width=34, font=fuente(10))
            e.insert(0, str(valor))
            e.grid(row=i, column=1, padx=14, pady=5)
            self.entradas.append(e)
        botones = tk.Frame(self, bg=CARD)
        botones.grid(row=len(campos), column=0, columnspan=2, pady=14)
        tk.Button(botones, text="Guardar", bg=TEAL, fg="white", font=fuente(10, True),
                  relief="flat", padx=22, pady=6, command=self._guardar).pack(side="left", padx=6)
        tk.Button(botones, text="Cancelar", bg="#E2E8F0", font=fuente(10),
                  relief="flat", padx=18, pady=6, command=self.destroy).pack(side="left", padx=6)
        self.transient(master)
        self.grab_set()

    def _guardar(self):
        nombre, objetivo, actual, fecha_limite, descripcion = \
            [e.get().strip() for e in self.entradas]
        try:
            objetivo = float(objetivo.replace(",", "."))
            actual = float(actual.replace(",", ".") or 0)
            if not nombre or objetivo <= 0 or actual < 0:
                raise ValueError
            if fecha_limite:
                datetime.strptime(fecha_limite, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Datos inválidos",
                                 "Revisa el nombre, los montos en S/ y la fecha límite.",
                                 parent=self)
            return
        self.resultado = (nombre, objetivo, actual, fecha_limite, descripcion)
        self.destroy()


# ================= Aplicacion =================
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        db.init_db()
        self.title("Dashboard de Finanzas Personales — Perú (S/)")
        self.geometry("1320x820")
        self.minsize(1080, 680)
        self.configure(bg=BG)
        self.protegido = False
        self.pantalla_completa = False
        self.vista_actual = "dashboard"
        self.datos_mes = db.por_mes(date.today().year)
        self.categorias_gasto = []
        self._estilos()
        self._sidebar()
        self._contenido()
        self.bind("<F11>", lambda e: self.alternar_pantalla_completa())
        self.bind("<Escape>", lambda e: self._salir_pantalla_completa())
        self.bind("<F5>", lambda e: self.actualizar())
        self.mostrar("dashboard")
        self.actualizar()

    def _estilos(self):
        st = ttk.Style(self)
        try:
            st.theme_use("clam")
        except tk.TclError:
            pass
        st.configure("Treeview", font=fuente(10), rowheight=27,
                     background=CARD, fieldbackground=CARD, foreground=TEXTO)
        st.configure("Treeview.Heading", font=fuente(10, True),
                     background=NAVY, foreground="white", padding=6)
        st.map("Treeview", background=[("selected", "#CCFBF1")],
               foreground=[("selected", TEXTO)])
        st.configure("TCombobox", font=fuente(10), padding=4)

    # ---------- estructura ----------
    def _sidebar(self):
        barra = tk.Frame(self, bg=NAVY, width=228)
        barra.pack(side="left", fill="y")
        barra.pack_propagate(False)
        tk.Label(barra, text="💰", bg=NAVY, font=("Segoe UI", 30)).pack(pady=(24, 2))
        tk.Label(barra, text="Finanzas\nPersonales", bg=NAVY, fg="white",
                 font=fuente(17, True), justify="center").pack()
        tk.Label(barra, text="Perú  •  Soles (S/)  •  SQLite", bg=NAVY,
                 fg="#93C5FD", font=fuente(9)).pack(pady=(4, 26))
        self.botones_nav = {}
        for clave, texto in [("dashboard", "📊   Dashboard"),
                             ("resumen", "🧾   Tabla Resumen"),
                             ("metas", "🎯   Metas Financieras"),
                             ("datos", "🗂️   Datos")]:
            b = tk.Button(barra, text=texto, anchor="w", bg=NAVY, fg="white",
                          font=fuente(11), relief="flat", padx=22, pady=11,
                          activebackground=NAVY2, activeforeground="white",
                          command=lambda c=clave: self.mostrar(c))
            b.pack(fill="x", padx=10, pady=2)
            self.botones_nav[clave] = b
        tk.Frame(barra, bg=NAVY2, height=1).pack(fill="x", padx=18, pady=20)
        for texto, comando in [("🔄   Actualizar (F5)", self.actualizar),
                               ("⛶   Pantalla completa (F11)", self.alternar_pantalla_completa)]:
            tk.Button(barra, text=texto, anchor="w", bg=NAVY, fg="#CBD5E1",
                      font=fuente(10), relief="flat", padx=22, pady=8,
                      activebackground=NAVY2, activeforeground="white",
                      command=comando).pack(fill="x", padx=10)
        self.btn_proteger = tk.Button(
            barra, text="🔒   Proteger datos", anchor="w", bg=NAVY, fg="#CBD5E1",
            font=fuente(10), relief="flat", padx=22, pady=8,
            activebackground=NAVY2, activeforeground="white",
            command=self.alternar_proteccion)
        self.btn_proteger.pack(fill="x", padx=10)
        self.estado = tk.Label(barra, text="● Datos editables", bg=NAVY,
                               fg="#5EEAD4", font=fuente(9))
        self.estado.pack(side="bottom", pady=18)

    def _contenido(self):
        principal = tk.Frame(self, bg=BG)
        principal.pack(side="left", fill="both", expand=True)
        cabecera = tk.Frame(principal, bg=BG)
        cabecera.pack(fill="x", padx=22, pady=(18, 8))
        self.titulo = tk.Label(cabecera, text="Dashboard", bg=BG,
                               fg=TEXTO, font=fuente(21, True))
        self.titulo.pack(side="left")
        filtros = tk.Frame(cabecera, bg=BG)
        filtros.pack(side="right")
        tk.Label(filtros, text="Año:", bg=BG, font=fuente(10, True)).pack(side="left", padx=4)
        self.anio_var = tk.StringVar(value=str(date.today().year))
        self.combo_anio = ttk.Combobox(filtros, textvariable=self.anio_var,
                                       state="readonly", width=10)
        self.combo_anio.pack(side="left", padx=4)
        tk.Label(filtros, text="Mes:", bg=BG, font=fuente(10, True)).pack(side="left", padx=4)
        self.mes_var = tk.StringVar(value="Todos")
        self.combo_mes = ttk.Combobox(filtros, textvariable=self.mes_var,
                                      values=["Todos"] + db.MESES,
                                      state="readonly", width=13)
        self.combo_mes.pack(side="left", padx=4)
        self.combo_anio.bind("<<ComboboxSelected>>", lambda e: self.actualizar())
        self.combo_mes.bind("<<ComboboxSelected>>", lambda e: self.actualizar())

        self.vistas = {}
        for clave in ("dashboard", "resumen", "metas", "datos"):
            marco = tk.Frame(principal, bg=BG)
            marco.pack(fill="both", expand=True, padx=22, pady=(0, 18))
            self.vistas[clave] = marco
        self._vista_dashboard(self.vistas["dashboard"])
        self._vista_resumen(self.vistas["resumen"])
        self._vista_metas(self.vistas["metas"])
        self._vista_datos(self.vistas["datos"])

    def mostrar(self, clave):
        self.vista_actual = clave
        titulos = {"dashboard": "📊 Dashboard", "resumen": "🧾 Tabla Resumen",
                   "metas": "🎯 Metas Financieras", "datos": "🗂️ Datos"}
        self.titulo.config(text=titulos[clave])
        for nombre, marco in self.vistas.items():
            marco.pack_forget() if nombre != clave else None
        self.vistas[clave].pack(fill="both", expand=True, padx=22, pady=(0, 18))
        for nombre, boton in self.botones_nav.items():
            boton.config(bg=TEAL if nombre == clave else NAVY,
                         font=fuente(11, nombre == clave))
        self.after(60, self._dibujar_graficos)

    def filtro(self):
        anio = None if self.anio_var.get() == "Todos" else int(self.anio_var.get())
        mes = None if self.mes_var.get() == "Todos" else db.MESES.index(self.mes_var.get()) + 1
        return anio, mes

    # ---------- Dashboard ----------
    def _tarjeta(self, padre, titulo, color):
        marco = tk.Frame(padre, bg=CARD, highlightbackground="#E2E8F0",
                         highlightthickness=1)
        tk.Frame(marco, bg=color, height=5).pack(fill="x")
        tk.Label(marco, text=titulo, bg=CARD, fg=GRIS,
                 font=fuente(9, True)).pack(anchor="w", padx=14, pady=(10, 0))
        valor = tk.Label(marco, text="S/ 0.00", bg=CARD, fg=TEXTO, font=fuente(17, True))
        valor.pack(anchor="w", padx=14)
        detalle = tk.Label(marco, text="", bg=CARD, fg=GRIS, font=fuente(9))
        detalle.pack(anchor="w", padx=14, pady=(0, 10))
        return marco, valor, detalle

    def _vista_dashboard(self, padre):
        fila_kpi = tk.Frame(padre, bg=BG)
        fila_kpi.pack(fill="x", pady=(4, 12))
        self.kpis = {}
        for clave, titulo, color in [
                ("Ingreso", "INGRESOS TOTALES", VERDE),
                ("Gasto", "GASTOS TOTALES", ROJO),
                ("Ahorro_neto", "AHORRO NETO", AZUL),
                ("Inversión", "INVERSIÓN", MORADO),
                ("Saldo", "SALDO DISPONIBLE", TEAL)]:
            tarjeta, valor, detalle = self._tarjeta(fila_kpi, titulo, color)
            tarjeta.pack(side="left", fill="both", expand=True, padx=5)
            self.kpis[clave] = (valor, detalle)

        fila_media = tk.Frame(padre, bg=BG)
        fila_media.pack(fill="both", expand=True, pady=5)
        izq = tk.Frame(fila_media, bg=CARD, highlightbackground="#E2E8F0",
                       highlightthickness=1)
        izq.pack(side="left", fill="both", expand=True, padx=(0, 6))
        tk.Label(izq, text="Ingresos vs Gastos por mes", bg=CARD,
                 font=fuente(12, True), fg=TEXTO).pack(anchor="w", padx=14, pady=(10, 0))
        self.canvas_barras = tk.Canvas(izq, bg=CARD, highlightthickness=0, height=250)
        self.canvas_barras.pack(fill="both", expand=True, padx=8, pady=8)
        self.canvas_barras.bind("<Configure>", lambda e: self._dibujar_graficos())

        der = tk.Frame(fila_media, bg=CARD, highlightbackground="#E2E8F0",
                       highlightthickness=1, width=460)
        der.pack(side="right", fill="both", padx=(6, 0))
        der.pack_propagate(False)
        tk.Label(der, text="Gastos por categoría", bg=CARD,
                 font=fuente(12, True), fg=TEXTO).pack(anchor="w", padx=14, pady=(10, 0))
        self.canvas_dona = tk.Canvas(der, bg=CARD, highlightthickness=0, height=250)
        self.canvas_dona.pack(fill="both", expand=True, padx=8, pady=8)
        self.canvas_dona.bind("<Configure>", lambda e: self._dibujar_graficos())

        fila_baja = tk.Frame(padre, bg=BG)
        fila_baja.pack(fill="both", expand=True, pady=5)
        izq2 = tk.Frame(fila_baja, bg=CARD, highlightbackground="#E2E8F0",
                        highlightthickness=1)
        izq2.pack(side="left", fill="both", expand=True, padx=(0, 6))
        tk.Label(izq2, text="Saldo acumulado del año (S/)", bg=CARD,
                 font=fuente(12, True), fg=TEXTO).pack(anchor="w", padx=14, pady=(10, 0))
        self.canvas_linea = tk.Canvas(izq2, bg=CARD, highlightthickness=0, height=190)
        self.canvas_linea.pack(fill="both", expand=True, padx=8, pady=8)
        self.canvas_linea.bind("<Configure>", lambda e: self._dibujar_graficos())

        der2 = tk.Frame(fila_baja, bg=CARD, highlightbackground="#E2E8F0",
                        highlightthickness=1, width=460)
        der2.pack(side="right", fill="both", padx=(6, 0))
        der2.pack_propagate(False)
        tk.Label(der2, text="🏆 Top categorías de gasto", bg=CARD,
                 font=fuente(12, True), fg=TEXTO).pack(anchor="w", padx=14, pady=(10, 6))
        self.top_gastos = []
        for _ in range(5):
            etiqueta = tk.Label(der2, text="—", bg=CARD, fg=TEXTO,
                                font=fuente(10), anchor="w")
            etiqueta.pack(fill="x", padx=16, pady=4)
            self.top_gastos.append(etiqueta)

    def _dibujar_graficos(self):
        if self.vista_actual != "dashboard":
            return
        dibujar_barras_mensuales(self.canvas_barras, self.datos_mes)
        dibujar_dona(self.canvas_dona, self.categorias_gasto)
        dibujar_linea_saldo(self.canvas_linea, self.datos_mes)

    # ---------- Resumen ----------
    def _vista_resumen(self, padre):
        tk.Label(padre, text="Resumen mensual (tabla dinámica)", bg=BG,
                 font=fuente(13, True), fg=TEXTO).pack(anchor="w", pady=(6, 6))
        columnas = ("mes", "ingresos", "gastos", "ahorro", "inversion", "saldo")
        self.tabla_mensual = ttk.Treeview(padre, columns=columnas,
                                          show="headings", height=13)
        for col, texto, ancho in [("mes", "Mes", 150), ("ingresos", "Ingresos (S/)", 170),
                                  ("gastos", "Gastos (S/)", 170), ("ahorro", "Ahorro (S/)", 160),
                                  ("inversion", "Inversión (S/)", 170), ("saldo", "Saldo del mes (S/)", 190)]:
            self.tabla_mensual.heading(col, text=texto)
            self.tabla_mensual.column(col, width=ancho, anchor="e" if col != "mes" else "w")
        self.tabla_mensual.tag_configure("total", font=fuente(10, True),
                                         background="#E0F2FE")
        self.tabla_mensual.pack(fill="x")

        tk.Label(padre, text="Resumen por categoría", bg=BG,
                 font=fuente(13, True), fg=TEXTO).pack(anchor="w", pady=(18, 6))
        columnas2 = ("tipo", "categoria", "movimientos", "total", "porcentaje")
        self.tabla_categorias = ttk.Treeview(padre, columns=columnas2,
                                             show="headings", height=10)
        for col, texto, ancho in [("tipo", "Tipo", 140), ("categoria", "Categoría", 340),
                                  ("movimientos", "Movimientos", 140),
                                  ("total", "Total (S/)", 180), ("porcentaje", "% del tipo", 130)]:
            self.tabla_categorias.heading(col, text=texto)
            self.tabla_categorias.column(col, width=ancho,
                                         anchor="e" if col in ("movimientos", "total", "porcentaje") else "w")
        self.tabla_categorias.pack(fill="both", expand=True)

    # ---------- Metas ----------
    def _vista_metas(self, padre):
        barra = tk.Frame(padre, bg=BG)
        barra.pack(fill="x", pady=(6, 10))
        tk.Label(barra, text="Controla el avance de cada objetivo en soles",
                 bg=BG, fg=GRIS, font=fuente(10)).pack(side="left")
        tk.Button(barra, text="＋ Nueva meta", bg=TEAL, fg="white",
                  font=fuente(10, True), relief="flat", padx=16, pady=7,
                  command=lambda: self.editar_meta()).pack(side="right")
        lienzo = tk.Canvas(padre, bg=BG, highlightthickness=0)
        scroll = ttk.Scrollbar(padre, orient="vertical", command=lienzo.yview)
        self.marco_metas = tk.Frame(lienzo, bg=BG)
        self.marco_metas.bind("<Configure>",
                              lambda e: lienzo.configure(scrollregion=lienzo.bbox("all")))
        ventana = lienzo.create_window((0, 0), window=self.marco_metas, anchor="nw")
        lienzo.bind("<Configure>", lambda e: lienzo.itemconfig(ventana, width=e.width))
        lienzo.configure(yscrollcommand=scroll.set)
        lienzo.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def _refrescar_metas(self):
        for hijo in self.marco_metas.winfo_children():
            hijo.destroy()
        metas = db.listar_metas()
        if not metas:
            tk.Label(self.marco_metas, text="Aún no tienes metas. Crea la primera con ＋ Nueva meta.",
                     bg=BG, fg=GRIS, font=fuente(11)).pack(pady=30)
            return
        for meta in metas:
            tarjeta = tk.Frame(self.marco_metas, bg=CARD,
                               highlightbackground="#E2E8F0", highlightthickness=1)
            tarjeta.pack(fill="x", padx=4, pady=6)
            porcentaje = min(100, meta["monto_actual"] / meta["monto_objetivo"] * 100) \
                if meta["monto_objetivo"] else 0
            falta = max(0, meta["monto_objetivo"] - meta["monto_actual"])
            cab = tk.Frame(tarjeta, bg=CARD)
            cab.pack(fill="x", padx=16, pady=(12, 2))
            tk.Label(cab, text=f"🎯 {meta['nombre']}", bg=CARD,
                     font=fuente(13, True), fg=TEXTO).pack(side="left")
            tk.Label(cab, text=f"{porcentaje:.1f}%", bg=CARD,
                     font=fuente(14, True), fg=TEAL).pack(side="right")
            detalle = f"{db.soles(meta['monto_actual'])} de {db.soles(meta['monto_objetivo'])}" \
                      f"   •   Te faltan {db.soles(falta)}"
            if meta["fecha_limite"]:
                detalle += f"   •   Fecha límite: {meta['fecha_limite']}"
            if meta["descripcion"]:
                detalle += f"   •   {meta['descripcion']}"
            tk.Label(tarjeta, text=detalle, bg=CARD, fg=GRIS,
                     font=fuente(10)).pack(anchor="w", padx=16)
            barra = ttk.Progressbar(tarjeta, maximum=100, value=porcentaje)
            barra.pack(fill="x", padx=16, pady=10)
            botones = tk.Frame(tarjeta, bg=CARD)
            botones.pack(anchor="e", padx=12, pady=(0, 12))
            for texto, color, comando in [
                    ("＋ Aportar", TEAL, lambda m=meta: self.aportar(m)),
                    ("Editar", AZUL, lambda m=meta: self.editar_meta(m)),
                    ("Eliminar", ROJO, lambda m=meta: self.eliminar_meta(m))]:
                tk.Button(botones, text=texto, bg=color, fg="white",
                          font=fuente(9, True), relief="flat", padx=12, pady=5,
                          command=comando).pack(side="left", padx=4)

    # ---------- Datos ----------
    def _vista_datos(self, padre):
        barra = tk.Frame(padre, bg=BG)
        barra.pack(fill="x", pady=(6, 10))
        tk.Label(barra, text="Buscar:", bg=BG, font=fuente(10, True)).pack(side="left")
        self.busqueda = tk.Entry(barra, width=26, font=fuente(10))
        self.busqueda.pack(side="left", padx=6)
        self.busqueda.bind("<KeyRelease>", lambda e: self._refrescar_datos())
        self.tipo_filtro = ttk.Combobox(barra, values=["Todos"] + db.TIPOS,
                                        state="readonly", width=13)
        self.tipo_filtro.set("Todos")
        self.tipo_filtro.pack(side="left", padx=6)
        self.tipo_filtro.bind("<<ComboboxSelected>>", lambda e: self._refrescar_datos())
        for texto, color, comando in [
                ("＋ Nuevo", TEAL, lambda: self.editar_movimiento()),
                ("Editar", AZUL, self.editar_seleccionado),
                ("Eliminar", ROJO, self.eliminar_seleccionado),
                ("Exportar CSV", NAVY2, self.exportar_csv)]:
            tk.Button(barra, text=texto, bg=color, fg="white",
                      font=fuente(10, True), relief="flat", padx=14, pady=7,
                      command=comando).pack(side="left", padx=4)
        columnas = ("fecha", "tipo", "categoria", "descripcion", "metodo", "monto")
        self.tabla_datos = ttk.Treeview(padre, columns=columnas, show="headings")
        for col, texto, ancho in [("fecha", "Fecha", 110), ("tipo", "Tipo", 110),
                                  ("categoria", "Categoría", 240),
                                  ("descripcion", "Descripción", 320),
                                  ("metodo", "Método de pago", 180), ("monto", "Monto", 140)]:
            self.tabla_datos.heading(col, text=texto)
            self.tabla_datos.column(col, width=ancho,
                                    anchor="e" if col == "monto" else "w")
        for tipo, color in COLOR_TIPO.items():
            self.tabla_datos.tag_configure(tipo, foreground=color)
        scroll = ttk.Scrollbar(padre, orient="vertical", command=self.tabla_datos.yview)
        self.tabla_datos.configure(yscrollcommand=scroll.set)
        self.tabla_datos.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tabla_datos.bind("<Double-1>", lambda e: self.editar_seleccionado())
        pie = tk.Frame(padre, bg=BG)
        pie.pack(fill="x", pady=8)
        tk.Button(pie, text="↺ Recargar datos de ejemplo", bg="#E2E8F0",
                  font=fuente(9), relief="flat", padx=12, pady=6,
                  command=self.recargar_ejemplo).pack(side="left")
        tk.Button(pie, text="🗑 Vaciar todos los datos", bg="#FEE2E2", fg=ROJO,
                  font=fuente(9), relief="flat", padx=12, pady=6,
                  command=self.vaciar).pack(side="left", padx=8)
        self.total_datos = tk.Label(pie, text="", bg=BG, fg=GRIS, font=fuente(9))
        self.total_datos.pack(side="right")

    def _refrescar_datos(self):
        anio, mes = self.filtro()
        movimientos = db.listar_movimientos(anio, mes, self.tipo_filtro.get(),
                                            self.busqueda.get().strip())
        self.movimientos_actuales = {m["id"]: m for m in movimientos}
        for fila in self.tabla_datos.get_children():
            self.tabla_datos.delete(fila)
        for m in movimientos:
            signo = "+" if m["tipo"] == "Ingreso" else "-"
            self.tabla_datos.insert(
                "", "end", iid=str(m["id"]), tags=(m["tipo"],),
                values=(m["fecha"], m["tipo"], m["categoria"], m["descripcion"],
                        m["metodo_pago"], f"{signo} {db.soles(m['monto'])}"))
        self.total_datos.config(text=f"{len(movimientos)} movimientos  •  Base de datos: finanzas.db (SQLite)")

    # ---------- Actualizar todo ----------
    def actualizar(self):
        anios = db.anios_disponibles()
        seleccion = self.anio_var.get()
        self.combo_anio["values"] = ["Todos"] + [str(a) for a in anios]
        if seleccion not in self.combo_anio["values"]:
            self.anio_var.set(str(anios[0]))
        anio, mes = self.filtro()
        totales = db.totales(anio, mes)
        detalles = {
            "Ingreso": "Sueldo, negocio y otros",
            "Gasto": "Todos tus egresos del periodo",
            "Ahorro_neto": f"Tasa de ahorro: {totales['Tasa_ahorro']:.1f}%",
            "Inversión": "Fondos, bolsa y negocio",
            "Saldo": "Ingresos − gastos − ahorro − inversión",
        }
        for clave, (valor, detalle) in self.kpis.items():
            valor.config(text=db.soles(totales[clave]),
                         fg=ROJO if totales[clave] < 0 else TEXTO)
            detalle.config(text=detalles[clave])
        anio_grafico = anio or anios[0]
        self.datos_mes = db.por_mes(anio_grafico)
        self.categorias_gasto = db.por_categoria(anio, mes, "Gasto")
        for i, etiqueta in enumerate(self.top_gastos):
            if i < len(self.categorias_gasto):
                nombre, valor = self.categorias_gasto[i]
                etiqueta.config(text=f"{i + 1}.  {nombre}   —   {db.soles(valor)}")
            else:
                etiqueta.config(text="—")
        # Resumen mensual
        for fila in self.tabla_mensual.get_children():
            self.tabla_mensual.delete(fila)
        sumas = {t: 0.0 for t in db.TIPOS}
        for m in range(1, 13):
            d = self.datos_mes[m]
            for t in db.TIPOS:
                sumas[t] += d[t]
            saldo_mes = d["Ingreso"] - d["Gasto"] - d["Ahorro"] - d["Inversión"]
            self.tabla_mensual.insert("", "end", values=(
                db.MESES[m - 1], db.soles(d["Ingreso"]), db.soles(d["Gasto"]),
                db.soles(d["Ahorro"]), db.soles(d["Inversión"]), db.soles(saldo_mes)))
        self.tabla_mensual.insert("", "end", tags=("total",), values=(
            "TOTAL AÑO", db.soles(sumas["Ingreso"]), db.soles(sumas["Gasto"]),
            db.soles(sumas["Ahorro"]), db.soles(sumas["Inversión"]),
            db.soles(sumas["Ingreso"] - sumas["Gasto"] - sumas["Ahorro"] - sumas["Inversión"])))
        # Resumen por categoria
        for fila in self.tabla_categorias.get_children():
            self.tabla_categorias.delete(fila)
        for r in db.resumen_categorias(anio, mes):
            base = totales[r["tipo"]]
            porcentaje = r["total"] / base * 100 if base else 0
            self.tabla_categorias.insert("", "end", values=(
                r["tipo"], r["categoria"], r["n"], db.soles(r["total"]),
                f"{porcentaje:.1f}%"))
        self._refrescar_metas()
        self._refrescar_datos()
        self.after(60, self._dibujar_graficos)

    # ---------- Acciones ----------
    def _permitido(self):
        if self.protegido:
            messagebox.showwarning("Datos protegidos",
                                   "El dashboard está protegido. Desprotégelo con tu PIN para editar.")
            return False
        return True

    def editar_movimiento(self, movimiento=None):
        if not self._permitido():
            return
        dialogo = DialogoMovimiento(self, movimiento)
        self.wait_window(dialogo)
        if dialogo.resultado:
            if movimiento:
                db.actualizar_movimiento(movimiento["id"], *dialogo.resultado)
            else:
                db.agregar_movimiento(*dialogo.resultado)
            self.actualizar()

    def _seleccionado(self):
        seleccion = self.tabla_datos.selection()
        if not seleccion:
            messagebox.showinfo("Sin selección", "Selecciona primero un movimiento de la tabla.")
            return None
        return self.movimientos_actuales.get(int(seleccion[0]))

    def editar_seleccionado(self):
        movimiento = self._seleccionado()
        if movimiento:
            self.editar_movimiento(movimiento)

    def eliminar_seleccionado(self):
        if not self._permitido():
            return
        movimiento = self._seleccionado()
        if movimiento and messagebox.askyesno(
                "Eliminar", f"¿Eliminar «{movimiento['descripcion'] or movimiento['categoria']}» "
                            f"por {db.soles(movimiento['monto'])}?"):
            db.eliminar_movimiento(movimiento["id"])
            self.actualizar()

    def editar_meta(self, meta=None):
        if not self._permitido():
            return
        dialogo = DialogoMeta(self, meta)
        self.wait_window(dialogo)
        if dialogo.resultado:
            if meta:
                db.actualizar_meta(meta["id"], *dialogo.resultado)
            else:
                db.agregar_meta(*dialogo.resultado)
            self.actualizar()

    def aportar(self, meta):
        if not self._permitido():
            return
        monto = simpledialog.askfloat(
            "Aportar a la meta", f"¿Cuánto aportas en S/ a «{meta['nombre']}»?",
            parent=self, minvalue=0.01)
        if monto:
            db.aportar_meta(meta["id"], monto)
            self.actualizar()

    def eliminar_meta(self, meta):
        if self._permitido() and messagebox.askyesno(
                "Eliminar meta", f"¿Eliminar la meta «{meta['nombre']}»?"):
            db.eliminar_meta(meta["id"])
            self.actualizar()

    def exportar_csv(self):
        anio, mes = self.filtro()
        movimientos = db.listar_movimientos(anio, mes, self.tipo_filtro.get(),
                                            self.busqueda.get().strip())
        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV", "*.csv")],
            initialfile="finanzas_personales.csv")
        if not ruta:
            return
        with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.writer(archivo, delimiter=";")
            escritor.writerow(["Fecha", "Tipo", "Categoría", "Descripción",
                               "Método de pago", "Monto (S/)"])
            for m in movimientos:
                escritor.writerow([m["fecha"], m["tipo"], m["categoria"],
                                   m["descripcion"], m["metodo_pago"],
                                   f"{m['monto']:.2f}"])
        messagebox.showinfo("Exportado", f"Se exportaron {len(movimientos)} movimientos a CSV.")

    def recargar_ejemplo(self):
        if self._permitido() and messagebox.askyesno(
                "Datos de ejemplo", "Esto reemplaza tus datos por los de ejemplo. ¿Continuar?"):
            db.recargar_ejemplo()
            self.actualizar()

    def vaciar(self):
        if self._permitido() and messagebox.askyesno(
                "Vaciar datos", "Se eliminarán TODOS los movimientos y metas. ¿Continuar?"):
            db.vaciar_datos()
            self.actualizar()

    def alternar_pantalla_completa(self):
        self.pantalla_completa = not self.pantalla_completa
        self.attributes("-fullscreen", self.pantalla_completa)
        self.after(80, self._dibujar_graficos)

    def _salir_pantalla_completa(self):
        if self.pantalla_completa:
            self.alternar_pantalla_completa()

    def alternar_proteccion(self):
        if not self.protegido:
            if not db.pin_configurado():
                pin = simpledialog.askstring(
                    "Crear PIN", "Crea un PIN para proteger tus datos:",
                    parent=self, show="*")
                if not pin:
                    return
                confirmacion = simpledialog.askstring(
                    "Confirmar PIN", "Repite el PIN:", parent=self, show="*")
                if pin != confirmacion:
                    messagebox.showerror("PIN", "Los PIN no coinciden.")
                    return
                db.guardar_pin(pin)
            self.protegido = True
            self.btn_proteger.config(text="🔓   Desproteger datos")
            self.estado.config(text="🔒 Datos protegidos", fg="#FCA5A5")
        else:
            pin = simpledialog.askstring("Desproteger", "Ingresa tu PIN:",
                                         parent=self, show="*")
            if pin is None:
                return
            if not db.verificar_pin(pin):
                messagebox.showerror("PIN incorrecto", "El PIN ingresado no es correcto.")
                return
            self.protegido = False
            self.btn_proteger.config(text="🔒   Proteger datos")
            self.estado.config(text="● Datos editables", fg="#5EEAD4")


if __name__ == "__main__":
    App().mainloop()
