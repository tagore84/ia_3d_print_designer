"""Cliente compartido del puente XML-RPC con FreeCAD GUI.

Centraliza la lógica que comparten `mcp_server.py` y `watch_macro.py`:
- Conexión y ejecución de código vía XML-RPC (puerto 9875).
- Bootstrap de `sys.path` y recarga de los módulos de `framework/` para que
  los cambios en el repo se reflejen sin reiniciar FreeCAD.
- Envoltorio de re-ejecución de macros pensado para iterar en tiempo real:
  cierra los documentos de la ejecución anterior, preserva la cámara y
  devuelve un resumen geométrico del documento activo en la misma llamada.
"""

import json
import os
import xmlrpc.client

PORT = 9875
RPC_URL = f"http://localhost:{PORT}"
DEFAULT_TIMEOUT_S = 60.0

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)

# Marcador que separa el stdout de la macro del resumen geométrico JSON
SUMMARY_MARKER = "===FREECAD_GEOMETRY_SUMMARY==="

# Garantiza que framework/ es importable y que sus módulos se recargan en cada
# ejecución (FreeCAD GUI cachea sys.modules entre llamadas; sin la purga, los
# cambios en framework/*.py no tendrían efecto hasta reiniciar FreeCAD).
BOOTSTRAP_CODE = (
    "import sys\n"
    f"if {REPO_ROOT!r} not in sys.path:\n"
    f"    sys.path.insert(0, {REPO_ROOT!r})\n"
    "for _mod_name in [_m for _m in list(sys.modules)\n"
    "                  if _m == 'framework' or _m.startswith('framework.')]:\n"
    "    del sys.modules[_mod_name]\n"
)


def get_client():
    """Retorna un cliente XML-RPC conectado a FreeCAD."""
    return xmlrpc.client.ServerProxy(RPC_URL, allow_none=True)


def execute(code, timeout=DEFAULT_TIMEOUT_S, bootstrap=True):
    """Ejecuta código en FreeCAD vía RPC y retorna {success, stdout, stderr, result}.

    Lanza ConnectionError con un mensaje claro si el puente no responde.
    """
    if bootstrap:
        code = BOOTSTRAP_CODE + code
    client = get_client()
    try:
        return client.execute_code(code, timeout)
    except Exception as e:
        raise ConnectionError(
            f"No se pudo comunicar con FreeCAD ({e}). Asegúrate de que FreeCAD GUI está "
            "abierto y de que 'scripts/freecad_rpc_server.py' está cargado (puerto 9875)."
        )


# Envoltorio que se ejecuta dentro de FreeCAD para re-ejecutar una macro de
# forma limpia. El resumen se imprime tras SUMMARY_MARKER para que el cliente
# pueda separarlo del stdout propio de la macro.
_MACRO_RUN_TEMPLATE = """\
import json as _json
import FreeCAD as App
try:
    import FreeCADGui as _Gui
except ImportError:
    _Gui = None

_macro_path = {macro_path!r}


def _active_view():
    if _Gui is None or _Gui.activeDocument() is None:
        return None
    return _Gui.activeDocument().activeView()


# Guardar la cámara para que la vista no salte al re-ejecutar
_camera = None
if {keep_camera!r}:
    _v = _active_view()
    if _v is not None and hasattr(_v, 'getCamera'):
        try:
            _camera = _v.getCamera()
        except Exception:
            _camera = None

# Cerrar los documentos de ejecuciones anteriores: cada corrida parte de cero
if {reset_documents!r}:
    for _doc_name in list(App.listDocuments()):
        App.closeDocument(_doc_name)

_globals = {{'__file__': _macro_path, '__name__': '__main__'}}
with open(_macro_path, 'r', encoding='utf-8') as _f:
    _src = _f.read()
try:
    exec(compile(_src, _macro_path, 'exec'), _globals)
finally:
    _v = _active_view()
    if _v is not None:
        if _camera is not None and hasattr(_v, 'setCamera'):
            try:
                _v.setCamera(_camera)
            except Exception:
                pass
        elif hasattr(_v, 'fitAll'):
            _v.fitAll()

_doc = App.activeDocument()
_summary = {{'document': None, 'objects': []}}
if _doc is not None:
    _summary['document'] = _doc.Name
    for _o in _doc.Objects:
        _info = {{'name': _o.Name, 'label': _o.Label, 'type': _o.TypeId}}
        _shape = getattr(_o, 'Shape', None)
        if _shape is not None and not _shape.isNull():
            _bb = _shape.BoundBox
            _info.update({{
                'valid': _shape.isValid(),
                'volume_mm3': round(_shape.Volume, 2),
                'bbox_mm': [round(_bb.XLength, 2), round(_bb.YLength, 2), round(_bb.ZLength, 2)],
            }})
        _summary['objects'].append(_info)
print({marker!r})
print(_json.dumps(_summary, ensure_ascii=False))
"""


def build_macro_run_code(macro_path, reset_documents=True, keep_camera=True):
    """Genera el código que re-ejecuta una macro dentro de FreeCAD.

    La macro se ejecuta con `__file__` y `__name__` correctos (mismo
    comportamiento que en modo headless).
    """
    return _MACRO_RUN_TEMPLATE.format(
        macro_path=macro_path,
        reset_documents=bool(reset_documents),
        keep_camera=bool(keep_camera),
        marker=SUMMARY_MARKER,
    )


def split_summary(stdout):
    """Separa el stdout de la macro del resumen geométrico JSON.

    Retorna (stdout_limpio, summary_dict | None).
    """
    if not stdout or SUMMARY_MARKER not in stdout:
        return stdout, None
    before, _, after = stdout.partition(SUMMARY_MARKER)
    try:
        summary = json.loads(after.strip())
    except ValueError:
        return stdout, None
    return before.rstrip(), summary
