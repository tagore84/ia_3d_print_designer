"""FreeCAD parametric part template.

Este template sirve como estructura estándar para la creación de piezas mecánicas
paramétricas en el framework. La gestión del documento, la validación de sólidos
y la exportación STEP/STL se delegan en `framework/export.py`.

Copia este archivo a `parts/<part_name>/macro.py` y ajusta PART_NAME y los parámetros.
"""

import os
import sys
import FreeCAD as App
import Part

# Hacer importable framework/ al ejecutar la macro directamente en la GUI
# (en headless, scripts/run_freecad_macro.py ya inyecta la raíz del repo en PYTHONPATH)
try:
    _REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if _REPO_ROOT not in sys.path:
        sys.path.insert(0, _REPO_ROOT)
except NameError:
    pass  # Sin __file__ (ej. vía RPC): la raíz del repo debe venir en PYTHONPATH

from framework.export import publish_part
from framework.printer import get_printer

# ==========================================
# 1. PARAMETERS (Editable por usuario / IA)
# ==========================================
PART_NAME = "example_part"

# Dimensiones geométricas de la pieza (en mm)
LENGTH = 50.0
WIDTH = 30.0
HEIGHT = 15.0
WALL_THICKNESS = 2.0

# Límites de impresión (perfil definido en printer.yaml, en la raíz del repo)
PRINTER = get_printer()
MAX_PRINTER_SIZE = PRINTER.min_build_dimension_mm

# Configuración de exportación
EXPORT_STEP = True
EXPORT_STL = True


# ==========================================
# 2. HELPERS (Validación y Utilidades)
# ==========================================
def validate_parameters():
    """Valida los parámetros de diseño para asegurar coherencia física y de fabricación."""
    if LENGTH <= 0 or WIDTH <= 0 or HEIGHT <= 0:
        raise ValueError("Las dimensiones LENGTH, WIDTH y HEIGHT deben ser mayores que cero.")
    if WALL_THICKNESS <= 0:
        raise ValueError("El espesor de pared (WALL_THICKNESS) debe ser mayor que cero.")
    if max(LENGTH, WIDTH, HEIGHT) > MAX_PRINTER_SIZE:
        raise ValueError(f"Las dimensiones exceden el volumen de la impresora {PRINTER.name} ({MAX_PRINTER_SIZE:g} mm).")
    if WALL_THICKNESS * 2 >= min(LENGTH, WIDTH):
        raise ValueError("El espesor de pared es demasiado grande para las dimensiones dadas.")


# ==========================================
# 3. GEOMETRY BUILDER (Modelado)
# ==========================================
def build_part():
    """Construye la pieza utilizando operaciones de la librería Part (CSG).

    Retorna la forma geométrica final (Part.Shape).
    """
    # Caja principal exterior
    outer_box = Part.makeBox(LENGTH, WIDTH, HEIGHT)

    # Caja interior para vaciar
    inner_length = LENGTH - (2 * WALL_THICKNESS)
    inner_width = WIDTH - (2 * WALL_THICKNESS)
    inner_height = HEIGHT - WALL_THICKNESS  # Mantenemos el fondo sólido

    inner_box = Part.makeBox(inner_length, inner_width, inner_height)

    # Mover la caja interior a su posición centrada
    translation_vector = App.Vector(WALL_THICKNESS, WALL_THICKNESS, WALL_THICKNESS)
    inner_box.translate(translation_vector)

    # Restar la caja interior de la exterior
    final_shape = outer_box.cut(inner_box)

    return final_shape


# ==========================================
# 4. MAIN ENTRY POINT
# ==========================================
def main():
    # 1. Validar parámetros
    validate_parameters()

    # 2. Generar la geometría
    shape = build_part()

    # 3. Documento, validación de sólidos y exportación (framework/export.py)
    # Para piezas con varios cuerpos: publish_part(PART_NAME, {"cuerpo_a": shape_a, ...})
    publish_part(PART_NAME, shape, export_step=EXPORT_STEP, export_stl=EXPORT_STL)

    print("¡Pieza paramétrica generada y exportada con éxito!")


try:
    _macro_name = os.path.splitext(os.path.basename(__file__))[0]
except NameError:
    _macro_name = PART_NAME

if __name__ in ("__main__", _macro_name):
    main()
