"""FreeCAD macro to test and verify the fasteners library.

Generates:
1. An M10 bolt (printed)
2. An M10 nut (printed)
3. A test block with a threaded hole, captive nut pocket, and heat-set insert hole.
"""

import os
import sys
import FreeCAD as App
import Part

# 1. Make framework/ importable when the macro runs directly inside the GUI
try:
    _REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if _REPO_ROOT not in sys.path:
        sys.path.insert(0, _REPO_ROOT)
except NameError:
    pass  # No __file__ (e.g. via RPC): repo root must come from PYTHONPATH

from framework import (
    make_printed_bolt,
    make_printed_nut,
    make_threaded_hole,
    make_captive_nut_slot,
    make_heatset_insert_hole,
)
from framework.export import publish_part, get_part_dir


# ==========================================
# 2. PARAMETERS & CONFIGURATION
# ==========================================
PART_NAME = "test_fasteners"
EXPORT_STEP = True
EXPORT_STL = True

# Default fallback geometry values
BOLT_DIA = 10.0
BOLT_PITCH = 2.0
BOLT_LEN = 25.0
BOLT_CLEARANCE = 0.10

NUT_DIA = 10.0
NUT_PITCH = 2.0
NUT_THICKNESS = 8.0
NUT_CLEARANCE = 0.15

HOLE_DIA = 10.0
HOLE_PITCH = 2.0
HOLE_DEPTH = 15.0
HOLE_CLEARANCE = 0.15

CAPTIVE_SIZE = "M5"
CAPTIVE_CLEARANCE = 0.20
CAPTIVE_ORIENTATION = "radial"
CAPTIVE_SHAPE = "hex"

HEATSET_TYPE = "M3"
HEATSET_TOLERANCE = 0.15


