#!/usr/bin/env python3
"""Servidor MCP (Model Context Protocol) ligero y sin dependencias externas.

Implementa el protocolo MCP sobre stdio (JSON-RPC 2.0). Expone herramientas para:
1. Validar conexión con FreeCAD GUI (`ping_freecad`).
2. Ejecutar código Python en FreeCAD GUI en tiempo real (`run_macro`).
3. Ejecutar una macro del repositorio por ruta (`run_macro_file`).
4. Capturar la vista 3D activa como imagen (`screenshot_active_view`).
5. Inspeccionar el documento activo (`list_objects`, `get_object_info`).
6. Exportar la pieza activa de FreeCAD a STEP/STL (`export_active_part`).
7. Validar mallas STL utilizando el script local (`validate_stl_mesh`).
8. Abrir archivos en el laminador (BambuStudio/OrcaSlicer) (`open_in_slicer`).

Requiere que `freecad_rpc_server.py` esté corriendo dentro de FreeCAD GUI
(puerto 9875) para las herramientas interactivas.
"""

import sys
import json
import os
import base64
import tempfile
import subprocess

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from freecad_bridge import (
    DEFAULT_TIMEOUT_S,
    REPO_ROOT,
    build_macro_run_code,
    execute as execute_in_freecad,
    get_client as get_xmlrpc_client,
    split_summary,
)


def log(msg):
    """Escribe logs en stderr para no interferir con la comunicación JSON-RPC en stdout."""
    sys.stderr.write(f"[FreeCAD-MCP] {msg}\n")
    sys.stderr.flush()


def format_execution_result(res, success_msg="Ejecución EXITOSA."):
    """Convierte el dict de resultado del RPC en texto legible para el modelo."""
    output = []
    if res.get("success", False):
        output.append(success_msg)
    else:
        output.append("Ejecución FALLIDA (Exception ocurrida).")

    if res.get("stdout"):
        output.append(f"\n--- STDOUT ---\n{res['stdout']}")
    if res.get("stderr"):
        output.append(f"\n--- STDERR ---\n{res['stderr']}")
    if res.get("result"):
        output.append(f"\n--- RESULTADO/ERROR ---\n{res['result']}")
    return "\n".join(output)


# ==========================================
# IMPLEMENTACIÓN DE HERRAMIENTAS
# ==========================================

def tool_ping_freecad(args):
    """Comprueba si FreeCAD GUI está corriendo con el servidor RPC activo."""
    client = get_xmlrpc_client()
    try:
        res = client.ping()
        return f"Conexión exitosa. FreeCAD respondió: '{res}'"
    except Exception as e:
        return f"Error de conexión: FreeCAD GUI no parece estar corriendo en el puerto 9875. Detalle: {e}"


def tool_run_macro(args):
    """Ejecuta un script o bloque de código en FreeCAD GUI en tiempo real."""
    code = args.get("code")
    if not code:
        return "Error: Se requiere el argumento 'code'."
    timeout = float(args.get("timeout_sec", DEFAULT_TIMEOUT_S))

    log(f"Enviando código para ejecutar en FreeCAD (longitud: {len(code)} chars, timeout: {timeout:.0f}s)...")
    res = execute_in_freecad(code, timeout=timeout)
    return format_execution_result(res)


def tool_run_macro_file(args):
    """Re-ejecuta una macro del repositorio (por ruta) dentro de FreeCAD GUI.

    Pensado para iterar en tiempo real: cierra los documentos de la ejecución
    anterior, preserva la cámara y devuelve un resumen geométrico del documento
    resultante en la misma llamada.
    """
    macro_path = args.get("macro_path")
    if not macro_path:
        return "Error: Se requiere el argumento 'macro_path'."
    timeout = float(args.get("timeout_sec", 120.0))
    reset_documents = bool(args.get("reset_documents", True))
    keep_camera = bool(args.get("keep_camera", True))

    abs_path = macro_path if os.path.isabs(macro_path) else os.path.join(REPO_ROOT, macro_path)
    abs_path = os.path.normpath(abs_path)
    if not os.path.exists(abs_path):
        return f"Error: No existe la macro: {abs_path}"

    code = build_macro_run_code(abs_path, reset_documents=reset_documents, keep_camera=keep_camera)
    log(f"Ejecutando macro {abs_path} en FreeCAD (timeout: {timeout:.0f}s)...")
    res = execute_in_freecad(code, timeout=timeout)

    stdout, summary = split_summary(res.get("stdout", ""))
    res = dict(res)
    res["stdout"] = stdout
    text = format_execution_result(res, success_msg=f"Macro '{macro_path}' ejecutada con éxito.")
    if summary is not None:
        text += ("\n\n--- GEOMETRÍA (documento activo) ---\n"
                 + json.dumps(summary, ensure_ascii=False, indent=2))
    return text


