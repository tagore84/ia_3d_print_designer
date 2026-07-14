"""FreeCAD parametric macro for bandeja_router.

Genera una bandeja de router modular y ligera con un diseño de columna central
(espina dorsal) y brazos de soporte continuos. Está adaptada para ser impresa
en la BambuLab P1S (volumen de cama 256x256x256 mm). Las partes modulares encajan
mediante juntas de media madera (half-lap joints) que ahorran material y optimizan la rigidez.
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
# 1. PARAMETERS (Valores en mm)
# ==========================================
PART_NAME = "bandeja_router"

# Dimensiones generales del ensamblaje
TOTAL_WIDTH = 390.0        # Ancho total exterior (bandeja + 2 soportes laterales)
TOTAL_DEPTH = 250.0        # Profundidad útil de la bandeja y soportes
TOTAL_HEIGHT = 380.0       # Altura total del soporte lateral
WALL_THICKNESS = 1.6       # Espesor de la base de la bandeja (4 capas a 0.4mm)
LIP_HEIGHT = 15.0          # Altura del labio protector de la bandeja

# Parámetros del soporte lateral
BRACKET_WIDTH = 10.0       # Ancho de la estructura del soporte lateral (eje X)
BRACKET_DEPTH = 250.0      # Profundidad del soporte lateral (eje Y)
BRACKET_HEIGHT = 380.0     # Altura total del soporte lateral
SPINE_WIDTH_Y = 20.0       # Ancho de la columna vertical central (eje Y)
FOOT_HEIGHT = 10.0         # Altura del pie de apoyo estabilizador inferior
LEDGE_INWARD = 10.0        # Ancho de la repisa continua de soporte hacia el interior
LEDGE_HEIGHT = 10.0        # Altura del brazo de soporte horizontal
CONNECT_OVERLAP = 25.0     # Longitud de la junta modular superpuesta (half-lap)

# Parámetros de ranuras de ventilación (bandeja)
VENT_SLOT_WIDTH = 8.0      # Ancho de ranura de ventilación
VENT_SLOT_SPACING = 16.0   # Espaciado entre ranuras (de centro a centro)

# Tolerancias FDM y Tornillería
CLEARANCE = 0.20           # Holgura de encaje nominal
SCREW_HOLE_DIA = 3.2       # Diámetro de agujeros para tornillos M3 (pasantes)
NUT_POCKET_WIDTH = 6.0     # Ancho del bolsillo cuadrado para tuerca M3
NUT_POCKET_DEPTH = 3.0     # Profundidad del bolsillo de tuerca M3
BOTTOM_CHAMFER = 0.5       # Chaflán anti-pie de elefante para base de impresión

# Configuración de exportación
EXPORT_STEP = True
EXPORT_STL = True

# Dimensiones derivadas
TRAY_HALF_WIDTH = (TOTAL_WIDTH - 2 * BRACKET_WIDTH) / 2.0  # Ancho de cada mitad = 185mm
PART_HEIGHT = (BRACKET_HEIGHT + CONNECT_OVERLAP) / 2.0     # Altura de cada mitad del soporte = 202.5mm


# ==========================================
# 2. HELPERS
# ==========================================
def validate_parameters():
    """Valida los parámetros de diseño para asegurar coherencia física."""
    if TOTAL_WIDTH <= 0 or TOTAL_DEPTH <= 0 or TOTAL_HEIGHT <= 0:
        raise ValueError("Las dimensiones principales deben ser mayores que cero.")
    if WALL_THICKNESS <= 0:
        raise ValueError("El espesor de pared (WALL_THICKNESS) debe ser mayor que cero.")
    if BRACKET_WIDTH <= 0 or BRACKET_DEPTH <= 0:
        raise ValueError("Las dimensiones del soporte lateral deben ser mayores que cero.")
    if TRAY_HALF_WIDTH > 256.0 or TOTAL_DEPTH > 256.0:
        raise ValueError("Los componentes exceden el límite de la cama de la BambuLab P1S (256mm).")
    if PART_HEIGHT > 256.0:
        raise ValueError("La altura de las piezas del soporte excede el límite de la cama de la BambuLab P1S.")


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
# 3. GEOMETRY BUILDERS
# ==========================================
def build_tray_half():
    """Genera una mitad simétrica de la bandeja con ranuras y taladros."""
    # 1. Base principal
    base = Part.makeBox(TRAY_HALF_WIDTH, TOTAL_DEPTH, WALL_THICKNESS)
    
    # 2. Labios frontales y traseros para contención
    front_lip = Part.makeBox(TRAY_HALF_WIDTH, WALL_THICKNESS, LIP_HEIGHT)
    back_lip = Part.makeBox(TRAY_HALF_WIDTH, WALL_THICKNESS, LIP_HEIGHT)
    back_lip.translate(App.Vector(0.0, TOTAL_DEPTH - WALL_THICKNESS, 0.0))
    
    tray = base.fuse(front_lip).fuse(back_lip)
    
    # 3. Aplicar chaflán anti-pie de elefante en la base exterior antes de los cortes
    if BOTTOM_CHAMFER > 0:
        bot_edges = get_bottom_outer_edges(tray)
        if bot_edges:
            tray = tray.makeChamfer(BOTTOM_CHAMFER, bot_edges)
            
    # 4. Ranuras de ventilación (del eje Y=15 a Y=TOTAL_DEPTH-15)
    slot_w = VENT_SLOT_WIDTH
    slot_sp = VENT_SLOT_SPACING
    slot_l = TOTAL_DEPTH - 30.0
    start_x = 20.0
    end_x = TRAY_HALF_WIDTH - 20.0
    
    x = start_x
    slots = []
    while x + slot_w <= end_x:
        slot = Part.makeBox(slot_w, slot_l, WALL_THICKNESS + 2.0)
        slot.translate(App.Vector(x, 15.0, -1.0))
        slots.append(slot)
        x += slot_sp
        
    for slot in slots:
        tray = tray.cut(slot)
        
    # 5. Agujeros de montaje al soporte lateral (en X = 5.0)
    # Centrados con los pilares del soporte lateral en Y = 40.0 e Y = 210.0
    hole_radius = SCREW_HOLE_DIA / 2.0
    m_hole1 = Part.makeCylinder(hole_radius, WALL_THICKNESS + 2.0, App.Vector(5.0, 40.0, -1.0), App.Vector(0.0, 0.0, 1.0))
    m_hole2 = Part.makeCylinder(hole_radius, WALL_THICKNESS + 2.0, App.Vector(5.0, 210.0, -1.0), App.Vector(0.0, 0.0, 1.0))
    
    # 6. Agujeros de conexión de unión central (en X = TRAY_HALF_WIDTH - 7.5)
    # Distribuidos en Y = 30.0, Y = 125.0, Y = 220.0
    j_hole1 = Part.makeCylinder(hole_radius, WALL_THICKNESS + 2.0, App.Vector(TRAY_HALF_WIDTH - 7.5, 30.0, -1.0), App.Vector(0.0, 0.0, 1.0))
    j_hole2 = Part.makeCylinder(hole_radius, WALL_THICKNESS + 2.0, App.Vector(TRAY_HALF_WIDTH - 7.5, 125.0, -1.0), App.Vector(0.0, 0.0, 1.0))
    j_hole3 = Part.makeCylinder(hole_radius, WALL_THICKNESS + 2.0, App.Vector(TRAY_HALF_WIDTH - 7.5, 220.0, -1.0), App.Vector(0.0, 0.0, 1.0))
    
    tray = tray.cut(m_hole1).cut(m_hole2).cut(j_hole1).cut(j_hole2).cut(j_hole3)
    return tray


def build_joining_plate():
    """Genera la pletina de unión para atornillar las dos mitades por debajo."""
    plate = Part.makeBox(20.0, TOTAL_DEPTH, 3.0)
    
    # Chaflán anti-pie de elefante
    if BOTTOM_CHAMFER > 0:
        bot_edges = get_bottom_outer_edges(plate)
        if bot_edges:
            plate = plate.makeChamfer(BOTTOM_CHAMFER, bot_edges)
            
    # Agujeros pasantes a local X = 2.5 y X = 17.5
    # Y = 30.0, Y = 125.0, Y = 220.0
    hole_radius = SCREW_HOLE_DIA / 2.0
    for x_pos in [2.5, 17.5]:
        for y_pos in [30.0, 125.0, 220.0]:
            hole = Part.makeCylinder(hole_radius, 5.0, App.Vector(x_pos, y_pos, -1.0), App.Vector(0.0, 0.0, 1.0))
            plate = plate.cut(hole)
            
    return plate


def build_lower_support():
    """Genera el soporte lateral inferior con pie horizontal, columna central y repisa continua."""
    # 1. Columna central
    # X de 0 a BRACKET_WIDTH, Y de 125 - SPINE_WIDTH_Y/2 a 125 + SPINE_WIDTH_Y/2, Z de 0 a PART_HEIGHT
    spine_y_start = 125.0 - (SPINE_WIDTH_Y / 2.0)
    spine = Part.makeBox(BRACKET_WIDTH, SPINE_WIDTH_Y, PART_HEIGHT)
    spine.translate(App.Vector(0.0, spine_y_start, 0.0))
    
    # 2. Pie horizontal de apoyo continuo (Z de 0 a FOOT_HEIGHT)
    foot = Part.makeBox(BRACKET_WIDTH, TOTAL_DEPTH, FOOT_HEIGHT)
    
    # 3. Repisa de soporte continua para la bandeja (Z de 50 a 60)
    # Sobresale LEDGE_INWARD hacia el interior (X de BRACKET_WIDTH a BRACKET_WIDTH + LEDGE_INWARD)
    ledge = Part.makeBox(LEDGE_INWARD, TOTAL_DEPTH, LEDGE_HEIGHT)
    ledge.translate(App.Vector(BRACKET_WIDTH, 0.0, 50.0))
    
    bracket = spine.fuse(foot).fuse(ledge)
    
    # 4. Chaflán en base exterior (Z = 0)
    if BOTTOM_CHAMFER > 0:
        bot_edges = get_bottom_outer_edges(bracket)
        if bot_edges:
            bracket = bracket.makeChamfer(BOTTOM_CHAMFER, bot_edges)
            
    # 5. Agujeros de tornillo y pockets de tuerca en la repisa continua
    # Centrados en Y = 40.0 e Y = 210.0. Posición X = BRACKET_WIDTH + LEDGE_INWARD / 2.0
    hole_radius = SCREW_HOLE_DIA / 2.0
    ledge_hole_x = BRACKET_WIDTH + (LEDGE_INWARD / 2.0)
    
    h1 = Part.makeCylinder(hole_radius, LEDGE_HEIGHT + 2.0, App.Vector(ledge_hole_x, 40.0, 49.0), App.Vector(0.0, 0.0, 1.0))
    p1 = Part.makeBox(NUT_POCKET_WIDTH, NUT_POCKET_WIDTH, NUT_POCKET_DEPTH)
    p1.translate(App.Vector(ledge_hole_x - NUT_POCKET_WIDTH / 2.0, 40.0 - NUT_POCKET_WIDTH / 2.0, 50.0))
    
    h2 = Part.makeCylinder(hole_radius, LEDGE_HEIGHT + 2.0, App.Vector(ledge_hole_x, 210.0, 49.0), App.Vector(0.0, 0.0, 1.0))
    p2 = Part.makeBox(NUT_POCKET_WIDTH, NUT_POCKET_WIDTH, NUT_POCKET_DEPTH)
    p2.translate(App.Vector(ledge_hole_x - NUT_POCKET_WIDTH / 2.0, 210.0 - NUT_POCKET_WIDTH / 2.0, 50.0))
    
    bracket = bracket.cut(h1).cut(p1).cut(h2).cut(p2)
    
    # 6. Corte de la junta traslapada superior (Z de PART_HEIGHT - CONNECT_OVERLAP a PART_HEIGHT)
    # Se reduce el espesor del soporte a la mitad en la columna (corta de X = BRACKET_WIDTH/2 a BRACKET_WIDTH)
    cut_x = BRACKET_WIDTH / 2.0
    lap_cut = Part.makeBox(cut_x + 1.0, SPINE_WIDTH_Y + 2.0, CONNECT_OVERLAP + 1.0)
    lap_cut.translate(App.Vector(cut_x, spine_y_start - 1.0, PART_HEIGHT - CONNECT_OVERLAP))
    
    bracket = bracket.cut(lap_cut)
    
    # 7. Agujero de bloqueo pasante transversal (en eje X) en el centro del traslape
    # Posicionado a Z = PART_HEIGHT - CONNECT_OVERLAP / 2.0, Y = 125.0
    lock_z = PART_HEIGHT - (CONNECT_OVERLAP / 2.0)
    lock_hole = Part.makeCylinder(hole_radius, BRACKET_WIDTH + 2.0, App.Vector(-1.0, 125.0, lock_z), App.Vector(1.0, 0.0, 0.0))
    
    # Pocket de tuerca en la cara exterior (X = 0) para bloquear el tornillo modular
    lock_pocket = Part.makeBox(NUT_POCKET_DEPTH, NUT_POCKET_WIDTH, NUT_POCKET_WIDTH)
    lock_pocket.translate(App.Vector(0.0, 125.0 - NUT_POCKET_WIDTH / 2.0, lock_z - NUT_POCKET_WIDTH / 2.0))
    
    bracket = bracket.cut(lock_hole).cut(lock_pocket)
    return bracket


def build_upper_support():
    """Genera el soporte lateral superior con columna central, repisa superior y espiga traslapada inferior."""
    spine_y_start = 125.0 - (SPINE_WIDTH_Y / 2.0)
    
    # 1. Columna central
    spine = Part.makeBox(BRACKET_WIDTH, SPINE_WIDTH_Y, PART_HEIGHT)
    spine.translate(App.Vector(0.0, spine_y_start, 0.0))
    
    # 2. Repisa de soporte continua superior para una segunda bandeja opcional (Z de 140 a 150)
    ledge = Part.makeBox(LEDGE_INWARD, TOTAL_DEPTH, LEDGE_HEIGHT)
    ledge.translate(App.Vector(BRACKET_WIDTH, 0.0, 140.0))
    
    bracket = spine.fuse(ledge)
    
    # 3. Agujeros de tornillo y pockets de tuerca en la repisa superior
    hole_radius = SCREW_HOLE_DIA / 2.0
    ledge_hole_x = BRACKET_WIDTH + (LEDGE_INWARD / 2.0)
    
    h1 = Part.makeCylinder(hole_radius, LEDGE_HEIGHT + 2.0, App.Vector(ledge_hole_x, 40.0, 139.0), App.Vector(0.0, 0.0, 1.0))
    p1 = Part.makeBox(NUT_POCKET_WIDTH, NUT_POCKET_WIDTH, NUT_POCKET_DEPTH)
    p1.translate(App.Vector(ledge_hole_x - NUT_POCKET_WIDTH / 2.0, 40.0 - NUT_POCKET_WIDTH / 2.0, 140.0))
    
    h2 = Part.makeCylinder(hole_radius, LEDGE_HEIGHT + 2.0, App.Vector(ledge_hole_x, 210.0, 139.0), App.Vector(0.0, 0.0, 1.0))
    p2 = Part.makeBox(NUT_POCKET_WIDTH, NUT_POCKET_WIDTH, NUT_POCKET_DEPTH)
    p2.translate(App.Vector(ledge_hole_x - NUT_POCKET_WIDTH / 2.0, 210.0 - NUT_POCKET_WIDTH / 2.0, 140.0))
    
    bracket = bracket.cut(h1).cut(p1).cut(h2).cut(p2)
    
    # 4. Corte de la junta traslapada inferior (Z de 0 a CONNECT_OVERLAP)
    # Corta la mitad exterior (X de 0 a BRACKET_WIDTH/2) para encajar con el soporte inferior
    cut_x = BRACKET_WIDTH / 2.0
    lap_cut = Part.makeBox(cut_x + 1.0, SPINE_WIDTH_Y + 2.0, CONNECT_OVERLAP + 1.0)
    lap_cut.translate(App.Vector(-1.0, spine_y_start - 1.0, -0.5))
    
    bracket = bracket.cut(lap_cut)
    
    # 5. Agujero de bloqueo pasante transversal (en eje X) en el centro del traslape inferior
    # Posicionado a Z = CONNECT_OVERLAP / 2.0, Y = 125.0
    lock_z = CONNECT_OVERLAP / 2.0
    lock_hole = Part.makeCylinder(hole_radius, BRACKET_WIDTH + 2.0, App.Vector(-1.0, 125.0, lock_z), App.Vector(1.0, 0.0, 0.0))
    
    bracket = bracket.cut(lock_hole)
    return bracket


# ==========================================
# 4. MAIN ENTRY POINT
# ==========================================
def main():
    # 1. Validar parámetros de diseño
    validate_parameters()

    # 2. Construir geometrías individuales
    print("Modelando mitad de bandeja...")
    tray_half_shape = build_tray_half()

    print("Modelando placa de unión...")
    joining_plate_shape = build_joining_plate()

    print("Modelando soporte lateral inferior...")
    lower_support_shape = build_lower_support()

    print("Modelando soporte lateral superior...")
    upper_support_shape = build_upper_support()

    shapes = {
        "bandeja_mitad": tray_half_shape,
        "placa_union": joining_plate_shape,
        "soporte_inferior": lower_support_shape,
        "soporte_superior": upper_support_shape
    }

    # Distribución en el espacio CAD para presentación visual no superpuesta
    offsets = {
        "bandeja_mitad": App.Vector(0.0, 0.0, 0.0),
        "placa_union": App.Vector(210.0, 0.0, 0.0),
        "soporte_inferior": App.Vector(0.0, 300.0, 0.0),
        "soporte_superior": App.Vector(100.0, 300.0, 0.0)
    }

    # 3. Documento, validación, exportación STEP/STL y guardado FCStd
    publish_part(PART_NAME, shapes, offsets=offsets,
                 export_step=EXPORT_STEP, export_stl=EXPORT_STL, save_fcstd=True)

    print("¡Generación paramétrica modular completada con éxito!")


try:
    macro_name = os.path.splitext(os.path.basename(__file__))[0]
except NameError:
    macro_name = PART_NAME

if __name__ in ("__main__", macro_name):
    main()
