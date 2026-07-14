"""FreeCAD parametric macro for inserto_lets_go_to_japan.

Genera las bandejas organizadoras para el juego de mesa 'Let's Go! To Japan' (edición retail),
adaptadas para cartas con fundas de tamaño Tarot.
Exporta archivos STEP y STL independientes para cada tipo de bandeja.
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

from framework.export import export_shape, get_part_dir, get_output_dir

# ==========================================
# 1. PARAMETERS & CONFIGURATION
# ==========================================
PART_NAME = "inserto_lets_go_to_japan"

# Parámetros por defecto (en mm)
PARAMS = {
    "part_name": "inserto_lets_go_to_japan",
    "export_step": True,
    "export_stl": True,
    "tolerances": {
        "clearance_loose_mm": 0.3
    },
    "box_inner": {
        "length_mm": 236.0,
        "width_mm": 236.0,
        "height_mm": 70.0
    },
    "cards": {
        "length_mm": 120.0,
        "width_mm": 70.0,
        "thickness_sleeved_mm": 0.52,
        "count_per_deck": 80,
        "clearance_x_mm": 5.6,  # 70 + 5.6 = 75.6 mm de ranura
        "clearance_y_mm": 5.8   # 120 + 5.8 = 125.8 mm de ranura
    },
    "trays": {
        "wall_thickness_mm": 1.6,
        "bottom_thickness_mm": 2.0,
        "total_height_mm": 47.0,
        "card_tray": {
            "finger_hole_diameter_mm": 25.0,
            "finger_cut_width_mm": 30.0,
            "finger_cut_depth_mm": 15.0
        },
        "player_tray": {
            "height_mm": 23.5,
            "stacking_lip_mm": 1.5,
            "corner_radius_mm": 3.0
        },
        "resource_tray": {
            "scoop_radius_mm": 8.0
        }
    }
}

# Carga de parámetros desde params.yaml (si existe)
params_path = os.path.join(get_part_dir(PART_NAME), "params.yaml")

if os.path.exists(params_path):
    try:
        import yaml
        with open(params_path, "r", encoding="utf-8") as f:
            user_params = yaml.safe_load(f)
            if user_params:
                def merge_dicts(target, source):
                    for k, v in source.items():
                        if k in target and isinstance(target[k], dict) and isinstance(v, dict):
                            merge_dicts(target[k], v)
                        else:
                            target[k] = v
                merge_dicts(PARAMS, user_params)
                print("Parámetros leídos correctamente de params.yaml")
    except Exception as e:
        print(f"Advertencia: No se pudo importar yaml o procesar params.yaml ({e}). Usando defaults.")

# Validación básica
MAX_PRINTER_SIZE = 256.0


# ==========================================
# 2. HELPERS (Filtros Geométricos)
# ==========================================
def get_vertical_edges(shape):
    """Devuelve las aristas verticales (paralelas al eje Z)."""
    vertical_edges = []
    z_axis = App.Vector(0, 0, 1)
    tol = 0.001
    
    for edge in shape.Edges:
        if isinstance(edge.Curve, Part.Line):
            start = edge.Vertexes[0].Point
            end = edge.Vertexes[1].Point
            direction = (end - start).normalize()
            if abs(direction.dot(z_axis)) > 0.999:
                vertical_edges.append(edge)
    return vertical_edges


def get_bottom_edges(shape):
    """Devuelve todas las aristas de la base exterior (Z = 0) para chaflanes."""
    bottom_edges = []
    tol = 0.01
    
    for edge in shape.Edges:
        on_bottom = True
        for vertex in edge.Vertexes:
            if abs(vertex.Point.z) > tol:
                on_bottom = False
                break
        if on_bottom:
            bottom_edges.append(edge)
    return bottom_edges


def make_horizontal_cylinder_x(radius, length, position):
    """Crea un cilindro horizontal paralelo al eje X y centrado en la posición dada."""
    cyl = Part.makeCylinder(radius, length)
    # Rotar 90 grados alrededor de Y para alinearlo con X
    cyl.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), 90)
    # Centrar en X y mover a posición final
    cyl.translate(position - App.Vector(length / 2.0, 0.0, 0.0))
    return cyl


# ==========================================
# 3. GEOMETRY BUILDERS
# ==========================================
def build_card_tray():
    """Construye la bandeja doble de cartas para fundas Tarot."""
    wall = PARAMS["trays"]["wall_thickness_mm"]
    bottom = PARAMS["trays"]["bottom_thickness_mm"]
    height = PARAMS["trays"]["total_height_mm"]
    
    card_w = PARAMS["cards"]["width_mm"]
    card_l = PARAMS["cards"]["length_mm"]
    cl_x = PARAMS["cards"]["clearance_x_mm"]
    cl_y = PARAMS["cards"]["clearance_y_mm"]
    
    # Ancho y largo útil de cada ranura
    slot_w = card_w + cl_x  # 75.6 mm
    slot_l = card_l + cl_y  # 125.8 mm
    slot_d = height - bottom  # 45.0 mm
    
    # Dimensiones exteriores totales
    total_w = wall * 3 + slot_w * 2  # 156.0 mm
    total_l = wall * 2 + slot_l      # 129.0 mm
    
    # 1. Bloque principal
    outer_box = Part.makeBox(total_w, total_l, height)
    
    # Redondeado exterior vertical
    vert_edges = get_vertical_edges(outer_box)
    if len(vert_edges) == 4:
        outer_box = outer_box.makeFillet(3.0, vert_edges)
        
    # 2. Cavidades para las cartas
    cavities = []
    for offset_x in [wall, wall + slot_w + wall]:
        cav = Part.makeBox(slot_w, slot_l, slot_d)
        # Redondear esquinas internas
        cav_vert = get_vertical_edges(cav)
        if len(cav_vert) == 4:
            cav = cav.makeFillet(1.4, cav_vert)
        cav.translate(App.Vector(offset_x, wall, bottom))
        cavities.append(cav)
        
    # Sustracción de cavidades
    shape = outer_box
    for cav in cavities:
        shape = shape.cut(cav)
        
    # 3. Agujeros inferiores para empujar las cartas (Z = 0)
    hole_r = PARAMS["trays"]["card_tray"]["finger_hole_diameter_mm"] / 2.0
    for cx in [wall + slot_w / 2.0, wall + slot_w + wall + slot_w / 2.0]:
        cy = wall + slot_l / 2.0
        hole = Part.makeCylinder(hole_r, bottom + 5.0)
        hole.translate(App.Vector(cx, cy, -2.0))
        shape = shape.cut(hole)
        
    # 4. Rebajes en las paredes frontal/posterior para pinzar
    cut_r = PARAMS["trays"]["card_tray"]["finger_cut_depth_mm"]
    cut_l = PARAMS["trays"]["card_tray"]["finger_cut_width_mm"]
    for cx in [wall + slot_w / 2.0, wall + slot_w + wall + slot_w / 2.0]:
        for cy in [0.0, total_l]:
            cyl = make_horizontal_cylinder_x(cut_r, cut_l + 20.0, App.Vector(cx, cy, height))
            shape = shape.cut(cyl)
            
    # 5. Chaflán anti-pie de elefante en la base
    bot_edges = get_bottom_edges(shape)
    if bot_edges:
        shape = shape.makeChamfer(0.5, bot_edges)
        
    return shape


def build_player_tray():
    """Construye una bandeja individual de fichas para jugador."""
    pt_params = PARAMS["trays"]["player_tray"]
    width = 74.0
    length = 60.0
    height = pt_params["height_mm"]  # 23.5 mm
    
    wall = 1.2  # Pared delgada para maximizar espacio interior
    bottom = PARAMS["trays"]["bottom_thickness_mm"]
    stack_h = pt_params["stacking_lip_mm"]  # 1.5 mm
    clearance = PARAMS["tolerances"]["clearance_loose_mm"]  # 0.3 mm
    
    # 1. Caja externa
    outer_box = Part.makeBox(width, length, height)
    vert_edges = get_vertical_edges(outer_box)
    if len(vert_edges) == 4:
        outer_box = outer_box.makeFillet(pt_params["corner_radius_mm"], vert_edges)
        
    # 2. Cavidad interior principal
    cav_w = width - 2 * wall
    cav_l = length - 2 * wall
    cav_d = height - bottom
    cav = Part.makeBox(cav_w, cav_l, cav_d)
    
    # Redondeado interior
    cav_vert = get_vertical_edges(cav)
    if len(cav_vert) == 4:
        cav = cav.makeFillet(max(0.5, pt_params["corner_radius_mm"] - wall), cav_vert)
    cav.translate(App.Vector(wall, wall, bottom))
    
    # 3. Rebaje superior para apilamiento (escalón interior superior)
    # Ancho del labio del fondo de la bandeja superior es: (width - 2 * chamfer_bottom) = 74 - 2*1 = 72 mm.
    # El rebaje superior debe ser de 72 + 2 * clearance = 72.6 mm.
    lip_w = width - 2.0 + 2 * clearance
    lip_l = length - 2.0 + 2 * clearance
    lip_box = Part.makeBox(lip_w, lip_l, stack_h + 0.5)
    
    lip_vert = get_vertical_edges(lip_box)
    if len(lip_vert) == 4:
        lip_box = lip_box.makeFillet(max(0.5, pt_params["corner_radius_mm"] - 1.0 + clearance), lip_vert)
    lip_box.translate(App.Vector((width - lip_w)/2.0, (length - lip_l)/2.0, height - stack_h))
    
    # Cortes
    shape = outer_box.cut(cav).cut(lip_box)
    
    # 4. Chaflán exterior de apilamiento en la base (1.0 mm)
    bot_edges = get_bottom_edges(shape)
    if bot_edges:
        shape = shape.makeChamfer(1.0, bot_edges)
        
    return shape


def make_scoop_compartment(w, l, d, scoop_r):
    """Construye una cavidad prismática con base curvada (rampas en Y)."""
    box = Part.makeBox(w, l, d)
    if scoop_r > 0:
        edges_to_fillet = []
        tol = 0.001
        for edge in box.Edges:
            if isinstance(edge.Curve, Part.Line):
                start = edge.Vertexes[0].Point
                end = edge.Vertexes[1].Point
                # Paralelas al eje X en el fondo Z = 0
                is_parallel_x = abs(start.y - end.y) < tol and abs(start.z - end.z) < tol
                is_on_bottom = abs(start.z) < tol
                if is_parallel_x and is_on_bottom:
                    edges_to_fillet.append(edge)
        if len(edges_to_fillet) == 2:
            try:
                box = box.makeFillet(scoop_r, edges_to_fillet)
            except Exception as e:
                print(f"Error al redondear rampa (scoop): {e}. Se genera caja plana.")
    return box


def build_resource_tray():
    """Construye la bandeja de recursos general con 4 divisiones curvadas."""
    wall = PARAMS["trays"]["wall_thickness_mm"]
    bottom = PARAMS["trays"]["bottom_thickness_mm"]
    height = PARAMS["trays"]["total_height_mm"]
    scoop_r = PARAMS["trays"]["resource_tray"]["scoop_radius_mm"]
    
    total_w = 230.0
    total_l = 100.0
    
    # 1. Bloque principal
    outer_box = Part.makeBox(total_w, total_l, height)
    vert_edges = get_vertical_edges(outer_box)
    if len(vert_edges) == 4:
        outer_box = outer_box.makeFillet(3.0, vert_edges)
        
    # 2. Compartimentos (4 divisiones a lo ancho)
    comp_w = (total_w - wall * 5) / 4.0  # ~55.5 mm
    comp_l = total_l - wall * 2          # ~96.8 mm
    comp_d = height - bottom             # ~45.0 mm
    
    shape = outer_box
    for i in range(4):
        cx = wall + i * (comp_w + wall)
        cy = wall
        comp = make_scoop_compartment(comp_w, comp_l, comp_d, scoop_r)
        comp.translate(App.Vector(cx, cy, bottom))
        shape = shape.cut(comp)
        
    # 3. Chaflán exterior en la base (0.5 mm)
    bot_edges = get_bottom_edges(shape)
    if bot_edges:
        shape = shape.makeChamfer(0.5, bot_edges)
        
    return shape


# ==========================================
# 4. MAIN & ASSEMBLY
# ==========================================
def main():
    doc = App.activeDocument()
    if not doc:
        doc = App.newDocument(PART_NAME)
    else:
        # Limpiar objetos previos si existen para permitir re-ejecución
        for name in [
            "Card_Tray", "Resource_Tray", 
            "Player_Tray_1", "Player_Tray_2", "Player_Tray_3", "Player_Tray_4",
            "Card_Tray_Base", "Resource_Tray_Base", "Player_Tray_Base"
        ]:
            existing = doc.getObject(name)
            if existing:
                doc.removeObject(existing.Name)
                
    # A. CONSTRUCCIÓN DE LAS PIEZAS BASE (en origen 0,0,0)
    print("Construyendo bandejas...")
    card_shape = build_card_tray()
    player_shape = build_player_tray()
    resource_shape = build_resource_tray()
    
    # B. EXPORTACIÓN INDIVIDUAL (desde el origen)
    output_dir = get_output_dir(PART_NAME)
    for name, shape in [("card_tray", card_shape),
                        ("player_tray", player_shape),
                        ("resource_tray", resource_shape)]:
        export_shape(shape, name, output_dir,
                     export_step=PARAMS["export_step"],
                     export_stl=PARAMS["export_stl"],
                     doc=doc)

    # C. CREACIÓN DEL ENSAMBLAJE VISUAL (Posicionamiento en la caja)
    print("Creando ensamblaje de la caja...")
    
    # Bandeja de Cartas (esquina inferior izquierda)
    card_obj = doc.addObject("Part::Feature", "Card_Tray")
    card_obj.Shape = card_shape
    card_obj.Placement = App.Placement(App.Vector(0.0, 0.0, 0.0), App.Rotation(0, 0, 0))
    
    # Bandejas de Jugador (apiladas en 2x2 a la derecha de la bandeja de cartas)
    player_positions = [
        App.Vector(156.0, 0.0, 0.0),
        App.Vector(156.0, 60.0, 0.0),
        App.Vector(156.0, 0.0, 23.5),
        App.Vector(156.0, 60.0, 23.5)
    ]
    for i, pos in enumerate(player_positions):
        p_obj = doc.addObject("Part::Feature", f"Player_Tray_{i+1}")
        p_obj.Shape = player_shape
        p_obj.Placement = App.Placement(pos, App.Rotation(0, 0, 0))
        
    # Bandeja de Recursos (superior, ocupando todo el ancho de la caja)
    res_obj = doc.addObject("Part::Feature", "Resource_Tray")
    res_obj.Shape = resource_shape
    res_obj.Placement = App.Placement(App.Vector(0.0, 129.0, 0.0), App.Rotation(0, 0, 0))
    
    doc.recompute()
    print("Inserto paramétrico generado y ensamblado en el espacio de la caja de 236 x 236 mm.")


try:
    macro_name = os.path.splitext(os.path.basename(__file__))[0]
except NameError:
    macro_name = PART_NAME

if __name__ in ("__main__", macro_name, PART_NAME):
    main()

