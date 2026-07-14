#!/usr/bin/env python3
"""Instala el autoarranque del puente XML-RPC en FreeCAD GUI.

Crea un mini-módulo `MCPBridge` en el directorio `Mod/` del usuario cuyo
`InitGui.py` carga `scripts/freecad_rpc_server.py` (de este repo) unos segundos
después de abrir FreeCAD. Así el puente del flujo MCP/watcher queda disponible
en el puerto 9875 sin tener que pegarlo en la consola Python en cada sesión.

Detecta las ubicaciones habituales de `Mod/` (instalación nativa, Flatpak y
macOS) e instala en todas las que existan.

Uso:
    python3 scripts/install_rpc_autostart.py            # instalar
    python3 scripts/install_rpc_autostart.py --uninstall
"""

import argparse
import os
import platform
import shutil
import sys

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
RPC_SERVER_PATH = os.path.join(SCRIPT_DIR, "freecad_rpc_server.py")

MODULE_NAME = "MCPBridge"

# Segundos de espera tras abrir la GUI antes de arrancar el puente
STARTUP_DELAY_MS = 3000

INIT_GUI_TEMPLATE = '''"""Autoarranque del puente XML-RPC para el flujo MCP/watcher.

Generado por scripts/install_rpc_autostart.py — no editar a mano.
Para desinstalar: python3 scripts/install_rpc_autostart.py --uninstall
"""

RPC_SERVER_PATH = {rpc_server_path!r}


def _start_mcp_bridge():
    import os
    import FreeCAD
    if not os.path.exists(RPC_SERVER_PATH):
        FreeCAD.Console.PrintWarning(
            "[MCPBridge] No se encontró el puente en " + RPC_SERVER_PATH +
            ". Reinstala con scripts/install_rpc_autostart.py\\n")
        return
    try:
        with open(RPC_SERVER_PATH, "r", encoding="utf-8") as _f:
            _src = _f.read()
        exec(compile(_src, RPC_SERVER_PATH, "exec"), {{"__file__": RPC_SERVER_PATH}})
    except Exception as e:
        FreeCAD.Console.PrintError("[MCPBridge] Error al iniciar el puente: %s\\n" % e)


try:
    from PySide import QtCore
except ImportError:
    try:
        from PySide2 import QtCore
    except ImportError:
        from PySide6 import QtCore

QtCore.QTimer.singleShot({delay_ms}, _start_mcp_bridge)
'''


def candidate_mod_dirs():
    """Retorna las rutas `Mod/` de FreeCAD cuyo directorio de datos existe."""
    home = os.path.expanduser("~")
    if platform.system() == "Darwin":
        data_dirs = [os.path.join(home, "Library", "Application Support", "FreeCAD")]
    else:
        data_dirs = [
            os.path.join(home, ".local", "share", "FreeCAD"),
            # Sandbox de la instalación Flatpak
            os.path.join(home, ".var", "app", "org.freecad.FreeCAD",
                         "data", "FreeCAD"),
        ]
    return [os.path.join(d, "Mod") for d in data_dirs if os.path.isdir(d)]


def install(mod_dirs):
    if not mod_dirs:
        print("No se encontró ningún directorio de datos de FreeCAD.", file=sys.stderr)
        print("Abre FreeCAD al menos una vez (para que cree su configuración) "
              "y vuelve a ejecutar este script.", file=sys.stderr)
        return 1

    content = INIT_GUI_TEMPLATE.format(
        rpc_server_path=RPC_SERVER_PATH, delay_ms=STARTUP_DELAY_MS)
    for mod_dir in mod_dirs:
        module_dir = os.path.join(mod_dir, MODULE_NAME)
        os.makedirs(module_dir, exist_ok=True)
        init_gui = os.path.join(module_dir, "InitGui.py")
        with open(init_gui, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Instalado: {init_gui}")
    print("\nListo. La próxima vez que abras FreeCAD GUI, el puente XML-RPC "
          "arrancará solo (puerto 9875).")
    return 0


def uninstall(mod_dirs):
    removed = False
    for mod_dir in mod_dirs:
        module_dir = os.path.join(mod_dir, MODULE_NAME)
        if os.path.isdir(module_dir):
            shutil.rmtree(module_dir)
            print(f"Eliminado: {module_dir}")
            removed = True
    if not removed:
        print("No había ninguna instalación de MCPBridge que eliminar.")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Instala/desinstala el autoarranque del puente XML-RPC en FreeCAD.")
    parser.add_argument("--uninstall", action="store_true",
                        help="Eliminar el autoarranque instalado")
    args = parser.parse_args()

    mod_dirs = candidate_mod_dirs()
    if args.uninstall:
        sys.exit(uninstall(mod_dirs))
    sys.exit(install(mod_dirs))


if __name__ == "__main__":
    main()
