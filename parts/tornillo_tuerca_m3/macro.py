"""FreeCAD parametric macro for tornillo_tuerca_m3.

Genera tornillos y tuercas M3 imprimibles optimizados para FDM (paso grueso de 0.8mm).
Crea piezas individuales y un kit completo (12 tornillos, 12 tuercas) organizado en una
placa de impresión para facilitar la fabricación de la bandeja de router.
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

from framework.export import publish_part, get_part_dir

# ==========================================
# 1. PARAMETERS (Valores por defecto)
# ==========================================
PART_NAME = "tornillo_tuerca_m3"
MATERIAL = "PLA"

# Configuración de impresión
NOZZLE_MM = 0.4
LAYER_HEIGHT_MM = 0.10
EXPORT_STEP = True
EXPORT_STL = True

# Dimensiones geométricas del tornillo (en mm)
BOLT_OUTER_DIA = 2.9     # Diámetro exterior de rosca (ajuste para agujero de 3.2mm)
BOLT_CORE_DIA = 2.3      # Diámetro de núcleo
THREAD_PITCH = 0.8       # Paso de rosca grueso para FDM (estándar M3 es 0.5mm)
THREAD_FLAT_TIP = 0.2    # Ancho plano en el extremo del filete de la rosca
HEAD_WIDTH_FF = 5.5      # Ancho entre caras de cabeza hexagonal (estándar M3)
HEAD_HEIGHT = 2.0        # Espesor de la cabeza del tornillo
NECK_CHAMFER = 0.5       # Chaflán de refuerzo de la unión cabeza-eje

# Dimensiones de la tuerca (en mm)
NUT_WIDTH_FF = 5.5       # Ancho entre caras de la tuerca (para alojamientos de 6.0mm)
NUT_THICKNESS = 2.4      # Espesor de la tuerca (para alojamientos de 3.0mm)
NUT_INNER_DIA = 3.1      # Diámetro interior del agujero de la tuerca
NUT_GROOVE_DIA = 3.7     # Diámetro de fondo de rosca de la tuerca

# Configuración de cantidades para el kit
KIT_SHORT_LENGTH = 8.0   # Longitud de tornillo corto
KIT_SHORT_COUNT = 6
KIT_LONG_LENGTH = 12.0   # Longitud de tornillo largo
KIT_LONG_COUNT = 6
KIT_NUT_COUNT = 12

MAX_PRINTER_SIZE = 256.0


# ==========================================
# 2. HELPERS (Carga de Parámetros y Utilidades)
# ==========================================
def load_parameters():
    """Carga los parámetros desde params.yaml si existe, con fallback a las constantes."""
    global PART_NAME, MATERIAL, NOZZLE_MM, LAYER_HEIGHT_MM, EXPORT_STEP, EXPORT_STL
    global BOLT_OUTER_DIA, BOLT_CORE_DIA, THREAD_PITCH, THREAD_FLAT_TIP, HEAD_WIDTH_FF, HEAD_HEIGHT, NECK_CHAMFER
    global NUT_WIDTH_FF, NUT_THICKNESS, NUT_INNER_DIA, NUT_GROOVE_DIA
    global KIT_SHORT_LENGTH, KIT_SHORT_COUNT, KIT_LONG_LENGTH, KIT_LONG_COUNT, KIT_NUT_COUNT

    yaml_path = os.path.join(get_part_dir(PART_NAME), "params.yaml")

    if not os.path.exists(yaml_path):
        print("params.yaml no encontrado. Usando constantes por defecto.")
        return

    try:
        # Intentamos usar PyYAML si está instalado
        import yaml
        with open(yaml_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except Exception:
        # Fallback a un parser básico manual para evitar problemas de dependencias en FreeCAD
        data = {}
        section = None
        try:
            with open(yaml_path, "r", encoding="utf-8") as f:
                for line in f:
                    line_clean = line.split("#")[0].strip()
                    if not line_clean:
                        continue
                    indent = len(line) - len(line.lstrip())
                    if ":" in line_clean:
                        k, v = line_clean.split(":", 1)
                        k = k.strip()
                        v = v.strip()
                        if not v:
                            section = k
                            data[section] = {}
                        else:
                            # Parsear valor
                            try:
                                val = float(v) if "." in v else int(v)
                            except ValueError:
                                val = v.strip('"\'')
                            if indent > 0 and section:
                                data[section][k] = val
                            else:
                                data[k] = val
        except Exception as e:
            print(f"Error al parsear params.yaml manualmente: {e}")
            return

    # Asignar valores cargados
    if "part_name" in data: PART_NAME = data["part_name"]
    if "material" in data: MATERIAL = data["material"]
    if "nozzle_mm" in data: NOZZLE_MM = data["nozzle_mm"]
    if "layer_height_mm" in data: LAYER_HEIGHT_MM = data["layer_height_mm"]
    if "export_step" in data: EXPORT_STEP = bool(data["export_step"])
    if "export_stl" in data: EXPORT_STL = bool(data["export_stl"])

    if "bolt" in data:
        b = data["bolt"]
        if "outer_diameter_mm" in b: BOLT_OUTER_DIA = b["outer_diameter_mm"]
        if "core_diameter_mm" in b: BOLT_CORE_DIA = b["core_diameter_mm"]
        if "thread_pitch_mm" in b: THREAD_PITCH = b["thread_pitch_mm"]
        if "thread_flat_tip_mm" in b: THREAD_FLAT_TIP = b["thread_flat_tip_mm"]
        if "head_width_ff_mm" in b: HEAD_WIDTH_FF = b["head_width_ff_mm"]
        if "head_height_mm" in b: HEAD_HEIGHT = b["head_height_mm"]
        if "neck_chamfer_mm" in b: NECK_CHAMFER = b["neck_chamfer_mm"]

    if "nut" in data:
        n = data["nut"]
        if "width_ff_mm" in n: NUT_WIDTH_FF = n["width_ff_mm"]
        if "thickness_mm" in n: NUT_THICKNESS = n["thickness_mm"]
        if "inner_diameter_mm" in n: NUT_INNER_DIA = n["inner_diameter_mm"]
        if "groove_diameter_mm" in n: NUT_GROOVE_DIA = n["groove_diameter_mm"]

    if "kit" in data:
        k = data["kit"]
        if "short_length_mm" in k: KIT_SHORT_LENGTH = k["short_length_mm"]
        if "short_count" in k: KIT_SHORT_COUNT = k["short_count"]
        if "long_length_mm" in k: KIT_LONG_LENGTH = k["long_length_mm"]
        if "long_count" in k: KIT_LONG_COUNT = k["long_count"]
        if "nut_count" in k: KIT_NUT_COUNT = k["nut_count"]

    print("Parámetros cargados correctamente.")


def validate_parameters():
    """Valida que los parámetros geométricos y de impresión sean físicamente correctos."""
    if BOLT_OUTER_DIA <= BOLT_CORE_DIA:
        raise ValueError("El diámetro exterior del tornillo debe ser mayor que el diámetro de núcleo.")
    if THREAD_PITCH <= 0 or THREAD_FLAT_TIP <= 0:
        raise ValueError("El paso de rosca y el extremo plano deben ser mayores que cero.")
    if THREAD_FLAT_TIP >= THREAD_PITCH:
        raise ValueError("El extremo plano del filete no puede ser mayor o igual al paso de rosca.")
    if HEAD_WIDTH_FF <= BOLT_OUTER_DIA:
        raise ValueError("La cabeza del tornillo debe ser más ancha que el vástago roscado.")
    if NUT_WIDTH_FF <= NUT_INNER_DIA:
        raise ValueError("La tuerca debe ser más ancha que su agujero interior.")
    if NUT_GROOVE_DIA <= NUT_INNER_DIA:
        raise ValueError("El fondo de rosca de la tuerca debe ser mayor que el diámetro interior.")
    if max(KIT_SHORT_LENGTH, KIT_LONG_LENGTH) > MAX_PRINTER_SIZE:
        raise ValueError("La longitud del tornillo excede el tamaño máximo de la cama de la impresora.")


# ==========================================
# 3. GEOMETRY BUILDERS
# ==========================================
def build_hexagon(width_ff, thickness):
    """Genera un prisma hexagonal centrado en XY."""
    hex_pts = []
    r_hex = width_ff / math.sqrt(3.0)  # Radio de círculo circunscrito
    for i in range(6):
        angle = math.radians(i * 60.0)
        hex_pts.append(App.Vector(r_hex * math.cos(angle), r_hex * math.sin(angle), 0.0))
    hex_pts.append(hex_pts[0])
    hex_wire = Part.Wire(Part.makePolygon(hex_pts))
    hex_face = Part.Face(hex_wire)
    hex_block = hex_face.extrude(App.Vector(0, 0, thickness))
    return hex_block


def build_bolt(length):
    """Genera un tornillo M3 paramétrico roscado."""
    r_core = BOLT_CORE_DIA / 2.0
    r_outer = BOLT_OUTER_DIA / 2.0
    h_thread = r_outer - r_core
    
    # 1. Cabeza hexagonal (situada de Z = -HEAD_HEIGHT a Z = 0)
    head = build_hexagon(HEAD_WIDTH_FF, HEAD_HEIGHT)
    head.translate(App.Vector(0, 0, -HEAD_HEIGHT))
    
    # 2. Vástago cilíndrico (Z = 0 a Z = length)
    shaft = Part.makeCylinder(r_core, length)
    
    # 3. Rosca helicoidal
    # Ancho del perfil trapezoidal
    w_base = 0.7 * THREAD_PITCH
    w_crest = THREAD_FLAT_TIP
    
    # Helix
    helix = Part.makeHelix(THREAD_PITCH, length - 1.0, r_core)
    
    # Perfil de rosca en plano XZ (iniciando a r_core - 0.1 para solape con vástago)
    p1 = App.Vector(r_core - 0.1, 0, -w_base / 2.0)
    p2 = App.Vector(r_core - 0.1, 0, w_base / 2.0)
    p3 = App.Vector(r_core + h_thread, 0, w_crest / 2.0)
    p4 = App.Vector(r_core + h_thread, 0, -w_crest / 2.0)
    profile = Part.makePolygon([p1, p2, p3, p4, p1])
    profile_wire = Part.Wire(profile)
    
    # Barrido helicoidal (makePipeShell crea el sólido cerrado si makeSolid=True)
    thread = helix.makePipeShell([profile_wire], True, True)
    
    # 4. Chaflán de transición/refuerzo en el cuello (unión cabeza-eje)
    neck = Part.makeCone(r_core + NECK_CHAMFER, r_core, NECK_CHAMFER)
    
    # Fusionar vástago, rosca, cuello y cabeza
    bolt = shaft.fuse(thread).fuse(neck).fuse(head)
    
    # 5. Chaflán del extremo del tornillo (subtractor cónico para facilitar entrada)
    # Creamos un cilindro hueco con inclinación interna de 45°
    chamfer_len = 0.5
    outer_tool = Part.makeCylinder(r_outer + 1.0, chamfer_len + 0.5)
    cone_tool = Part.makeCone(r_outer - chamfer_len, r_outer + 1.0, chamfer_len + 0.5)
    tool = outer_tool.cut(cone_tool)
    tool.translate(App.Vector(0, 0, length - chamfer_len))
    
    # Cortar el extremo para obtener el chaflán
    bolt = bolt.cut(tool)
    
    return bolt


def build_nut():
    """Genera una tuerca hexagonal M3 con rosca interior paramétrica."""
    r_nut_core = NUT_INNER_DIA / 2.0
    r_nut_groove = NUT_GROOVE_DIA / 2.0
    h_thread_n = r_nut_groove - r_nut_core
    
    # 1. Bloque hexagonal base (Z = 0 a Z = NUT_THICKNESS)
    nut_block = build_hexagon(NUT_WIDTH_FF, NUT_THICKNESS)
    
    # 2. Cortador de rosca helicoidal interna
    w_base_n = 0.7 * THREAD_PITCH + 0.05    # Ligeramente más ancho para holgura
    w_crest_n = THREAD_FLAT_TIP + 0.05
    
    # Hélice del cortador (se extiende en Z más allá de la tuerca para un corte limpio)
    cut_height = NUT_THICKNESS + 1.0
    helix_n = Part.makeHelix(THREAD_PITCH, cut_height, r_nut_core)
    helix_n.translate(App.Vector(0, 0, -0.5))
    
    # Perfil del cortador (trapezoide apuntando hacia afuera)
    pn1 = App.Vector(r_nut_core - 0.1, 0, -w_base_n / 2.0)
    pn2 = App.Vector(r_nut_core - 0.1, 0, w_base_n / 2.0)
    pn3 = App.Vector(r_nut_groove, 0, w_crest_n / 2.0)
    pn4 = App.Vector(r_nut_groove, 0, -w_crest_n / 2.0)
    profile_n = Part.makePolygon([pn1, pn2, pn3, pn4, pn1])
    profile_n_wire = Part.Wire(profile_n)
    
    # Barrido helicoidal del cortador
    thread_cutter = helix_n.makePipeShell([profile_n_wire], True, True)
    
    # Cilindro del agujero central
    hole_cylinder = Part.makeCylinder(r_nut_core, cut_height)
    hole_cylinder.translate(App.Vector(0, 0, -0.5))
    
    # Combinar el agujero central y las ranuras de la rosca en una herramienta de corte única
    cutter = hole_cylinder.fuse(thread_cutter)
    
    # 3. Chaflanes de entrada superior e inferior (conos de 0.3mm para guiar el tornillo)
    chamfer_h = 0.3
    bottom_chamfer = Part.makeCone(r_nut_core + chamfer_h, r_nut_core, chamfer_h)
    bottom_chamfer.translate(App.Vector(0, 0, -0.01))
    
    top_chamfer = Part.makeCone(r_nut_core, r_nut_core + chamfer_h, chamfer_h)
    top_chamfer.translate(App.Vector(0, 0, NUT_THICKNESS - chamfer_h + 0.01))
    
    # Añadir los chaflanes a la herramienta cortadora
    cutter = cutter.fuse(bottom_chamfer).fuse(top_chamfer)
    
    # 4. Restar la herramienta de corte del bloque hexagonal
    nut = nut_block.cut(cutter)
    
    return nut


def build_kit(bolt_short, bolt_long, nut):
    """Agrupa las cantidades indicadas en params.yaml en un Compound de impresión."""
    shapes = []
    spacing_x = 12.0
    spacing_y = 12.0
    
    # Fila 0: Tornillos Cortos (8mm)
    for col in range(KIT_SHORT_COUNT):
        x = col * spacing_x
        y = 0.0
        # Los tornillos se imprimen de pie (cabeza en la cama)
        b_clone = bolt_short.copy()
        # La cabeza está de Z=-2 a Z=0, los subimos a Z=0 para apoyar en la cama
        b_clone.translate(App.Vector(x, y, HEAD_HEIGHT))
        shapes.append(b_clone)
        
    # Fila 1: Tornillos Largos (12mm)
    for col in range(KIT_LONG_COUNT):
        x = col * spacing_x
        y = spacing_y
        b_clone = bolt_long.copy()
        b_clone.translate(App.Vector(x, y, HEAD_HEIGHT))
        shapes.append(b_clone)
        
    # Fila 2 y 3: Tuercas (12 tuercas, 6 por fila)
    nuts_placed = 0
    for row in range(2):
        for col in range(6):
            if nuts_placed >= KIT_NUT_COUNT:
                break
            x = col * spacing_x
            y = (2 + row) * spacing_y
            n_clone = nut.copy()
            n_clone.translate(App.Vector(x, y, 0.0))
            shapes.append(n_clone)
            nuts_placed += 1
            
    # Crear un compuesto único
    kit = Part.Compound(shapes)
    return kit


# ==========================================
# 4. MAIN ENTRY POINT
# ==========================================
def main():
    # 1. Cargar y validar parámetros
    load_parameters()
    validate_parameters()

    # 2. Generar las geometrías individuales
    print("Generando tornillo corto de 8mm...")
    bolt_short = build_bolt(KIT_SHORT_LENGTH)

    print("Generando tornillo largo de 12mm...")
    bolt_long = build_bolt(KIT_LONG_LENGTH)

    print("Generando tuerca M3...")
    nut = build_nut()

    print("Generando placa de impresión completa (Kit)...")
    kit = build_kit(bolt_short, bolt_long, nut)

    shapes = {
        "tornillo_m3_8mm": bolt_short,
        "tornillo_m3_12mm": bolt_long,
        "tuerca_m3": nut,
        "kit_tornillos_tuercas_bandeja": kit,
    }

    # 3. Documento, validación de sólidos y exportación
    publish_part(PART_NAME, shapes, export_step=EXPORT_STEP, export_stl=EXPORT_STL)

    print("¡Proceso finalizado! Los tornillos y tuercas han sido generados y exportados.")


if __name__ in ("__main__", os.path.splitext(os.path.basename(__file__))[0]):
    main()
