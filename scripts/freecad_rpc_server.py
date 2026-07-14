"""Servidor XML-RPC para ejecutar dentro de FreeCAD GUI (freecad_rpc_server.py).

Este script levanta un servidor XML-RPC en el puerto 9875 que permite a procesos
externos (como el servidor MCP) enviar comandos Python y ejecutarlos en tiempo real.
Utiliza PySide QtCore.QTimer para encolar y ejecutar las operaciones en el hilo
principal (GUI Thread) de FreeCAD, previniendo cuelgues del programa.

Cada petición lleva su propia cola de resultados, por lo que varias llamadas
concurrentes no se mezclan entre sí, y el timeout es configurable por llamada
(las operaciones pesadas, como barridos de rosca, pueden tardar más de 10 s).

Cómo cargarlo:
- Manual: ejecutar este archivo desde la consola Python de FreeCAD.
- Automático: ejecutar `python3 scripts/install_rpc_autostart.py` una vez
  (instala un mini-workbench que arranca el puente al abrir FreeCAD).
"""

import threading
import queue
import sys
import io
from xmlrpc.server import SimpleXMLRPCServer

# Importación dinámica de PySide según la versión instalada en FreeCAD
try:
    from PySide import QtCore
except ImportError:
    try:
        from PySide2 import QtCore
    except ImportError:
        try:
            from PySide6 import QtCore
        except ImportError:
            QtCore = None

# Puerto del servidor XML-RPC
PORT = 9875

# Timeout por defecto (segundos) si el cliente no especifica uno
DEFAULT_TIMEOUT_S = 60.0

# Cola de tareas: cada elemento es (code_str, result_queue)
task_queue = queue.Queue()


class FreeCADCommandExecutor:
    """Clase expuesta a través del servidor XML-RPC."""

    def ping(self):
        """Método simple para validar la conexión. Incluye la versión de FreeCAD."""
        try:
            import FreeCAD
            ver = FreeCAD.Version()
            return f"pong (FreeCAD {ver[0]}.{ver[1]}.{ver[2]})"
        except Exception:
            return "pong"

    def execute_code(self, code_str, timeout=DEFAULT_TIMEOUT_S):
        """Encola el código Python para ejecutarse en el hilo principal de FreeCAD.

        Espera la ejecución (hasta `timeout` segundos) y retorna un diccionario
        con {stdout, stderr, success, result}.
        """
        try:
            timeout = float(timeout)
        except (TypeError, ValueError):
            timeout = DEFAULT_TIMEOUT_S

        # Cola propia por petición: las respuestas no se cruzan entre clientes
        result_queue = queue.Queue()
        task_queue.put((code_str, result_queue))

        try:
            return result_queue.get(timeout=timeout)
        except queue.Empty:
            return {
                "success": False,
                "stdout": "",
                "stderr": f"Timeout: el hilo principal de FreeCAD no respondió en {timeout:.0f} s. "
                          "La operación puede seguir ejecutándose; sube el timeout si es una operación pesada.",
                "result": None
            }


def run_rpc_server(server):
    """Atiende peticiones XML-RPC en un hilo secundario."""
    print(f"[RPC Server] Servidor escuchando en http://localhost:{PORT}")
    try:
        server.serve_forever()
    except Exception as e:
        print(f"[RPC Server] Error en el servidor: {e}")


def _execute_task(code_str, result_queue):
    """Ejecuta una tarea capturando stdout/stderr y publica el resultado en su cola."""
    stdout_buffer = io.StringIO()
    stderr_buffer = io.StringIO()
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    sys.stdout = stdout_buffer
    sys.stderr = stderr_buffer

    success = True
    result = None

    try:
        # Ejecutar en el contexto global de FreeCAD (permite usar App, Gui, etc.)
        globals_dict = sys.modules['__main__'].__dict__
        exec(code_str, globals_dict)
    except Exception as e:
        import traceback
        traceback.print_exc(file=sys.stderr)
        success = False
        result = str(e)
    finally:
        sys.stdout = old_stdout
        sys.stderr = old_stderr

    result_queue.put({
        "success": success,
        "stdout": stdout_buffer.getvalue(),
        "stderr": stderr_buffer.getvalue(),
        "result": result
    })


def process_queue_in_gui():
    """Ejecuta los comandos encolados dentro del hilo principal de FreeCAD.

    Esta función es invocada periódicamente por el QTimer de Qt. Drena todas
    las tareas pendientes en cada tick.
    """
    while not task_queue.empty():
        try:
            code_str, result_queue = task_queue.get_nowait()
        except queue.Empty:
            break
        _execute_task(code_str, result_queue)


# ==========================================
# Inicialización en FreeCAD
# ==========================================
def start_bridge():
    """Arranca el QTimer en el hilo GUI y el servidor XML-RPC en un hilo daemon."""
    if QtCore is None:
        print("Error: PySide no está disponible en este entorno de Python.", file=sys.stderr)
        return False

    import FreeCAD

    # Evitar doble arranque si el script se carga dos veces
    if getattr(FreeCAD, "_mcp_timer", None) is not None:
        print("[RPC Server] El puente ya estaba iniciado; no se arranca de nuevo.")
        return True

    # 1. Abrir el puerto antes de tocar nada más: si está ocupado (p. ej. otra
    # instancia de FreeCAD con el puente activo), fallar con un mensaje claro.
    try:
        server = SimpleXMLRPCServer(("localhost", PORT), logRequests=False, allow_none=True)
    except OSError as e:
        print(f"[RPC Server] No se pudo abrir el puerto {PORT} ({e}). "
              "¿Hay otra instancia de FreeCAD con el puente ya iniciado?", file=sys.stderr)
        return False
    server.register_instance(FreeCADCommandExecutor())

    # 2. QTimer en el hilo GUI de FreeCAD (revisa la cola cada 100 ms)
    timer = QtCore.QTimer()
    timer.timeout.connect(process_queue_in_gui)
    timer.start(100)
    # Referencia viva para que el GC no lo destruya
    FreeCAD._mcp_timer = timer

    # 3. Servidor XML-RPC en un hilo daemon secundario
    server_thread = threading.Thread(target=run_rpc_server, args=(server,), daemon=True)
    server_thread.start()

    print("\n=======================================================")
    print(" Puente XML-RPC para FreeCAD iniciado correctamente.")
    print(f" Servidor escuchando en http://localhost:{PORT}")
    print(" Deja FreeCAD abierto para interactuar desde VS Code.")
    print("=======================================================\n")
    return True


start_bridge()