VIEW_ORIENTATIONS = {
    "isometric": "viewIsometric",
    "front": "viewFront",
    "top": "viewTop",
    "right": "viewRight",
    "rear": "viewRear",
    "bottom": "viewBottom",
    "left": "viewLeft",
}


def tool_screenshot_active_view(args):
    """Captura la vista 3D activa de FreeCAD y la devuelve como imagen PNG."""
    width = int(args.get("width", 960))
    height = int(args.get("height", 720))
    view = args.get("view", "isometric")
    fit = bool(args.get("fit", True))

    if view != "current" and view not in VIEW_ORIENTATIONS:
        return (f"Error: vista '{view}' no válida. "
                f"Usa 'current' o una de: {', '.join(VIEW_ORIENTATIONS)}.")

    fd, png_path = tempfile.mkstemp(suffix=".png", prefix="freecad_view_")
    os.close(fd)

    orient_code = ""
    if view != "current":
        orient_code = f"_view.{VIEW_ORIENTATIONS[view]}()\n"
    fit_code = "_view.fitAll()\n" if fit else ""

    code = (
        "import FreeCADGui as Gui\n"
        "_gdoc = Gui.activeDocument()\n"
        "if _gdoc is None:\n"
        "    raise RuntimeError('No hay ningún documento abierto en FreeCAD.')\n"
        "_view = _gdoc.activeView()\n"
        "if _view is None or not hasattr(_view, 'saveImage'):\n"
        "    raise RuntimeError('La vista activa no es una vista 3D.')\n"
        + orient_code + fit_code +
        f"_view.saveImage({png_path!r}, {width}, {height}, 'Current')\n"
        "print('captura guardada')\n"
    )

    try:
        res = execute_in_freecad(code, timeout=30.0, bootstrap=False)
        if not res.get("success", False):
            return format_execution_result(res)

        with open(png_path, "rb") as f:
            data = f.read()
        if not data:
            return "Error: FreeCAD no generó la imagen (archivo vacío)."

        return [
            {"type": "text", "text": f"Captura de la vista '{view}' ({width}x{height})."},
            {"type": "image", "data": base64.b64encode(data).decode("ascii"), "mimeType": "image/png"},
        ]
    finally:
        if os.path.exists(png_path):
            os.remove(png_path)


LIST_OBJECTS_CODE = """
import json
import FreeCAD as App
_doc = App.activeDocument()
if _doc is None:
    raise RuntimeError('No hay ningún documento activo en FreeCAD.')
_objs = []
for _o in _doc.Objects:
    _info = {'name': _o.Name, 'label': _o.Label, 'type': _o.TypeId}
    _shape = getattr(_o, 'Shape', None)
    if _shape is not None and not _shape.isNull():
        _bb = _shape.BoundBox
        _info.update({
            'valid': _shape.isValid(),
            'volume_mm3': round(_shape.Volume, 2),
            'bbox_mm': [round(_bb.XLength, 2), round(_bb.YLength, 2), round(_bb.ZLength, 2)],
        })
    _objs.append(_info)
print(json.dumps({'document': _doc.Name, 'objects': _objs}, ensure_ascii=False, indent=2))
"""


def tool_list_objects(args):
    """Lista los objetos del documento activo con su geometría básica."""
    res = execute_in_freecad(LIST_OBJECTS_CODE, timeout=30.0, bootstrap=False)
    if res.get("success", False) and res.get("stdout"):
        return res["stdout"]
    return format_execution_result(res)


