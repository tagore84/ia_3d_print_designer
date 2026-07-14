"""FreeCAD parametric macro for trofeo_padel.

Genera un trofeo de pádel compuesto por tres cuerpos integrados:
1. Pedestal (base tronco-piramidal con chaflanes y cantos redondeados)
2. Pala de pádel (con mango octogonal, cuello aerodinámico y patrón de agujeros)
3. Pelota de pádel (esfera embutida en el pedestal)

Diseñado para impresión multi-material (Bambu Lab AMS) en posición vertical y sin soportes.
"""

import os
import sys
import math
import FreeCAD as App
import Part

# Hacer importable framework/ al ejecutar la macro directamente en la GUI
try:
    _REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if _REPO_ROOT not in sys.path:
        sys.path.insert(0, _REPO_ROOT)
except NameError:
    pass  # Sin __file__ (ej. vía RPC): la raíz del repo debe venir en PYTHONPATH

from framework.export import publish_part, get_output_dir

# ==========================================
# 1. PARAMETERS (Valores en mm)
# ==========================================
PART_NAME = "trofeo_padel"

# Dimensiones del pedestal
PEDESTAL_BASE_WIDTH = 80.0
PEDESTAL_BASE_DEPTH = 70.0
PEDESTAL_TOP_WIDTH = 70.0
PEDESTAL_TOP_DEPTH = 60.0
PEDESTAL_HEIGHT = 35.0
PEDESTAL_CORNER_FILLET = 4.0
PEDESTAL_TOP_CHAMFER = 2.0
PEDESTAL_BOTTOM_CHAMFER = 0.5

# Dimensiones de la pala
RACKET_THICKNESS = 8.0
RACKET_HEAD_RADIUS = 38.0
RACKET_HEAD_CENTER_Z = 110.0   # Centro de la cabeza en coordenadas locales de la pala
RACKET_THROAT_HEIGHT = 22.0
RACKET_HANDLE_HEIGHT = 42.0
RACKET_HANDLE_WIDTH = 12.0
RACKET_TAB_HEIGHT = 15.0
RACKET_TAB_WIDTH = 8.0

RACKET_THROAT_OPENING_HEIGHT = 18.0
RACKET_THROAT_OPENING_WIDTH = 16.0

RACKET_HOLE_DIAMETER = 3.0
RACKET_HOLE_SPACING = 8.0
RACKET_HOLE_MARGIN = 8.0

# Dimensiones de la pelota
BALL_DIAMETER = 24.0
BALL_EMBED_DEPTH = 2.0

# Posicionamiento en el ensamble
RACKET_OFFSET_X = -15.0
RACKET_OFFSET_Y = 0.0
BALL_OFFSET_X = 18.0
BALL_OFFSET_Y = -5.0

# Configuración de exportación
EXPORT_STEP = True
EXPORT_STL = True


# ==========================================
# 2. HELPERS & VALIDATION
# ==========================================
def validate_parameters():
    """Valida que los parámetros sean físicamente posibles y coherentes."""
    if PEDESTAL_BASE_WIDTH <= 0 or PEDESTAL_BASE_DEPTH <= 0 or PEDESTAL_HEIGHT <= 0:
        raise ValueError("Las dimensiones del pedestal deben ser mayores que cero.")
    if RACKET_HEAD_RADIUS <= 0 or RACKET_HANDLE_HEIGHT <= 0 or RACKET_THICKNESS <= 0:
        raise ValueError("Las dimensiones de la pala deben ser mayores que cero.")
    if BALL_DIAMETER <= 0:
        raise ValueError("El diámetro de la pelota debe ser mayor que cero.")
    if PEDESTAL_CORNER_FILLET < 0 or PEDESTAL_TOP_CHAMFER < 0 or PEDESTAL_BOTTOM_CHAMFER < 0:
        raise ValueError("Los redondeos y chaflanes del pedestal no pueden ser negativos.")
    if RACKET_TAB_WIDTH >= RACKET_HANDLE_WIDTH:
        raise ValueError("El ancho de la lengüeta debe ser menor que el del mango.")


