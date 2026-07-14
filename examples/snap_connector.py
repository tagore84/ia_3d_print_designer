"""Ejemplo 5: Pestaña flexible de encaje (Snap-Fit Connector).

Muestra cómo diseñar una pestaña de encaje elástica tipo cantilever.
Para resistir los esfuerzos mecánicos en FDM, se detalla que debe ser impresa
tumbada en la cama (capas continuas a lo largo de la pestaña).
Incluye holguras paramétricas calculadas para PLA/PETG.
"""

import os
import FreeCAD as App
import Part
import Mesh

# ==========================================
# 1. PARAMETERS
# ==========================================
PART_NAME = "snap_connector"

# Dimensiones de la base del conector
BASE_LENGTH = 15.0      # mm
BASE_WIDTH = 20.0       # mm
BASE_HEIGHT = 4.0       # mm

# Parámetros de la pestaña elástica (Cantilever Arm)
ARM_LENGTH = 25.0       # mm (Longitud del brazo flexible)
ARM_WIDTH = 8.0         # mm (Anchura de la pestaña)
ARM_THICKNESS = 2.4     # mm (Espesor recomendado para flexión FDM de PLA/PETG)

# Parámetros del gancho / cabeza (Hook)
HOOK_DEPTH = 1.5        # mm (Incursión o enganche de la pestaña)
HOOK_LENGTH = 4.0       # mm (Longitud de la cabeza del gancho)
HOOK_ANGLE = 45.0       # grados (Ángulo de desmoldeo/rampa para facilitar encaje)

# Holgura de encaje nominal
CLEARANCE = 0.2         # mm (Holgura lateral con la hembra receptora)

EXPORT_STEP = True
EXPORT_STL = True
OUTPUT_DIR = "./output"


# ==========================================
# 2. GEOMETRY BUILDER
# ==========================================
def build_snap_connector():
    # 1. Crear bloque de base
    base = Part.makeBox(BASE_LENGTH, BASE_WIDTH, BASE_HEIGHT)
    
    # 2. Crear el brazo flexible (se extiende en el eje X)
    # Centramos el brazo en la base a lo largo del eje Y
    arm_y_pos = (BASE_WIDTH - ARM_WIDTH) / 2.0
    # El brazo nace al final de la base (X = BASE_LENGTH)
    arm = Part.makeBox(ARM_LENGTH, ARM_WIDTH, ARM_THICKNESS)
    arm.translate(App.Vector(BASE_LENGTH, arm_y_pos, 0.0))
    
    # 3. Crear el gancho en la punta del brazo (X = BASE_LENGTH + ARM_LENGTH)
    # El gancho sobresale en Z hacia arriba (+Z)
    hook_x_start = BASE_LENGTH + ARM_LENGTH - HOOK_LENGTH
    
    # Cuerpo principal del gancho (caja rectangular de retención)
    hook_body = Part.makeBox(HOOK_LENGTH, ARM_WIDTH, ARM_THICKNESS + HOOK_DEPTH)
    hook_body.translate(App.Vector(hook_x_start, arm_y_pos, 0.0))
    
    # Rampa en la punta del gancho para facilitar el deslizamiento al encajar (ángulo)
    # Se crea un bloque de corte inclinado para dar forma de cuña
    cutting_wedge_len = HOOK_LENGTH * 1.5
    cutting_wedge_height = HOOK_DEPTH * 2.0
    cutting_wedge = Part.makeBox(cutting_wedge_len, ARM_WIDTH + 2.0, cutting_wedge_height)
    
    # Rotar el bloque de corte para crear la rampa
    # Rotación en el plano XZ (alrededor del eje Y)
    cutting_wedge.rotate(App.Vector(0.0, arm_y_pos, 0.0), App.Vector(0.0, 1.0, 0.0), -HOOK_ANGLE)
    # Posicionar la rampa en la punta extrema del gancho
    cutting_wedge.translate(App.Vector(BASE_LENGTH + ARM_LENGTH, arm_y_pos - 1.0, ARM_THICKNESS + HOOK_DEPTH))
    
    # Cortar el gancho con la cuña para obtener la rampa suave
    hook = hook_body.cut(cutting_wedge)
    
    # 4. Fusionar base, brazo y gancho
    snap_part = base.fuse(arm).fuse(hook)
    
    # 5. Aplicar chaflanes pequeños para evitar esquinas vivas de tensión en la base
    # La unión entre el brazo flexible y la base sólida es el punto más débil (acumula tensión)
    # Filtramos la arista vertical interna de esa unión
    edges_to_fillet = []
    tol = 0.001
    for edge in snap_part.Edges:
        # Buscamos aristas a X = BASE_LENGTH en la zona del brazo
        start = edge.Vertexes[0].Point
        end = edge.Vertexes[1].Point
        # Arista paralela al eje Y
        if abs(start.x - BASE_LENGTH) < tol and abs(end.x - BASE_LENGTH) < tol:
            if abs(start.z - ARM_THICKNESS) < tol and abs(end.z - ARM_THICKNESS) < tol:
                edges_to_fillet.append(edge)
                
    if edges_to_fillet:
        snap_part = snap_part.makeFillet(1.0, edges_to_fillet)
        
    return snap_part


# ==========================================
# 3. MAIN
# ==========================================
def main():
    if BASE_LENGTH <= 0 or BASE_WIDTH <= 0 or BASE_HEIGHT <= 0:
        raise ValueError("Dimensiones de base inválidas.")
    if ARM_LENGTH <= 0 or ARM_WIDTH <= 0 or ARM_THICKNESS <= 0:
        raise ValueError("Dimensiones de pestaña cantilever inválidas.")
        
    doc = App.activeDocument()
    if not doc:
        doc = App.newDocument(PART_NAME)
    else:
        existing = doc.getObject(PART_NAME)
        if existing:
            doc.removeObject(existing.Name)
            
    # Generar pestaña
    final_shape = build_snap_connector()
    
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
        
    print(f"Conector snap-fit '{PART_NAME}' generado con éxito.")
    print("RECOMENDACIÓN DE IMPRESIÓN FDM: Imprimir la pieza tumbada sobre la cama (plano XY) para alinear las capas con la flexión del brazo.")


if __name__ in ("__main__", os.path.splitext(os.path.basename(__file__))[0]):
    main()