def tool_get_object_info(args):
    """Retorna información geométrica detallada de un objeto del documento activo."""
    name = args.get("name")
    if not name:
        return "Error: Se requiere el argumento 'name'."

    code = f"""
import json
import FreeCAD as App
_doc = App.activeDocument()
if _doc is None:
    raise RuntimeError('No hay ningún documento activo en FreeCAD.')
_o = _doc.getObject({name!r})
if _o is None:
    raise RuntimeError('No existe el objeto {name} en el documento ' + _doc.Name)
_info = {{'name': _o.Name, 'label': _o.Label, 'type': _o.TypeId}}
_shape = getattr(_o, 'Shape', None)
if _shape is not None and not _shape.isNull():
    _bb = _shape.BoundBox
    _p = _o.Placement
    _info.update({{
        'valid': _shape.isValid(),
        'closed_solid': _shape.isClosed() if hasattr(_shape, 'isClosed') else None,
        'volume_mm3': round(_shape.Volume, 3),
        'area_mm2': round(_shape.Area, 3),
        'bbox_min_mm': [round(_bb.XMin, 3), round(_bb.YMin, 3), round(_bb.ZMin, 3)],
        'bbox_max_mm': [round(_bb.XMax, 3), round(_bb.YMax, 3), round(_bb.ZMax, 3)],
        'bbox_size_mm': [round(_bb.XLength, 3), round(_bb.YLength, 3), round(_bb.ZLength, 3)],
        'counts': {{'solids': len(_shape.Solids), 'faces': len(_shape.Faces),
                   'edges': len(_shape.Edges), 'vertexes': len(_shape.Vertexes)}},
        'placement_base_mm': [round(_p.Base.x, 3), round(_p.Base.y, 3), round(_p.Base.z, 3)],
    }})
else:
    _info['note'] = 'El objeto no tiene Shape (no es un objeto geométrico Part).'
print(json.dumps(_info, ensure_ascii=False, indent=2))
"""
    res = execute_in_freecad(code, timeout=30.0, bootstrap=False)
    if res.get("success", False) and res.get("stdout"):
        return res["stdout"]
    return format_execution_result(res)


def tool_export_active_part(args):
    """Pide a FreeCAD exportar el objeto activo a STEP y STL."""
    part_name = args.get("part_name", "exported_part")
    output_dir = args.get("output_dir", "./output")

    # Resolver ruta absoluta para que FreeCAD la guarde en el lugar correcto
    abs_output_dir = os.path.abspath(output_dir)

    export_code = f"""
import os
import Part
import Mesh
import FreeCAD as App

doc = App.activeDocument()
if not doc:
    raise RuntimeError("No hay ningún documento activo en FreeCAD.")

# Buscar el objeto a exportar
obj = doc.getObject('{part_name}')
if not obj:
    # Si no se encuentra por nombre, tomar el último objeto del documento
    objs = doc.Objects
    if objs:
        obj = objs[-1]
    else:
        raise RuntimeError("No se encontraron objetos en el documento activo.")

out_dir = '{abs_output_dir}'
if not os.path.exists(out_dir):
    os.makedirs(out_dir)

step_path = os.path.join(out_dir, f"{part_name}.step")
stl_path = os.path.join(out_dir, f"{part_name}.stl")

print(f"Exportando {{obj.Name}} a STEP: {{step_path}}")
Part.export([obj], step_path)

print(f"Exportando {{obj.Name}} a STL: {{stl_path}}")
Mesh.export([obj], stl_path)
"""
    res = execute_in_freecad(export_code, timeout=120.0)
    if res.get("success", False):
        return f"Exportación completada con éxito. Archivos creados en: {abs_output_dir}"
    return format_execution_result(res)


def tool_validate_stl_mesh(args):
    """Llama a scripts/validate_mesh.py para validar la malla STL generada."""
    stl_path = args.get("stl_path")
    material = args.get("material", "PLA")
    if not stl_path:
        return "Error: Se requiere el argumento 'stl_path'."

    abs_stl_path = os.path.abspath(stl_path)

    # Usar el python del venv si existe; si no, el del sistema
    venv_python = os.path.join(REPO_ROOT, ".venv", "bin", "python3")
    python_cmd = venv_python if os.path.exists(venv_python) else sys.executable
    validate_script = os.path.join(SCRIPT_DIR, "validate_mesh.py")

    cmd = [python_cmd, validate_script, abs_stl_path, "--material", material]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        output = [result.stdout]
        if result.stderr:
            output.append(f"Errores/Advertencias:\n{result.stderr}")
        return "\n".join(output)
    except Exception as e:
        return f"Error al ejecutar el validador: {e}"


