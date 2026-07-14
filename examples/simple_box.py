"""Ejemplo 1: Caja paramétrica básica (Simple Box).

Muestra cómo modelar un contenedor con esquinas redondeadas y chaflán anti-pie
de elefante en la base utilizando filtros espaciales para aristas y evitar el
problema de nombrado topológico.
"""

import os
import FreeCAD as App
import Part
import Mesh

# ==========================================
# 1. PARAMETERS
# ==========================================
PART_NAME = "simple_box"

LENGTH = 60.0          # mm
WIDTH = 40.0           # mm
HEIGHT = 25.0          # mm
WALL_THICKNESS = 2.0   # mm
CORNER_RADIUS = 3.0    # mm (Radio de redondeo vertical externo)
BOTTOM_CHAMFER = 0.5   # mm (Chaflán anti-pie de elefante en la base)

EXPORT_STEP = True
EXPORT_STL = True
OUTPUT_DIR = "./output"


# ==========================================
# 2. HELPERS (Filtros geométricos)
# ==========================================
def get_vertical_outer_edges(shape, length, width):
    """Filtra y devuelve las 4 aristas verticales de las esquinas externas.
    
    Identifica las aristas que son paralelas al eje Z y cuyo centroide
    está cerca de las 4 esquinas de la caja exterior.
    """
    vertical_edges = []
    z_axis = App.Vector(0, 0, 1)
    
    for edge in shape.Edges:
        # 1. Comprobar si la arista es una línea recta
        if isinstance(edge.Curve, Part.Line):
            # Obtener dirección de la arista
            start = edge.Vertexes[0].Point
            end = edge.Vertexes[1].Point
            direction = (end - start).normalize()
            
            # 2. Comprobar si es paralela al eje Z (vertical)
            if abs(direction.dot(z_axis)) > 0.999:
                # 3. Comprobar si está en las esquinas externas de la base (0 o max longitud/anchura)
                center = edge.CenterOfMass
                # Permitimos un pequeño margen de tolerancia (0.1 mm)
                tol = 0.1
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
        # Comprobar si todos los puntos de la arista están en Z = 0
        start = edge.Vertexes[0].Point
        end = edge.Vertexes[1].Point
        if abs(start.z) < tol and abs(end.z) < tol:
            # Debe pertenecer al contorno externo (no al contorno del vaciado interior)
            center = edge.CenterOfMass
            # Si el centroide está en la base externa
            bottom_edges.append(edge)
            
    return bottom_edges


# ==========================================
# 3. GEOMETRY BUILDER
# ==========================================
def build_box():
    # 1. Crear el bloque exterior
    outer_shape = Part.makeBox(LENGTH, WIDTH, HEIGHT)
    
    # 2. Aplicar redondeo a las esquinas verticales exteriores antes del vaciado
    if CORNER_RADIUS > 0:
        vert_edges = get_vertical_outer_edges(outer_shape, LENGTH, WIDTH)
        if len(vert_edges) == 4:
            outer_shape = outer_shape.makeFillet(CORNER_RADIUS, vert_edges)
        else:
            print(f"Advertencia: Se encontraron {len(vert_edges)} aristas verticales externas en lugar de 4. Se omite redondeo.")

    # 3. Crear el vaciado (bloque interior)
    inner_length = LENGTH - (2 * WALL_THICKNESS)
    inner_width = WIDTH - (2 * WALL_THICKNESS)
    inner_height = HEIGHT - WALL_THICKNESS  # Suelo de espesor WALL_THICKNESS
    
    inner_shape = Part.makeBox(inner_length, inner_width, inner_height)
    
    # Desplazar la caja interior para centrarla en la exterior
    # Si redondeamos las esquinas exteriores, también debemos redondear las interiores para mantener espesor constante
    if CORNER_RADIUS > 0:
        inner_corner_radius = max(0.5, CORNER_RADIUS - WALL_THICKNESS)
        inner_vert_edges = get_vertical_outer_edges(inner_shape, inner_length, inner_width)
        if len(inner_vert_edges) == 4:
            inner_shape = inner_shape.makeFillet(inner_corner_radius, inner_vert_edges)
            
    # Centrar interior
    inner_shape.translate(App.Vector(WALL_THICKNESS, WALL_THICKNESS, WALL_THICKNESS))
    
    # Realizar el vaciado sustrayendo el interior del exterior
    box_shape = outer_shape.cut(inner_shape)
    
    # 4. Aplicar chaflán anti-pie de elefante en la base exterior (Z = 0)
    if BOTTOM_CHAMFER > 0:
        bot_edges = get_bottom_outer_edges(box_shape)
        # Filtramos solo las aristas exteriores (las de mayor radio o perímetro exterior)
        # En una caja redondeada, las aristas exteriores en la base serán arcos de círculo y líneas rectas a Z=0.
        if bot_edges:
            box_shape = box_shape.makeChamfer(BOTTOM_CHAMFER, bot_edges)
            
    return box_shape


# ==========================================
# 4. MAIN
# ==========================================
def main():
    if LENGTH <= 0 or WIDTH <= 0 or HEIGHT <= 0 or WALL_THICKNESS <= 0:
        raise ValueError("Dimensiones inválidas.")
        
    doc = App.activeDocument()
    if not doc:
        doc = App.newDocument(PART_NAME)
    else:
        existing = doc.getObject(PART_NAME)
        if existing:
            doc.removeObject(existing.Name)
            
    # Construir forma
    final_shape = build_box()
    
    # Vincular al documento
    feature = doc.addObject("Part::Feature", PART_NAME)
    feature.Shape = final_shape
    
    doc.recompute()
    
    # Exportar
    script_dir = os.path.dirname(os.path.realpath(__file__))
    output_path = os.path.normpath(os.path.join(script_dir, OUTPUT_DIR))
    if not os.path.exists(output_path):
        os.makedirs(output_path)
        
    if EXPORT_STEP:
        Part.export([feature], os.path.join(output_path, f"{PART_NAME}.step"))
    if EXPORT_STL:
        Mesh.export([feature], os.path.join(output_path, f"{PART_NAME}.stl"))
        
    print(f"Caja paramétrica '{PART_NAME}' generada correctamente.")


if __name__ in ("__main__", os.path.splitext(os.path.basename(__file__))[0]):
    main()