# ==========================================
# 3. GEOMETRY BUILDERS
# ==========================================
def build_pedestal():
    """Construye el pedestal tronco-piramidal con redondeos y chaflanes."""
    # 1. Crear el loft base
    poly_bottom = Part.makePolygon([
        App.Vector(-PEDESTAL_BASE_WIDTH/2.0, -PEDESTAL_BASE_DEPTH/2.0, 0.0),
        App.Vector(PEDESTAL_BASE_WIDTH/2.0, -PEDESTAL_BASE_DEPTH/2.0, 0.0),
        App.Vector(PEDESTAL_BASE_WIDTH/2.0, PEDESTAL_BASE_DEPTH/2.0, 0.0),
        App.Vector(-PEDESTAL_BASE_WIDTH/2.0, PEDESTAL_BASE_DEPTH/2.0, 0.0),
        App.Vector(-PEDESTAL_BASE_WIDTH/2.0, -PEDESTAL_BASE_DEPTH/2.0, 0.0)
    ])
    
    poly_top = Part.makePolygon([
        App.Vector(-PEDESTAL_TOP_WIDTH/2.0, -PEDESTAL_TOP_DEPTH/2.0, PEDESTAL_HEIGHT),
        App.Vector(PEDESTAL_TOP_WIDTH/2.0, -PEDESTAL_TOP_DEPTH/2.0, PEDESTAL_HEIGHT),
        App.Vector(PEDESTAL_TOP_WIDTH/2.0, PEDESTAL_TOP_DEPTH/2.0, PEDESTAL_HEIGHT),
        App.Vector(-PEDESTAL_TOP_WIDTH/2.0, PEDESTAL_TOP_DEPTH/2.0, PEDESTAL_HEIGHT),
        App.Vector(-PEDESTAL_TOP_WIDTH/2.0, -PEDESTAL_TOP_DEPTH/2.0, PEDESTAL_HEIGHT)
    ])
    
    pedestal = Part.makeLoft([poly_bottom, poly_top], True, True)
    
    # 2. Aplicar redondeo en esquinas verticales (Z de 0 a PEDESTAL_HEIGHT)
    if PEDESTAL_CORNER_FILLET > 0:
        corner_edges = []
        for edge in pedestal.Edges:
            z0 = edge.Vertexes[0].Point.z
            z1 = edge.Vertexes[1].Point.z
            # Filtrar aristas de las esquinas verticales (que conectan Z=0 y Z=height)
            if (abs(z0) < 0.001 and abs(z1 - PEDESTAL_HEIGHT) < 0.001) or \
               (abs(z1) < 0.001 and abs(z0 - PEDESTAL_HEIGHT) < 0.001):
                corner_edges.append(edge)
                
        if len(corner_edges) == 4:
            pedestal = pedestal.makeFillet(PEDESTAL_CORNER_FILLET, corner_edges)
        else:
            print(f"Advertencia: Se encontraron {len(corner_edges)} esquinas en vez de 4. Se omite redondeo.")

    # 3. Aplicar chaflán superior (Z = PEDESTAL_HEIGHT)
    if PEDESTAL_TOP_CHAMFER > 0:
        top_edges = []
        for edge in pedestal.Edges:
            z0 = edge.Vertexes[0].Point.z
            z1 = edge.Vertexes[1].Point.z
            if abs(z0 - PEDESTAL_HEIGHT) < 0.001 and abs(z1 - PEDESTAL_HEIGHT) < 0.001:
                top_edges.append(edge)
        if top_edges:
            pedestal = pedestal.makeChamfer(PEDESTAL_TOP_CHAMFER, top_edges)

    # 4. Aplicar chaflán inferior anti-pie de elefante (Z = 0)
    if PEDESTAL_BOTTOM_CHAMFER > 0:
        bottom_edges = []
        for edge in pedestal.Edges:
            z0 = edge.Vertexes[0].Point.z
            z1 = edge.Vertexes[1].Point.z
            if abs(z0) < 0.001 and abs(z1) < 0.001:
                bottom_edges.append(edge)
        if bottom_edges:
            pedestal = pedestal.makeChamfer(PEDESTAL_BOTTOM_CHAMFER, bottom_edges)
            
    return pedestal


