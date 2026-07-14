# CLAUDE.md

Framework para diseñar piezas 3D paramétricas imprimibles por FDM mediante macros Python de FreeCAD. La impresora objetivo se configura en `printer.yaml` (por defecto, BambuLab P1S).

## Reglas obligatorias

Antes de diseñar o modificar cualquier pieza, sigue las reglas de estos documentos:

- @AGENTS.md — rol del agente, reglas de diseño FDM, estructura de macros y protocolo de respuesta.
- docs/freecad-python-rules.md — usar módulo `Part` (no `PartDesign`); nunca seleccionar caras/aristas por índice, siempre con filtros espaciales.
- docs/design-principles.md, docs/tolerances.md, docs/design-review-checklist.md — imprimibilidad, holguras y checklist previo a impresión.

## Convenciones clave

- Todas las dimensiones en **mm**, parámetros editables agrupados al inicio de la macro, sin números mágicos.
- Cada pieza real vive en `parts/<nombre>/` con `design.md`, `macro.py`, `notes.md`, `params.yaml` y `output/` (no versionado; todo se regenera desde la macro).
- Usa la biblioteca `framework/` (geometría, fasteners, export) en lugar de reimplementar roscas, tuercas o el boilerplate de exportación.
- Plantilla de partida para piezas nuevas: `templates/part_template.py`.

## Comandos

```bash
# Ejecutar una macro en FreeCAD headless (inyecta el repo en PYTHONPATH) y abrir el slicer
./scripts/run_freecad_macro.py parts/<nombre>/macro.py --open

# Validar la malla resultante (requiere .venv con requirements.txt instalado)
.venv/bin/python3 scripts/validate_mesh.py parts/<nombre>/output/<pieza>.stl --material PLA
```

En esta máquina no puedes verificar visualmente las piezas: valida siempre con `validate_mesh.py` y comprobaciones geométricas en la propia macro (`shape.isValid()`, volumen > 0, bounding box).

## Modo interactivo (MCP)

`scripts/mcp_server.py` (stdio) se comunica con `scripts/freecad_rpc_server.py` (XML-RPC puerto 9875, se carga en la GUI de FreeCAD; `python3 scripts/install_rpc_autostart.py` lo deja en autoarranque). Tools: `ping_freecad`, `run_macro`, `run_macro_file`, `screenshot_active_view`, `list_objects`, `get_object_info`, `export_active_part`, `validate_stl_mesh`, `open_in_slicer`.

Para iterar sobre una pieza usa `run_macro_file`: cierra los documentos de la ejecución anterior, mantiene la cámara, recarga `framework/` y devuelve el resumen geométrico (validez, volumen, bbox) en la misma llamada.

```bash
# Hot-reload manual: re-ejecuta la macro en FreeCAD GUI al guardar cambios
./scripts/watch_macro.py parts/<nombre>/macro.py
```
