# FRAMEWORK

## Visión

Este repositorio define un sistema de trabajo para crear piezas 3D imprimibles mediante IA y FreeCAD.

La IA no debe generar geometría improvisada. Debe operar dentro de un sistema compuesto por:

- reglas de diseño;
- reglas de impresión;
- plantillas;
- ejemplos;
- validaciones;
- biblioteca de patrones mecánicos.

## Arquitectura

```text
Usuario
  ↓
Requisitos de diseño
  ↓
Codex en VS Code
  ↓
AGENTS.md + docs + skills + examples + framework/
  ↓
Macro Python FreeCAD
  ↓
FreeCAD
  ↓
STEP/STL
  ↓
OrcaSlicer
  ↓
Impresora FDM (printer.yaml; por defecto BambuLab P1S)
```

## Principios

1. Todo diseño debe ser reproducible desde código.
2. Todo diseño debe ser paramétrico.
3. La imprimibilidad tiene prioridad sobre la estética.
4. El código debe ser fácil de modificar por humanos y por IA.
5. Cada pieza validada debe enriquecer el repositorio como ejemplo futuro.

## Biblioteca Geométrica (`framework/`)

El framework cuenta con una biblioteca reusable en [framework/](framework/) que unifica la generación de geometría mecánica compleja:
- **`framework/geometry/`**: Operaciones de bajo nivel como perfiles de rosca (`thread.py`), hélices (`helix.py`) y formas geométricas base (`shapes.py`).
- **`framework/fasteners/`**: Componentes de unión de alto nivel como tornillos imprimibles (`bolt.py`), tuercas (`nut.py`), agujeros roscados (`threaded_hole.py`), alojamientos para tuercas cautivas (`captive_nut.py`) y orificios para insertos roscados de latón (`heatset_insert.py`).
- **`framework/export.py`**: Ciclo estándar de publicación de una pieza: documento FreeCAD, exportación STEP/STL a `parts/<part_name>/output/` y volcado de parámetros a `params.yaml`.

## Fases

### Fase 1 — Núcleo documental

- README.md
- FRAMEWORK.md
- AGENTS.md
- docs/freecad-python-rules.md
- docs/bambulab-p1s.md
- docs/tolerances.md
- docs/design-review-checklist.md

### Fase 2 — Plantillas

- templates/part_template.py
- templates/parameter_template.yaml
- templates/README_part.md

### Fase 3 — Ejemplos

- examples/simple_box.py
- examples/tray.py
- examples/ribbed_panel.py
- examples/zip_tie_mount.py
- examples/snap_connector.py

### Fase 4 — Scripts

- scripts/run_freecad_macro.py
- scripts/validate_mesh.py
- scripts/mcp_server.py + scripts/freecad_rpc_server.py

### Fase 5 — Biblioteca de unión paramétrica (`framework/`)

- framework/geometry/
- framework/fasteners/
- parts/test_fasteners/

### Fase 6 — Integración avanzada

- FreeCAD headless
- capturas automáticas
- OrcaSlicer CLI
- MCP FreeCAD
- revisión automática por IA
