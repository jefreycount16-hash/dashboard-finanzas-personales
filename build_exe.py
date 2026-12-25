"""
Crea el ejecutable .exe de Windows automaticamente.
- Instala PyInstaller si no existe (unico requisito, solo para compilar).
- La aplicacion en si usa solo la libreria estandar: el .exe resultante
  funciona sin Python, sin internet y sin instalar nada mas.
"""
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
NOMBRE = "DashboardFinanzasPersonales"


def ejecutar(comando):
    print(">", " ".join(comando))
    return subprocess.call(comando, cwd=BASE)


def main():
    print("=" * 60)
    print(" Creando", NOMBRE + ".exe")
    print("=" * 60)
    try:
        import PyInstaller  # noqa: F401
        print("PyInstaller ya esta instalado.")
    except ImportError:
        print("Instalando PyInstaller automaticamente...")
        ejecutar([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        codigo = ejecutar([sys.executable, "-m", "pip", "install", "pyinstaller"])
        if codigo != 0:
            print("ERROR: no se pudo instalar PyInstaller. Revisa tu conexion.")
            return codigo
    codigo = ejecutar([
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--onefile", "--windowed",
        "--name", NOMBRE, "main.py",
    ])
    origen = os.path.join(BASE, "dist", NOMBRE + ".exe")
    destino = os.path.join(BASE, NOMBRE + ".exe")
    if codigo == 0 and os.path.exists(origen):
        shutil.copy2(origen, destino)
        print("\nLISTO:", destino)
        print("Ese .exe ya funciona solo: doble clic y listo.")
        print("La base de datos finanzas.db se crea junto al .exe.")
        return 0
    print("\nERROR: no se genero el .exe. Revisa los mensajes anteriores.")
    return codigo or 1


if __name__ == "__main__":
    sys.exit(main())
