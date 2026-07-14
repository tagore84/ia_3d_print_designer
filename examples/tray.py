"""Ejemplo 2: Bandeja de organización con divisiones (Tray).

Muestra cómo modelar una bandeja con compartimentos paramétricos divididos a lo
largo de los ejes X e Y, utilizando fusiones de sólidos para asegurar
una pieza sólida y lista para laminar.
"""

import os
import FreeCAD as App
import Part
import Mesh

# ==========================================
# 1. PARAMETERS
# ==========================================
PART_NAME = "organizer_tray"

LENGTH = 120.0          # mm
WIDTH = 80.0           # mm
HEIGHT = 20.0          # mm
WALL_THICKNESS = 2.0   # mm
DIVIDER_THICKNESS = 1.2  # mm (Grosor mínimo para 3 perímetros de boquilla 0.4)

DIVIDERS_X = 2         # Número de divisiones en el eje X (crea compartimentos a lo largo de X)
DIVIDERS_Y = 1         # Número de divisiones en el eje Y (crea compartimentos a lo largo de Y)

BOTTOM_CHAMFER = 0.5   # mm (Chaflán anti-pie de elefante en la base externa)

EXPORT_STEP = True
EXPORT_STL = True
OUTPUT_DIR = "./output"


# ==========================================
# 2. HELPERS
# ==========================================
def get_bottom_outer_edges(shape):
    """Filtra y devuelve las aristas de la base exterior (Z = 0) para el chaflán."""
    bottom_edges = []
    tol = 0.001
    for edge in shape.Edges:
        start = edge.Vertexes[0].Point
        end = edge.Vertexes[1].Point
        if abs(start.z) < tol and abs(end.z) < tol:
            bottom_edges.append(edge)
    return bottom_edges


# ==========================================
# 3. GEOMETRY BUILDER
# ==========================================
def build_tray():
    # 1. Crear el contenedor base vacío
    outer_box = Part.makeBox(LENGTH, WIDTH, HEIGHT)
    
    inner_length = LENGTH - (2 * WALL_THICKNESS)
    inner_width = WIDTH - (2 * WALL_THICKNESS)
    inner_height = HEIGHT - WALL_THICKNESS
    
    inner_box = Part.makeBox(inner_length, inner_width, inner_height)
    inner_box.translate(App.Vector(WALL_THICKNESS, WALL_THICKNESS, WALL_THICKNESS))
    
    # Restar interior
    tray_body = outer_box.cut(inner_box)
    
    # 2. Añadir divisiones en el eje X
    # Las divisiones en X corren paralelas al eje Y (se extienden de Y_min a Y_max)
    compartment_len = (inner_length - (DIVIDERS_X * DIVIDER_THICKNESS)) / (DIVIDERS_X + 1)
    
    for i in range(DIVIDERS_X):
        # Calcular posición X
        pos_x = WALL_THICKNESS + (i + 1) * compartment_len + i * DIVIDER_THICKNESS
        
        # Crear bloque del divisor
        # Longitud en X = DIVIDER_THICKNESS, Ancho en Y = inner_width, Alto en Z = inner_height
        div_x = Part.makeBox(DIVIDER_THICKNESS, inner_width, inner_height)
        div_x.translate(App.Vector(pos_x, WALL_THICKNESS, WALL_THICKNESS))
        
        # Fusionar con el cuerpo de la bandeja
        tray_body = tray_body.fuse(div_x)
        
    # 3. Añadir divisiones en el eje Y
    # Las divisiones en Y corren paralelas al eje X (se extienden de X_min a X_max)
    compartment_wid = (inner_width - (DIVIDERS_Y * DIVIDER_THICKNESS)) / (DIVIDERS_Y + 1)
    
    for j in range(DIVIDERS_Y):
        # Calcular posición Y
        pos_y = WALL_THICKNESS + (j + 1) * compartment_wid + j * DIVIDER_THICKNESS
        
        # Crear bloque del divisor
        # Longitud en X = inner_length, Ancho en Y = DIVIDER_THICKNESS, Alto en Z = inner_height
        div_y = Part.makeBox(inner_length, DIVIDER_THICKNESS, inner_height)
        div_y.translate(App.Vector(WALL_THICKNESS, pos_y, WALL_THICKNESS))
        
        # Fusionar con el cuerpo de la bandeja
        tray_body = tray_body.fuse(div_y)
        
    # 4. Aplicar chaflán inferior anti-pie de elefante en Z = 0
    if BOTTOM_CHAMFER > 0:
        bot_edges = get_bottom_outer_edges(tray_body)
        if bot_edges:
            tray_body = tray_body.makeChamfer(BOTTOM_CHAMFER, bot_edges)
            
    return tray_body


# ==========================================
# 4. MAIN
# ==========================================
def main():
    if LENGTH <= 0 or WIDTH <= 0 or HEIGHT <= 0 or WALL_THICKNESS <= 0:
        raise ValueError("Dimensiones inválidas.")
    if DIVIDERS_X < 0 or DIVIDERS_Y < 0:
        raise ValueError("El número de divisiones no puede ser negativo.")
        
    doc = App.activeDocument()
    if not doc:
        doc = App.newDocument(PART_NAME)
    else:
        existing = doc.getObject(PART_NAME)
        if existing:
            doc.removeObject(existing.Name)
            
    # Construir tray
    final_shape = build_tray()
    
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
        
    print(f"Bandeja organizadora '{PART_NAME}' generada con éxito.")


if __name__ in ("__main__", os.path.splitext(os.path.basename(__file__))[0]):
    main()