def build_racket():
    """Construye la pala de pádel orientada en su posición local (Z vertical, cara en XZ)."""
    # 1. Lengüeta de inserción (Tab)
    # Centrada en X, Y, Z de 0 a RACKET_TAB_HEIGHT
    tab = Part.makeBox(RACKET_TAB_WIDTH, RACKET_THICKNESS, RACKET_TAB_HEIGHT)
    tab.translate(App.Vector(-RACKET_TAB_WIDTH/2.0, -RACKET_THICKNESS/2.0, 0.0))
    
    # 2. Mango (Handle)
    # Z de RACKET_TAB_HEIGHT a RACKET_TAB_HEIGHT + RACKET_HANDLE_HEIGHT
    handle_z_start = RACKET_TAB_HEIGHT
    handle_box = Part.makeBox(RACKET_HANDLE_WIDTH, RACKET_THICKNESS, RACKET_HANDLE_HEIGHT)
    handle_box.translate(App.Vector(-RACKET_HANDLE_WIDTH/2.0, -RACKET_THICKNESS/2.0, handle_z_start))
    
    # Aplicar chaflán en las aristas verticales del mango para hacerlo octogonal
    vert_edges = []
    for edge in handle_box.Edges:
        z0 = edge.Vertexes[0].Point.z
        z1 = edge.Vertexes[1].Point.z
        # Identificar las aristas verticales del mango
        if abs(abs(z1 - z0) - RACKET_HANDLE_HEIGHT) < 0.001:
            vert_edges.append(edge)
            
    if len(vert_edges) == 4:
        # Un chaflán de 2.0 mm hace que el mango de 12x8 mm sea cómodamente octogonal
        handle = handle_box.makeChamfer(2.0, vert_edges)
    else:
        handle = handle_box
        print("Advertencia: No se pudieron definir las aristas verticales del mango.")

    # 3. Cuello (Throat)
    # Transición (Loft) desde el mango (Z = handle_z_end) hasta el inicio de la cabeza
    # Z de 57 a 79
    throat_z_start = handle_z_start + RACKET_HANDLE_HEIGHT  # 15 + 42 = 57
    throat_z_end = throat_z_start + RACKET_THROAT_HEIGHT    # 57 + 22 = 79
    
    # Ancho superior del cuello para fundir con la cabeza
    # Calculado dinámicamente para que coincida exactamente con el ancho del círculo a la altura Z = throat_z_end
    h = RACKET_HEAD_CENTER_Z - throat_z_end
    if h < RACKET_HEAD_RADIUS:
        throat_top_width = 2.0 * math.sqrt(RACKET_HEAD_RADIUS**2 - h**2)
    else:
        throat_top_width = RACKET_HANDLE_WIDTH

    
    poly_bottom = Part.makePolygon([
        App.Vector(-RACKET_HANDLE_WIDTH/2.0, -RACKET_THICKNESS/2.0, throat_z_start),
        App.Vector(RACKET_HANDLE_WIDTH/2.0, -RACKET_THICKNESS/2.0, throat_z_start),
        App.Vector(RACKET_HANDLE_WIDTH/2.0, RACKET_THICKNESS/2.0, throat_z_start),
        App.Vector(-RACKET_HANDLE_WIDTH/2.0, RACKET_THICKNESS/2.0, throat_z_start),
        App.Vector(-RACKET_HANDLE_WIDTH/2.0, -RACKET_THICKNESS/2.0, throat_z_start)
    ])
    
    poly_top = Part.makePolygon([
        App.Vector(-throat_top_width/2.0, -RACKET_THICKNESS/2.0, throat_z_end),
        App.Vector(throat_top_width/2.0, -RACKET_THICKNESS/2.0, throat_z_end),
        App.Vector(throat_top_width/2.0, RACKET_THICKNESS/2.0, throat_z_end),
        App.Vector(-throat_top_width/2.0, RACKET_THICKNESS/2.0, throat_z_end),
        App.Vector(-throat_top_width/2.0, -RACKET_THICKNESS/2.0, throat_z_end)
    ])
    
    throat = Part.makeLoft([poly_bottom, poly_top], True, True)

    # 4. Cabeza de la pala (Head)
    # Cilindro horizontal a lo largo del eje Y
    head_z_center = RACKET_HEAD_CENTER_Z  # 110.0
    head = Part.makeCylinder(
        RACKET_HEAD_RADIUS, 
        RACKET_THICKNESS, 
        App.Vector(0.0, -RACKET_THICKNESS/2.0, head_z_center), 
        App.Vector(0.0, 1.0, 0.0)
    )

    # 5. Fusión de las partes sólidas
    racket = tab.fuse(handle).fuse(throat).fuse(head)

    # 6. Restar la abertura triangular del cuello (V-throat)
    # Triángulo en el plano XZ, extruido en Y
    tri_apex_z = throat_z_start + 4.0  # El triángulo empieza un poco por encima del mango (Z=61)
    tri_base_z = throat_z_end          # Termina en el inicio de la cabeza (Z=79)
    
    tri_wire = Part.makePolygon([
        App.Vector(0.0, 0.0, tri_apex_z),
        App.Vector(-RACKET_THROAT_OPENING_WIDTH/2.0, 0.0, tri_base_z),
        App.Vector(RACKET_THROAT_OPENING_WIDTH/2.0, 0.0, tri_base_z),
        App.Vector(0.0, 0.0, tri_apex_z)
    ])
    tri_face = Part.Face(tri_wire)
    # Extruir más allá del espesor para un corte limpio
    tri_cutter = tri_face.extrude(App.Vector(0.0, RACKET_THICKNESS + 4.0, 0.0))
    tri_cutter.translate(App.Vector(0.0, -(RACKET_THICKNESS + 4.0)/2.0, 0.0))
    
    racket = racket.cut(tri_cutter)

    # 7. Restar el patrón de agujeros en la cabeza
    holes = []
    # Generar rejilla rectangular de agujeros
    limit = int(RACKET_HEAD_RADIUS + RACKET_HOLE_SPACING)
    for x_idx in range(-limit, limit, int(RACKET_HOLE_SPACING)):
        for z_idx in range(int(RACKET_HEAD_CENTER_Z - limit), int(RACKET_HEAD_CENTER_Z + limit), int(RACKET_HOLE_SPACING)):
            # Distancia al centro de la cabeza
            dist = math.sqrt(x_idx**2 + (z_idx - RACKET_HEAD_CENTER_Z)**2)
            # Solo colocar si está dentro del radio interno de seguridad
            if dist < (RACKET_HEAD_RADIUS - RACKET_HOLE_MARGIN):
                # Crear cilindro de corte a lo largo de Y
                hole = Part.makeCylinder(
                    RACKET_HOLE_DIAMETER/2.0, 
                    RACKET_THICKNESS + 4.0, 
                    App.Vector(x_idx, -(RACKET_THICKNESS + 4.0)/2.0, z_idx), 
                    App.Vector(0.0, 1.0, 0.0)
                )
                holes.append(hole)
                
    if holes:
        holes_compound = Part.makeCompound(holes)
        racket = racket.cut(holes_compound)
        
    return racket


