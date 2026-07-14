#!/usr/bin/env python3
"""Watcher de macros: edición en tiempo real con FreeCAD GUI.

Observa una macro (y por defecto también los .py/.yaml de su carpeta y todo
`framework/`) y, en cada guardado, la re-ejecuta dentro de FreeCAD GUI a través
del puente XML-RPC (puerto 9875): cierra los documentos de la ejecución
anterior, preserva la cámara y muestra en el terminal el resultado con un
resumen geométrico (validez, volumen, bounding box).

Flujo: guarda macro.py en VS Code -> la pieza se regenera en FreeCAD al instante.

Requiere que `scripts/freecad_rpc_server.py` esté cargado en FreeCAD GUI.

Uso:
    ./scripts/watch_macro.py parts/<nombre>/macro.py
    ./scripts/watch_macro.py parts/<nombre>/macro.py --interval 1.0 --no-framework
"""

import argparse
import glob
import os
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from freecad_bridge import (
    REPO_ROOT,
    build_macro_run_code,
    execute,
    split_summary,
)

# Pausa tras detectar un cambio, para dejar que el editor termine de escribir
SETTLE_DELAY_S = 0.15

USE_COLOR = sys.stdout.isatty()


def colored(text, code):
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else text


def timestamp():
    return time.strftime("%H:%M:%S")


def collect_watched_files(macro_path, include_framework=True):
    """Retorna la lista de archivos cuyos cambios disparan una re-ejecución."""
    files = {macro_path}
    macro_dir = os.path.dirname(macro_path)
    for pattern in ("*.py", "*.yaml", "*.yml"):
        files.update(glob.glob(os.path.join(macro_dir, pattern)))
    if include_framework:
        framework_dir = os.path.join(REPO_ROOT, "framework")
        for root, _dirs, names in os.walk(framework_dir):
            files.update(os.path.join(root, n) for n in names if n.endswith(".py"))
    return files


def snapshot_mtimes(files):
    """Retorna {ruta: mtime} ignorando archivos que desaparecen a mitad de escritura."""
    mtimes = {}
    for path in files:
        try:
            mtimes[path] = os.stat(path).st_mtime
        except OSError:
            continue
    return mtimes


def describe_summary(summary):
    """Formatea el resumen geométrico en líneas legibles para el terminal."""
    if summary is None:
        return []
    lines = []
    doc = summary.get("document")
    objects = summary.get("objects", [])
    lines.append(f"  Documento: {doc or '(ninguno)'} — {len(objects)} objeto(s)")
    for obj in objects:
        name = obj.get("label") or obj.get("name")
        if "valid" in obj:
            valid = colored("válido", "32") if obj["valid"] else colored("NO VÁLIDO", "31;1")
            bbox = "×".join(str(v) for v in obj.get("bbox_mm", []))
            lines.append(f"    {name}: {valid}, {obj.get('volume_mm3')} mm³, bbox {bbox} mm")
        else:
            lines.append(f"    {name}: sin Shape ({obj.get('type')})")
    return lines


def run_macro(macro_path, timeout, reset_documents, keep_camera):
    """Re-ejecuta la macro en FreeCAD e imprime el resultado.

    Retorna 'ok', 'error' (la macro falló) o 'no_connection' (puente caído).
    """
    code = build_macro_run_code(macro_path, reset_documents=reset_documents, keep_camera=keep_camera)
    start = time.monotonic()
    try:
        res = execute(code, timeout=timeout)
    except ConnectionError as e:
        print(f"[{timestamp()}] {colored('✘ sin conexión', '33')} — {e}")
        return "no_connection"
    elapsed = time.monotonic() - start

    stdout, summary = split_summary(res.get("stdout", ""))
    if res.get("success", False):
        print(f"[{timestamp()}] {colored('✔ OK', '32;1')} en {elapsed:.1f} s")
    else:
        print(f"[{timestamp()}] {colored('✘ ERROR', '31;1')} en {elapsed:.1f} s")

    if stdout and stdout.strip():
        for line in stdout.strip().splitlines():
            print(f"  │ {line}")
    if not res.get("success", False):
        for stream in ("stderr", "result"):
            value = res.get(stream)
            if value and str(value).strip():
                for line in str(value).strip().splitlines():
                    print(colored(f"  ! {line}", "31"))
    for line in describe_summary(summary):
        print(line)
    return "ok" if res.get("success", False) else "error"


def main():
    # Salida línea a línea aunque stdout no sea una TTY (logs, pipes)
    sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser(
        description="Re-ejecuta una macro en FreeCAD GUI cada vez que se guardan cambios.")
    parser.add_argument("macro_path", help="Ruta a la macro (p. ej. parts/<nombre>/macro.py)")
    parser.add_argument("--interval", type=float, default=0.5,
                        help="Segundos entre comprobaciones de cambios (por defecto 0.5)")
    parser.add_argument("--timeout", type=float, default=120.0,
                        help="Timeout de ejecución en FreeCAD, en segundos (por defecto 120)")
    parser.add_argument("--no-framework", action="store_true",
                        help="No vigilar los cambios en framework/")
    parser.add_argument("--no-reset", action="store_true",
                        help="No cerrar los documentos abiertos antes de cada ejecución")
    parser.add_argument("--no-keep-camera", action="store_true",
                        help="No preservar la cámara (se hace fitAll en cada ejecución)")
    args = parser.parse_args()

    macro_path = os.path.abspath(args.macro_path)
    if not os.path.exists(macro_path):
        print(f"Error: No existe la macro: {macro_path}", file=sys.stderr)
        sys.exit(1)

    include_framework = not args.no_framework
    reset_documents = not args.no_reset
    keep_camera = not args.no_keep_camera

    watched = collect_watched_files(macro_path, include_framework)
    rel_macro = os.path.relpath(macro_path, REPO_ROOT)
    print(f"Vigilando {rel_macro} ({len(watched)} archivos observados). Ctrl+C para salir.")

    # Primera ejecución inmediata; si FreeCAD no está listo, se reintenta al detectarlo
    status = run_macro(macro_path, args.timeout, reset_documents, keep_camera)
    pending = status == "no_connection"
    if pending:
        print(f"[{timestamp()}] Esperando a FreeCAD... (abre la GUI con el puente RPC cargado)")

    mtimes = snapshot_mtimes(watched)
    try:
        while True:
            time.sleep(args.interval)
            watched = collect_watched_files(macro_path, include_framework)
            current = snapshot_mtimes(watched)
            changed = sorted(
                path for path in set(mtimes) | set(current)
                if mtimes.get(path) != current.get(path)
            )
            if changed:
                time.sleep(SETTLE_DELAY_S)
                mtimes = snapshot_mtimes(watched)
                names = ", ".join(os.path.relpath(p, REPO_ROOT) for p in changed[:3])
                if len(changed) > 3:
                    names += f" (+{len(changed) - 3} más)"
                print(f"\n[{timestamp()}] ▶ cambio en {names} — re-ejecutando...")
                status = run_macro(macro_path, args.timeout, reset_documents, keep_camera)
                pending = status == "no_connection"
            elif pending:
                # Reintento silencioso: la última ejecución falló por conexión
                try:
                    execute("pass", timeout=5.0, bootstrap=False)
                except ConnectionError:
                    continue
                print(f"\n[{timestamp()}] FreeCAD detectado — ejecutando macro pendiente...")
                status = run_macro(macro_path, args.timeout, reset_documents, keep_camera)
                pending = status == "no_connection"
                mtimes = snapshot_mtimes(watched)
    except KeyboardInterrupt:
        print("\nWatcher detenido.")


if __name__ == "__main__":
    main()
