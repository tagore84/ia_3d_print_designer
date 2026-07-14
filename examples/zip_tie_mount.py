"""Ejemplo 4: Soporte paramétrico para bridas (Zip-Tie Mount).

Muestra cómo modelar un soporte funcional para cables y bridas con un canal pasante
(de sección rectangular para facilitar puentes FDM sin soportes) y un agujero avellanado
para tornillo de fijación M3 aplicando las tolerancias recomendadas.
"""

import os
import FreeCAD as App
import Part
import Mesh

# ==========================================
# 1. PARAMETERS
# ==========================================
PART_NAME = "zip_tie_mount"

# Dimensiones exteriores del bloque de montaje
MOUNT_LENGTH = 15.0     # mm (Dirección X)
MOUNT_WIDTH = 22.0      # mm (Dirección Y)
MOUNT_HEIGHT = 10.0     # mm (Dirección Z)

# Canal de la brida (Zip-Tie Slot)
# Generalmente una brida estándar mide 4.8 x 1.5 mm
ZIP_SLOT_WIDTH = 6.0    # mm (Eje X)
ZIP_SLOT_HEIGHT = 2.5   # mm (Eje Z)
ZIP_SLOT_Y_OFFSET = 0.0 # Posicionamiento centrado en Y

# Agujero de tornillo M3 (Montaje central)
# Diámetro libre nominal M3 = 3.2 mm (con tolerancia de contracción)
SCREW_HOLE_RADIUS = 1.6 # mm (Diámetro = 3.2 mm)
# Cabeza de tornillo avellanada
SCREW_HEAD_RADIUS = 3.1 # mm (Diámetro = 6.2 mm)
SCREW_HEAD_DEPTH = 3.0  # mm

BOTTOM_CHAMFER = 0.4   # mm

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
def build_zip_tie_mount():
    # 1. Crear el bloque base de montaje
    # Centramos el bloque en el origen XY para simplificar simetrías
    mount_block = Part.makeBox(MOUNT_LENGTH, MOUNT_WIDTH, MOUNT_HEIGHT)
    mount_block.translate(App.Vector(-MOUNT_LENGTH / 2.0, -MOUNT_WIDTH / 2.0, 0.0))
    
    # 2. Crear el canal para la brida (pasa de lado a lado en Y)
    # Dimensiones: Longitud en X = ZIP_SLOT_WIDTH, Ancho en Y = MOUNT_WIDTH + 2mm (sobrante para corte limpio), Alto en Z = ZIP_SLOT_HEIGHT
    # El canal estará centrado en Z y Y
    slot_z_pos = (MOUNT_HEIGHT - ZIP_SLOT_HEIGHT) / 2.0
    zip_slot = Part.makeBox(ZIP_SLOT_WIDTH, MOUNT_WIDTH + 4.0, ZIP_SLOT_HEIGHT)
    zip_slot.translate(App.Vector(-ZIP_SLOT_WIDTH / 2.0, -(MOUNT_WIDTH + 4.0) / 2.0, slot_z_pos))
    
    # Restar el canal de brida del bloque base
    part_shape = mount_block.cut(zip_slot)
    
    # 3. Crear el agujero de paso del tornillo (Eje Z central)
    # Dado que el canal de la brida pasa por el centro en X, el tornillo debe estar desplazado a uno de los lados en Y
    # o tener agujeros simétricos. En este diseño, ponemos un único agujero desplazado en Y (ej. en Y = 5 mm desde el borde)
    hole_y_pos = MOUNT_WIDTH / 4.0
    
    # Cilindro para el agujero pasante
    screw_hole = Part.makeCylinder(SCREW_HOLE_RADIUS, MOUNT_HEIGHT + 2.0)
    screw_hole.translate(App.Vector(0.0, hole_y_pos, -1.0)) # Sobrante abajo para corte limpio
    
    # Cilindro para el avellanado (counterbore) en la cara superior (Z = MOUNT_HEIGHT)
    counterbore = Part.makeCylinder(SCREW_HEAD_RADIUS, SCREW_HEAD_DEPTH + 1.0)
    counterbore_z = MOUNT_HEIGHT - SCREW_HEAD_DEPTH
    counterbore.translate(App.Vector(0.0, hole_y_pos, counterbore_z))
    
    # Restar tornillo y avellanado
    part_shape = part_shape.cut(screw_hole)
    part_shape.cut(counterbore)
    
    # 4. Opcional: Agregar chaflán inferior anti-pie de elefante
    if BOTTOM_CHAMFER > 0:
        bot_edges = get_bottom_outer_edges(part_shape)
        if bot_edges:
            part_shape = part_shape.makeChamfer(BOTTOM_CHAMFER, bot_edges)
            
    return part_shape


# ==========================================
# 4. MAIN
# ==========================================
def main():
    if MOUNT_LENGTH <= 0 or MOUNT_WIDTH <= 0 or MOUNT_HEIGHT <= 0:
        raise ValueError("Dimensiones exteriores inválidas.")
    if ZIP_SLOT_WIDTH >= MOUNT_LENGTH or ZIP_SLOT_HEIGHT >= MOUNT_HEIGHT:
        raise ValueError("El canal de la brida excede las dimensiones del soporte.")
        
    doc = App.activeDocument()
    if not doc:
        doc = App.newDocument(PART_NAME)
    else:
        existing = doc.getObject(PART_NAME)
        if existing:
            doc.removeObject(existing.Name)
            
    # Generar pieza
    final_shape = build_zip_tie_mount()
    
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
        
    print(f"Soporte de brida '{PART_NAME}' generado correctamente.")


if __name__ in ("__main__", os.path.splitext(os.path.basename(__file__))[0]):
    main()