def tool_open_in_slicer(args):
    """Abre el archivo STL/3MF en el laminador configurado."""
    file_path = args.get("file_path")
    if not file_path:
        return "Error: Se requiere el argumento 'file_path'."

    abs_file_path = os.path.abspath(file_path)
    if not os.path.exists(abs_file_path):
        return f"Error: No existe el archivo: {abs_file_path}"

    try:
        from run_freecad_macro import get_slicer_command, open_in_slicer
        slicer_cmd = get_slicer_command()
        open_in_slicer(abs_file_path, slicer_cmd)
        return f"Comando de apertura enviado para: {abs_file_path} usando laminador '{' '.join(slicer_cmd)}'."
    except Exception as e:
        return f"Error al invocar la lógica del laminador: {e}"


# Definición de las herramientas expuestas por el protocolo MCP
TOOLS = [
    {
        "name": "ping_freecad",
        "description": "Comprueba si la sesión activa de FreeCAD GUI está respondiendo en tiempo real.",
        "inputSchema": {"type": "object", "properties": {}, "required": []}
    },
    {
        "name": "run_macro",
        "description": "Ejecuta un bloque de código Python dentro de FreeCAD GUI en tiempo real para crear o modificar geometría. La raíz del repo ya está en sys.path y los módulos de framework/ se recargan en cada llamada.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "Código Python válido para FreeCAD (usa App.activeDocument(), Part, framework.*, etc.)"
                },
                "timeout_sec": {
                    "type": "number",
                    "description": "Timeout en segundos (por defecto 60). Sube el valor para operaciones pesadas como roscas."
                }
            },
            "required": ["code"]
        }
    },
    {
        "name": "run_macro_file",
        "description": "Re-ejecuta una macro del repositorio (p. ej. 'parts/caja_50x40/macro.py') dentro de FreeCAD GUI, con __file__ y __name__ correctos. Cierra los documentos de la ejecución anterior, preserva la cámara, recarga framework/ y devuelve un resumen geométrico (validez, volumen, bbox) en la misma llamada.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "macro_path": {
                    "type": "string",
                    "description": "Ruta a la macro, absoluta o relativa a la raíz del repositorio."
                },
                "timeout_sec": {
                    "type": "number",
                    "description": "Timeout en segundos (por defecto 120)."
                },
                "reset_documents": {
                    "type": "boolean",
                    "description": "Cerrar todos los documentos abiertos antes de ejecutar (por defecto true). Ponlo en false para acumular documentos."
                },
                "keep_camera": {
                    "type": "boolean",
                    "description": "Restaurar la posición de cámara previa tras ejecutar (por defecto true). Con false (o sin cámara previa) se hace fitAll."
                }
            },
            "required": ["macro_path"]
        }
    },
    {
        "name": "screenshot_active_view",
        "description": "Captura la vista 3D activa de FreeCAD y devuelve la imagen PNG. Úsala para VER la pieza tras cada cambio geométrico relevante.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "view": {
                    "type": "string",
                    "description": "Orientación de la cámara antes de capturar.",
                    "enum": ["current", "isometric", "front", "top", "right", "rear", "bottom", "left"]
                },
                "width": {"type": "integer", "description": "Ancho en píxeles (por defecto 960)."},
                "height": {"type": "integer", "description": "Alto en píxeles (por defecto 720)."},
                "fit": {"type": "boolean", "description": "Encuadrar toda la geometría antes de capturar (por defecto true)."}
            },
            "required": []
        }
    },
    {
        "name": "list_objects",
        "description": "Lista los objetos del documento activo de FreeCAD con validez, volumen y bounding box (JSON).",
        "inputSchema": {"type": "object", "properties": {}, "required": []}
    },
    {
        "name": "get_object_info",
        "description": "Información geométrica detallada de un objeto: validez, volumen, área, bounding box, nº de sólidos/caras/aristas y placement (JSON).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Nombre interno del objeto en FreeCAD (ver list_objects)."}
            },
            "required": ["name"]
        }
    },
    {
        "name": "export_active_part",
        "description": "Exporta un objeto tridimensional del documento activo de FreeCAD a archivos STEP y STL.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "part_name": {
                    "type": "string",
                    "description": "Nombre del objeto en FreeCAD a exportar (por defecto: toma el último objeto creado)"
                },
                "output_dir": {
                    "type": "string",
                    "description": "Directorio relativo o absoluto de salida (por defecto: './output')"
                }
            },
            "required": []
        }
    },
    {
        "name": "validate_stl_mesh",
        "description": "Valida si una malla STL es hermética (watertight), no excede el volumen de la impresora configurada en printer.yaml y calcula su peso estimado.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "stl_path": {
                    "type": "string",
                    "description": "Ruta al archivo STL generado"
                },
                "material": {
                    "type": "string",
                    "description": "Material de impresión (PLA, PETG, ABS, ASA, TPU) para el cálculo de peso.",
                    "enum": ["PLA", "PETG", "ABS", "ASA", "TPU"]
                }
            },
            "required": ["stl_path"]
        }
    },
    {
        "name": "open_in_slicer",
        "description": "Abre el archivo STL o 3MF generado en el laminador configurado (BambuStudio en macOS u OrcaSlicer en Linux).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Ruta al archivo STL o 3MF a laminarse"
                }
            },
            "required": ["file_path"]
        }
    }
]

