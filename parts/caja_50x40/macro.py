"""FreeCAD parametric macro for caja_50x40.

Genera una caja de almacenamiento de 50x40x25 mm con 2 mm de espesor de pared.
Incluye redondeos en las esquinas verticales exteriores y chaflán anti-pie
de elefante en la base para facilitar la impresión 3D sin soportes.
"""

import os
import sys
import FreeCAD as App
import Part

# Hacer importable framework/ al ejecutar la macro directamente en la GUI
try:
    _REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if _REPO_ROOT not in sys.path:
        sys.path.insert(0, _REPO_ROOT)
except NameError:
    pass  # Sin __file__ (ej. vía RPC): la raíz del repo debe venir en PYTHONPATH

from framework.export import publish_part

# ==========================================
# 1. PARAMETERS
# ==========================================
PART_NAME = "caja_50x40"

# Dimensiones geométricas de la pieza (en mm)
LENGTH = 50.0
WIDTH = 40.0
HEIGHT = 25.0
WALL_THICKNESS = 2.0
CORNER_RADIUS = 3.0    # mm (Radio de redondeo vertical externo)
BOTTOM_CHAMFER = 0.5   # mm (Chaflán anti-pie de elefante en la base)

# Límites de la impresora (BambuLab P1S)
MAX_PRINTER_SIZE = 256.0

# Configuración de exportación
EXPORT_STEP = True
EXPORT_STL = True


# ==========================================
# 2. HELPERS (Validación y Filtros Geométricos)
# ==========================================
def validate_parameters():
    """Valida los parámetros para garantizar dimensiones coherentes e imprimibles."""
    if LENGTH <= 0 or WIDTH <= 0 or HEIGHT <= 0:
        raise ValueError("Las dimensiones LENGTH, WIDTH y HEIGHT deben ser mayores que cero.")
    if WALL_THICKNESS <= 0:
        raise ValueError("El espesor de pared (WALL_THICKNESS) debe ser mayor que cero.")
    if max(LENGTH, WIDTH, HEIGHT) > MAX_PRINTER_SIZE:
        raise ValueError(f"Las dimensiones exceden el volumen de la impresora ({MAX_PRINTER_SIZE} mm).")
    if WALL_THICKNESS * 2 >= min(LENGTH, WIDTH):
        raise ValueError("El espesor de pared es demasiado grande para las dimensiones dadas.")
    if CORNER_RADIUS < 0:
        raise ValueError("El radio de esquina (CORNER_RADIUS) no puede ser negativo.")
    if BOTTOM_CHAMFER < 0:
        raise ValueError("El chaflán (BOTTOM_CHAMFER) no puede ser negativo.")


def get_vertical_outer_edges(shape, length, width):
    """Filtra y devuelve las 4 aristas verticales de las esquinas externas.
    
    Busca aristas que sean paralelas al eje Z y cuyo centroide esté en las esquinas.
    """
    vertical_edges = []
    z_axis = App.Vector(0, 0, 1)
    tol = 0.1
    
    for edge in shape.Edges:
        if isinstance(edge.Curve, Part.Line):
            start = edge.Vertexes[0].Point
            end = edge.Vertexes[1].Point
            direction = (end - start).normalize()
            
            # Comprobar si es paralela al eje Z (vertical)
            if abs(direction.dot(z_axis)) > 0.999:
                center = edge.CenterOfMass
                on_corner_x = (abs(center.x) < tol) or (abs(center.x - length) < tol)
                on_corner_y = (abs(center.y) < tol) or (abs(center.y - width) < tol)
                
                if on_corner_x and on_corner_y:
                    vertical_edges.append(edge)
                    
    return vertical_edges


def get_bottom_outer_edges(shape):
    """Filtra y devuelve las aristas de la base exterior (Z = 0) para el chaflán."""
    bottom_edges = []
    tol = 0.001
    
    for edge in shape.Edges:
        start = edge.Vertexes[0].Point
        end = edge.Vertexes[1].Point
        # Comprobar si ambos puntos extremos están en la base Z = 0
        if abs(start.z) < tol and abs(end.z) < tol:
            bottom_edges.append(edge)
            
    return bottom_edges


# ==========================================
# 3. GEOMETRY BUILDER (Modelado)
# ==========================================
def build_box():
    """Crea la forma geométrica de la caja paramétrica."""
    # 1. Crear el bloque exterior
    outer_shape = Part.makeBox(LENGTH, WIDTH, HEIGHT)
    
    # 2. Redondear esquinas verticales exteriores
    if CORNER_RADIUS > 0:
        vert_edges = get_vertical_outer_edges(outer_shape, LENGTH, WIDTH)
        if len(vert_edges) == 4:
            outer_shape = outer_shape.makeFillet(CORNER_RADIUS, vert_edges)
        else:
            print(f"Advertencia: Se encontraron {len(vert_edges)} aristas verticales en vez de 4. Se omite redondeo exterior.")

    # 3. Crear el bloque interior (vaciado)
    inner_length = LENGTH - (2 * WALL_THICKNESS)
    inner_width = WIDTH - (2 * WALL_THICKNESS)
    inner_height = HEIGHT - WALL_THICKNESS  # Espesor de base = WALL_THICKNESS
    
    inner_shape = Part.makeBox(inner_length, inner_width, inner_height)
    
    # Redondear esquinas verticales interiores para mantener un espesor constante
    if CORNER_RADIUS > 0:
        inner_corner_radius = max(0.5, CORNER_RADIUS - WALL_THICKNESS)
        inner_vert_edges = get_vertical_outer_edges(inner_shape, inner_length, inner_width)
        if len(inner_vert_edges) == 4:
            inner_shape = inner_shape.makeFillet(inner_corner_radius, inner_vert_edges)
        else:
            print(f"Advertencia: Se encontraron {len(inner_vert_edges)} aristas verticales internas. Se omite redondeo interior.")
            
    # Centrar la cavidad interior respecto a la exterior
    inner_shape.translate(App.Vector(WALL_THICKNESS, WALL_THICKNESS, WALL_THICKNESS))
    
    # Sustracción booleana (Vaciado)
    box_shape = outer_shape.cut(inner_shape)
    
    # 4. Aplicar chaflán anti-pie de elefante en la base exterior (Z = 0)
    if BOTTOM_CHAMFER > 0:
        bot_edges = get_bottom_outer_edges(box_shape)
        if bot_edges:
            box_shape = box_shape.makeChamfer(BOTTOM_CHAMFER, bot_edges)
        else:
            print("Advertencia: No se encontraron aristas de base para el chaflán.")
            
    return box_shape


# ==========================================
# 4. MAIN ENTRY POINT
# ==========================================
def main():
    # 1. Validar parámetros
    validate_parameters()

    # 2. Construir la geometría
    final_shape = build_box()

    # 3. Documento, validación y exportación (framework/export.py)
    publish_part(PART_NAME, final_shape, export_step=EXPORT_STEP, export_stl=EXPORT_STL)

    print(f"Pieza paramétrica '{PART_NAME}' generada correctamente.")


try:
    macro_name = os.path.splitext(os.path.basename(__file__))[0]
except NameError:
    macro_name = PART_NAME

if __name__ in ("__main__", macro_name):
    main()