def load_parameters():
    """Reads params.yaml manually or via PyYAML."""
    global BOLT_DIA, BOLT_PITCH, BOLT_LEN, BOLT_CLEARANCE
    global NUT_DIA, NUT_PITCH, NUT_THICKNESS, NUT_CLEARANCE
    global HOLE_DIA, HOLE_PITCH, HOLE_DEPTH, HOLE_CLEARANCE
    global CAPTIVE_SIZE, CAPTIVE_CLEARANCE, CAPTIVE_ORIENTATION, CAPTIVE_SHAPE
    global HEATSET_TYPE, HEATSET_TOLERANCE, EXPORT_STEP, EXPORT_STL

    yaml_path = os.path.join(get_part_dir(PART_NAME), "params.yaml")
    if not os.path.exists(yaml_path):
        print("params.yaml not found. Using script defaults.")
        return

    data = {}
    try:
        import yaml
        with open(yaml_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except Exception:
        # Simple manual fallback parser
        try:
            with open(yaml_path, "r", encoding="utf-8") as f:
                section = None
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
                            try:
                                val = float(v) if "." in v else int(v)
                            except ValueError:
                                if v.lower() in ("true", "false"):
                                    val = v.lower() == "true"
                                else:
                                    val = v.strip('"\'')
                            if indent > 0 and section:
                                data[section][k] = val
                            else:
                                data[k] = val
        except Exception as e:
            print(f"Error parsing params.yaml: {e}")
            return

    # Assign values
    if "export_step" in data: EXPORT_STEP = bool(data["export_step"])
    if "export_stl" in data: EXPORT_STL = bool(data["export_stl"])
    
    if "bolt" in data:
        b = data["bolt"]
        if "diameter_mm" in b: BOLT_DIA = b["diameter_mm"]
        if "pitch_mm" in b: BOLT_PITCH = b["pitch_mm"]
        if "length_mm" in b: BOLT_LEN = b["length_mm"]
        if "clearance_mm" in b: BOLT_CLEARANCE = b["clearance_mm"]
        
    if "nut" in data:
        n = data["nut"]
        if "diameter_mm" in n: NUT_DIA = n["diameter_mm"]
        if "pitch_mm" in n: NUT_PITCH = n["pitch_mm"]
        if "thickness_mm" in n: NUT_THICKNESS = n["thickness_mm"]
        if "clearance_mm" in n: NUT_CLEARANCE = n["clearance_mm"]
        
    if "threaded_hole" in data:
        th = data["threaded_hole"]
        if "diameter_mm" in th: HOLE_DIA = th["diameter_mm"]
        if "pitch_mm" in th: HOLE_PITCH = th["pitch_mm"]
        if "depth_mm" in th: HOLE_DEPTH = th["depth_mm"]
        if "clearance_mm" in th: HOLE_CLEARANCE = th["clearance_mm"]
        
    if "captive_nut" in data:
        cn = data["captive_nut"]
        if "size" in cn: CAPTIVE_SIZE = cn["size"]
        if "clearance_mm" in cn: CAPTIVE_CLEARANCE = cn["clearance_mm"]
        if "orientation" in cn: CAPTIVE_ORIENTATION = cn["orientation"]
        if "pocket_shape" in cn: CAPTIVE_SHAPE = cn["pocket_shape"]
        
    if "heatset_insert" in data:
        hs = data["heatset_insert"]
        if "type" in hs: HEATSET_TYPE = hs["type"]
        if "tolerance_mm" in hs: HEATSET_TOLERANCE = hs["tolerance_mm"]


# ==========================================
# 3. GEOMETRY GENERATION
# ==========================================
def build_test_block():
    """Generates the test block containing a threaded hole, captive nut, and heatset insert."""
    # 1. Base solid block (X = 45mm, Y = 30mm, Z = 20mm)
    block = Part.makeBox(45.0, 30.0, 20.0)
    
    # 2. Threaded hole tool
    # Placed at X=12, Y=8, Z=20 (cuts downward)
    th_tool = make_threaded_hole(HOLE_DIA, pitch=HOLE_PITCH, depth=HOLE_DEPTH, clearance=HOLE_CLEARANCE)
    th_tool.translate(App.Vector(12.0, 8.0, 20.0))
    
    # 3. Heat-set insert tool
    # Placed at X=12, Y=22, Z=20 (cuts downward)
    hs_tool = make_heatset_insert_hole(HEATSET_TYPE, tolerance=HEATSET_TOLERANCE)
    hs_tool.translate(App.Vector(12.0, 22.0, 20.0))
    
    # 4. Captive nut tool
    # Placed at X=30, Y=15, Z=10
    # Radial slot points along +X, breaking out at the right wall (X = 45)
    cn_tool = make_captive_nut_slot(
        nut_size=CAPTIVE_SIZE,
        clearance=CAPTIVE_CLEARANCE,
        orientation=CAPTIVE_ORIENTATION,
        pocket_shape=CAPTIVE_SHAPE,
        bolt_length=20.0
    )
    cn_tool.translate(App.Vector(30.0, 15.0, 10.0))
    
    # 5. Perform the cuts
    final_block = block.cut(th_tool).cut(hs_tool).cut(cn_tool)
    return final_block


def main():
    # Load settings
    load_parameters()

    print("Generating bolt...")
    bolt = make_printed_bolt(
        diameter=BOLT_DIA,
        pitch=BOLT_PITCH,
        length=BOLT_LEN,
        head="hex",
        clearance=BOLT_CLEARANCE
    )
    
    print("Generating nut...")
    nut = make_printed_nut(
        diameter=NUT_DIA,
        pitch=NUT_PITCH,
        thickness=NUT_THICKNESS,
        clearance=NUT_CLEARANCE
    )
    
    print("Generating test block...")
    block = build_test_block()

    shapes = {
        f"{PART_NAME}_bolt": bolt,
        f"{PART_NAME}_nut": nut,
        f"{PART_NAME}_block": block,
    }
    offsets = {
        f"{PART_NAME}_nut": App.Vector(25.0, 0.0, 0.0),
        f"{PART_NAME}_block": App.Vector(50.0, -15.0, 0.0),
    }

    # Document, solid validation (raises on invalid shapes) and export
    publish_part(PART_NAME, shapes, offsets=offsets,
                 export_step=EXPORT_STEP, export_stl=EXPORT_STL)

    print("All shapes generated, validated and exported successfully.")


if __name__ in ("__main__", os.path.splitext(os.path.basename(__file__))[0]):
    main()