TOOL_HANDLERS = {
    "ping_freecad": tool_ping_freecad,
    "run_macro": tool_run_macro,
    "run_macro_file": tool_run_macro_file,
    "screenshot_active_view": tool_screenshot_active_view,
    "list_objects": tool_list_objects,
    "get_object_info": tool_get_object_info,
    "export_active_part": tool_export_active_part,
    "validate_stl_mesh": tool_validate_stl_mesh,
    "open_in_slicer": tool_open_in_slicer,
}


# ==========================================
# BUCLE PRINCIPAL DEL PROTOCOLO MCP
# ==========================================

def handle_request(req):
    """Procesa una petición JSON-RPC 2.0 y retorna la respuesta."""
    method = req.get("method")
    req_id = req.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {}
                },
                "serverInfo": {
                    "name": "freecad-mcp",
                    "version": "1.2.0"
                }
            },
            "id": req_id
        }

    elif method == "ping":
        return {"jsonrpc": "2.0", "result": {}, "id": req_id}

    elif method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "result": {
                "tools": TOOLS
            },
            "id": req_id
        }

    elif method == "tools/call":
        params = req.get("params", {})
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        log(f"Llamando a la herramienta: {tool_name}")

        handler = TOOL_HANDLERS.get(tool_name)
        if handler is None:
            return {
                "jsonrpc": "2.0",
                "error": {
                    "code": -32601,
                    "message": f"Herramienta no encontrada: {tool_name}"
                },
                "id": req_id
            }

        try:
            result = handler(arguments)
            # Los handlers retornan un string (texto) o una lista de bloques de contenido
            if isinstance(result, str):
                content = [{"type": "text", "text": result}]
            else:
                content = result
            return {
                "jsonrpc": "2.0",
                "result": {"content": content},
                "id": req_id
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": f"Ocurrió un error inesperado al ejecutar la herramienta: {e}"
                        }
                    ],
                    "isError": True
                },
                "id": req_id
            }

    # Ignorar notificaciones y otros métodos
    return None


def main():
    log("Iniciando servidor MCP...")
    try:
        while True:
            line = sys.stdin.readline()
            if not line:
                break

            line = line.strip()
            if not line:
                continue

            try:
                req = json.loads(line)
            except json.JSONDecodeError as e:
                log(f"Error parseando JSON: {e}")
                continue

            res = handle_request(req)
            if res:
                sys.stdout.write(json.dumps(res) + "\n")
                sys.stdout.flush()
    except KeyboardInterrupt:
        log("Servidor detenido por señal de interrupción.")
    log("Servidor MCP finalizado.")


if __name__ == "__main__":
    # Asegurar que el directorio de scripts esté en el path para importaciones relativas
    sys.path.append(SCRIPT_DIR)
    main()
