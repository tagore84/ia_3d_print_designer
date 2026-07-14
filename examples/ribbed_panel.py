"""Ejemplo 3: Panel reforzado con nervios estructurales (Ribbed Panel).

Muestra cómo diseñar paneles planos delgados reforzados con una retícula de
nervaduras para optimizar la rigidez mecánica minimizando el uso de material y el
tiempo de impresión en FDM.
"""

import os
import FreeCAD as App
import Part
import Mesh

# ==========================================
# 1. PARAMETERS
# ==========================================
PART_NAME = "ribbed_panel"

LENGTH = 150.0          # mm (Dirección X)
WIDTH = 100.0           # mm (Dirección Y)
BASE_THICKNESS = 1.6   # mm (Espesor del panel base - 4 capas a 0.4 de ancho)

# Nervaduras (Ribs)
RIB_HEIGHT = 8.0       # mm (Altura del nervio sobre la base)
RIB_WIDTH = 1.6        # mm (Grosor del nervio - recomendado 1.6 a 2.4 mm)
NUM_RIBS_X = 4         # Número de nervios paralelos al eje Y (espaciados en X)
NUM_RIBS_Y = 3         # Número de nervios paralelos al eje X (espaciados en Y)

BOTTOM_CHAMFER = 0.4   # mm (Chaflán anti-pie de elefante)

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
def build_ribbed_panel():
    # 1. Crear la placa base
    panel_base = Part.makeBox(LENGTH, WIDTH, BASE_THICKNESS)
    
    # 2. Crear y fusionar los nervios paralelos al eje Y (distribuidos en X)
    # Su longitud es WIDTH, su espesor es RIB_WIDTH y su altura es RIB_HEIGHT
    # Se colocan encima de la placa base (Z = BASE_THICKNESS)
    if NUM_RIBS_X > 0:
        spacing_x = LENGTH / (NUM_RIBS_X + 1)
        for i in range(NUM_RIBS_X):
            pos_x = spacing_x * (i + 1) - (RIB_WIDTH / 2.0)
            
            # Crear nervio
            rib_y = Part.makeBox(RIB_WIDTH, WIDTH, RIB_HEIGHT)
            # Situar encima de la placa base
            rib_y.translate(App.Vector(pos_x, 0.0, BASE_THICKNESS))
            
            # Fusionar
            panel_base = panel_base.fuse(rib_y)
            
    # 3. Crear y fusionar los nervios paralelos al eje X (distribuidos en Y)
    # Su longitud es LENGTH, su espesor es RIB_WIDTH y su altura es RIB_HEIGHT
    if NUM_RIBS_Y > 0:
        spacing_y = WIDTH / (NUM_RIBS_Y + 1)
        for j in range(NUM_RIBS_Y):
            pos_y = spacing_y * (j + 1) - (RIB_WIDTH / 2.0)
            
            # Crear nervio
            rib_x = Part.makeBox(LENGTH, RIB_WIDTH, RIB_HEIGHT)
            rib_x.translate(App.Vector(0.0, pos_y, BASE_THICKNESS))
            
            # Fusionar
            panel_base = panel_base.fuse(rib_x)
            
    # 4. Aplicar chaflán inferior en Z = 0
    if BOTTOM_CHAMFER > 0:
        bot_edges = get_bottom_outer_edges(panel_base)
        if bot_edges:
            panel_base = panel_base.makeChamfer(BOTTOM_CHAMFER, bot_edges)
            
    return panel_base


# ==========================================
# 4. MAIN
# ==========================================
def main():
    if LENGTH <= 0 or WIDTH <= 0 or BASE_THICKNESS <= 0 or RIB_HEIGHT <= 0 or RIB_WIDTH <= 0:
        raise ValueError("Dimensiones de panel y nervios inválidas.")
        
    doc = App.activeDocument()
    if not doc:
        doc = App.newDocument(PART_NAME)
    else:
        existing = doc.getObject(PART_NAME)
        if existing:
            doc.removeObject(existing.Name)
            
    # Generar panel
    final_shape = build_ribbed_panel()
    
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
        
    print(f"Panel reforzado '{PART_NAME}' generado correctamente.")


if __name__ in ("__main__", os.path.splitext(os.path.basename(__file__))[0]):
    main()