def build_ball():
    """Construye la pelota de pádel en el origen (esfera)."""
    radius = BALL_DIAMETER / 2.0
    ball = Part.makeSphere(radius)
    return ball


# ==========================================
# 4. ASSEMBLY & EXPORT
# ==========================================
def main():
    validate_parameters()

    # 1. Construir las partes individuales
    pedestal_geom = build_pedestal()
    racket_geom = build_racket()
    ball_geom = build_ball()

    # 2. Posicionar la pala en el ensamblaje
    # La pala se desplaza a su offset en X, Y, y se eleva Z de modo que la lengüeta quede embutida
    # Z_racket = 0 (base de lengüeta) -> debe quedar a Z = PEDESTAL_HEIGHT - RACKET_TAB_HEIGHT
    racket_z_trans = PEDESTAL_HEIGHT - RACKET_TAB_HEIGHT
    racket_geom.translate(App.Vector(RACKET_OFFSET_X, RACKET_OFFSET_Y, racket_z_trans))

    # 3. Posicionar la pelota en el ensamblaje
    # Z_ball = 0 (centro) -> debe quedar a Z = PEDESTAL_HEIGHT + BALL_RADIUS - BALL_EMBED_DEPTH
    ball_radius = BALL_DIAMETER / 2.0
    ball_z_trans = PEDESTAL_HEIGHT + ball_radius - BALL_EMBED_DEPTH
    ball_geom.translate(App.Vector(BALL_OFFSET_X, BALL_OFFSET_Y, ball_z_trans))

    # 4. Mecanizar el pedestal para alojar las partes (sustracciones para impresión AMS perfecta)
    # Creamos copias de corte para no alterar las piezas originales que se exportarán
    racket_cutter = racket_geom.copy()
    ball_cutter = ball_geom.copy()

    # Cortamos los alojamientos en el pedestal
    pedestal_geom = pedestal_geom.cut(racket_cutter)
    pedestal_geom = pedestal_geom.cut(ball_cutter)

    # 5. Documento, validación y exportación de STLs individuales
    # Los nombres coinciden con los usados en notes.md para la asignación AMS
    features = publish_part(PART_NAME, {
        "pedestal": pedestal_geom,
        "racket": racket_geom,
        "ball": ball_geom,
    }, export_step=False, export_stl=EXPORT_STL)

    # 6. Compuesto de ensamblaje y exportación del STEP consolidado
    doc = App.activeDocument()
    existing_assembly = doc.getObject(f"{PART_NAME}_assembly")
    if existing_assembly:
        doc.removeObject(existing_assembly.Name)
    assembly_obj = doc.addObject("Part::Compound", f"{PART_NAME}_assembly")
    assembly_obj.Links = [features["pedestal"], features["racket"], features["ball"]]
    doc.recompute()

    if EXPORT_STEP:
        assembly_step = os.path.join(get_output_dir(PART_NAME), f"{PART_NAME}_assembly.step")
        print(f"Exportando STEP Ensamblaje: {assembly_step}")
        Part.export([assembly_obj], assembly_step)

    print(f"Trofeo de pádel paramétrico '{PART_NAME}' generado correctamente.")


# Determinar contexto de ejecución
try:
    macro_name = os.path.splitext(os.path.basename(__file__))[0]
except NameError:
    macro_name = PART_NAME

if __name__ in ("__main__", macro_name):
    main()
