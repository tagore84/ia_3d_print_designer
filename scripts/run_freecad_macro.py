#!/usr/bin/env python3
"""Script CLI para ejecutar macros de FreeCAD y opcionalmente abrirlas en el Slicer.

Permite automatizar el flujo de trabajo:
  Python Macro -> FreeCAD Headless -> Exportar STL/STEP -> Abrir Slicer (BambuStudio/OrcaSlicer)

Autodetección por sistema operativo (en este orden):
- macOS: `FREECAD_COMMAND` -> app oficial (/Applications/FreeCAD.app) -> PATH.
- Linux: `FREECAD_COMMAND` -> `freecadcmd` en PATH -> Flatpak (org.freecad.FreeCAD)
  -> AppImage en ~/Applications/.

Variables de entorno (admiten comandos con argumentos, p. ej.
`FREECAD_COMMAND="flatpak run --command=freecadcmd org.freecad.FreeCAD"`):
- `FREECAD_COMMAND`: Comando CLI de FreeCAD.
- `SLICER_COMMAND`: Comando o ruta al slicer.
"""

import glob
import os
import platform
import shlex
import shutil
import subprocess
import sys
import argparse

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MAC_FREECAD_CMD = "/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd"
MAC_SLICER_APP = "BambuStudio"

FREECAD_FLATPAK_ID = "org.freecad.FreeCAD"
ORCA_FLATPAK_ID = "io.github.softfever.OrcaSlicer"


def flatpak_installed(app_id):
    """Comprueba si una app Flatpak está instalada."""
    if not shutil.which("flatpak"):
        return False
    result = subprocess.run(["flatpak", "info", app_id],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return result.returncode == 0


def find_appimage(pattern):
    """Busca un AppImage en las ubicaciones habituales del usuario."""
    for directory in ("~/Applications", "~/Apps", "~/.local/bin"):
        matches = sorted(glob.glob(os.path.expanduser(os.path.join(directory, pattern))))
        if matches:
            return matches[-1]  # La versión más reciente (orden alfabético)
    return None


def get_freecad_command():
    """Retorna el comando (lista de argumentos) de FreeCAD CLI."""
    env_cmd = os.getenv("FREECAD_COMMAND")
    if env_cmd:
        return shlex.split(env_cmd)

    if platform.system() == "Darwin":
        if os.path.exists(MAC_FREECAD_CMD):
            return [MAC_FREECAD_CMD]
        print(f"Advertencia: No se encontró FreeCAD en la ruta estándar de Mac: {MAC_FREECAD_CMD}")

    if shutil.which("freecadcmd"):
        return ["freecadcmd"]

    if platform.system() == "Linux":
        if flatpak_installed(FREECAD_FLATPAK_ID):
            # PYTHONPATH se inyecta con --env porque el sandbox no hereda el entorno
            return ["flatpak", "run", f"--env=PYTHONPATH={REPO_ROOT}",
                    "--command=freecadcmd", FREECAD_FLATPAK_ID]
        appimage = find_appimage("FreeCAD*.AppImage")
        if appimage:
            return [appimage, "--console"]

    # Último recurso: confiar en el PATH y dejar que falle con un mensaje claro
    return ["freecadcmd"]


def get_slicer_command():
    """Retorna el comando (lista de argumentos) del slicer según el entorno."""
    env_slicer = os.getenv("SLICER_COMMAND")
    if env_slicer:
        return shlex.split(env_slicer)

    if platform.system() == "Darwin":
        binary_path = f"/Applications/{MAC_SLICER_APP}.app/Contents/MacOS/{MAC_SLICER_APP}"
        if os.path.exists(binary_path):
            return [binary_path]
        return ["open", "-a", MAC_SLICER_APP]

    for name in ("orcaslicer", "orca-slicer", "OrcaSlicer"):
        if shutil.which(name):
            return [name]

    if flatpak_installed(ORCA_FLATPAK_ID):
        return ["flatpak", "run", ORCA_FLATPAK_ID]

    appimage = find_appimage("OrcaSlicer*.AppImage")
    if appimage:
        return [appimage]

    return ["orcaslicer"]


def open_in_slicer(file_path, slicer_cmd=None):
    """Abre el archivo STL/3MF en el laminador correspondiente."""
    if slicer_cmd is None:
        slicer_cmd = get_slicer_command()
    elif isinstance(slicer_cmd, str):
        # Compatibilidad: rutas .app de macOS o comandos sueltos en formato string
        if platform.system() == "Darwin" and slicer_cmd.endswith(".app"):
            app_name = os.path.splitext(os.path.basename(slicer_cmd))[0]
            binary_path = os.path.join(slicer_cmd, "Contents", "MacOS", app_name)
            slicer_cmd = [binary_path] if os.path.exists(binary_path) else ["open", "-a", slicer_cmd]
        else:
            slicer_cmd = shlex.split(slicer_cmd)

    print(f"Abriendo {file_path} en el laminador ({' '.join(slicer_cmd)})...")
    try:
        subprocess.Popen(slicer_cmd + [file_path],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("Slicer iniciado con éxito.")
    except Exception as e:
        print(f"Error al abrir el slicer: {e}", file=sys.stderr)
        print("Asegúrate de que el laminador está instalado y configurado correctamente.")


def main():
    parser = argparse.ArgumentParser(description="Ejecuta macros de FreeCAD en modo headless.")
    parser.add_argument("macro_path", help="Ruta al script/macro Python de FreeCAD")
    parser.add_argument("--open", action="store_true", help="Abrir la pieza STL exportada en el Slicer al finalizar")

    args = parser.parse_args()

    macro_path = os.path.abspath(args.macro_path)
    if not os.path.exists(macro_path):
        print(f"Error: La macro no existe en la ruta especificada: {macro_path}", file=sys.stderr)
        sys.exit(1)

    freecad_cmd = get_freecad_command()
    print(f"Ejecutando macro en FreeCAD ({' '.join(freecad_cmd)})...")

    # Inyectamos la raíz del repositorio en PYTHONPATH para poder importar framework/
    cmd = freecad_cmd + [macro_path]
    env = os.environ.copy()
    if "PYTHONPATH" in env:
        env["PYTHONPATH"] = REPO_ROOT + os.pathsep + env["PYTHONPATH"]
    else:
        env["PYTHONPATH"] = REPO_ROOT

    try:
        result = subprocess.run(cmd, check=True, text=True, capture_output=True, env=env)
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("Error durante la ejecución de la macro en FreeCAD:", file=sys.stderr)
        print(e.stdout, file=sys.stderr)
        print(e.stderr, file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print(f"Error: No se pudo ejecutar '{freecad_cmd[0]}'. ¿Está instalado FreeCAD?", file=sys.stderr)
        sys.exit(1)

    print("Macro ejecutada exitosamente.")

    # Buscar el archivo STL generado para abrirlo
    # Convencionalmente, las mallas se exportan a una carpeta 'output' al mismo nivel de la macro
    macro_dir = os.path.dirname(macro_path)
    output_dir = os.path.join(macro_dir, "output")

    if args.open:
        stl_files = []
        if os.path.exists(output_dir):
            stl_files = sorted(f for f in os.listdir(output_dir) if f.endswith(".stl"))

        if stl_files:
            # Abrir el primer archivo STL encontrado
            stl_path = os.path.join(output_dir, stl_files[0])
            open_in_slicer(stl_path)
        else:
            print("Advertencia: No se encontró ningún archivo STL exportado en './output/' para abrir.", file=sys.stderr)


if __name__ == "__main__":
    main()
