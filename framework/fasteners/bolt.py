import math
import FreeCAD as App
import Part
from framework.geometry.helix import make_helix
from framework.geometry.thread import make_thread_profile, make_thread_shape
from framework.geometry.shapes import build_hexagon

# Default FDM-optimized parameters for standard metric sizes
FASTENER_DEFAULTS = {
    3:  {"pitch": 0.8,  "hex_ff": 5.5,  "head_h": 2.0, "nut_ff": 5.5,  "nut_t": 2.4},
    4:  {"pitch": 1.0,  "hex_ff": 7.0,  "head_h": 2.8, "nut_ff": 7.0,  "nut_t": 3.2},
    5:  {"pitch": 1.25, "hex_ff": 8.0,  "head_h": 3.5, "nut_ff": 8.0,  "nut_t": 4.7},
    6:  {"pitch": 1.5,  "hex_ff": 10.0, "head_h": 4.0, "nut_ff": 10.0, "nut_t": 5.2},
    8:  {"pitch": 1.75, "hex_ff": 13.0, "head_h": 5.3, "nut_ff": 13.0, "nut_t": 6.8},
    10: {"pitch": 2.0,  "hex_ff": 16.0, "head_h": 6.4, "nut_ff": 16.0, "nut_t": 8.4},
    12: {"pitch": 2.25, "hex_ff": 18.0, "head_h": 7.5, "nut_ff": 18.0, "nut_t": 10.8},
}

def get_defaults(diameter):
    """Retrieves standard or estimated dimensions for a given diameter.
    
    If diameter matches a standard size (3, 4, 5, 6, 8, 10, 12), uses the table.
    Otherwise, estimates them via linear scaling relations.
    """
    d_int = int(round(diameter))
    if d_int in FASTENER_DEFAULTS:
        return FASTENER_DEFAULTS[d_int].copy()
    
    # Linear estimation fallbacks for custom/arbitrary diameters
    return {
        "pitch": max(0.5, round(0.15 * diameter + 0.4, 2)),
        "hex_ff": round(1.6 * diameter, 1),
        "head_h": round(0.7 * diameter, 1),
        "nut_ff": round(1.6 * diameter, 1),
        "nut_t": round(0.8 * diameter, 1)
    }

def make_printed_bolt(diameter, pitch=None, length=30.0, head="hex", clearance=0.10):
    """Generates a parametric 3D-printable bolt.
    
    Args:
        diameter (float): Nominal outer diameter in mm.
        pitch (float, optional): Thread pitch in mm. If None, uses default.
        length (float): Length of the threaded shaft in mm.
        head (str): Head type ("hex", "cap", "button", or "none").
        clearance (float): Radial clearance (reduces outer diameter of thread to fit).
        
    Returns:
        Part.Shape: The bolt solid shape.
    """
    if diameter <= 0 or length <= 0:
        raise ValueError("Diameter and length must be positive numbers.")
        
    defaults = get_defaults(diameter)
    p = pitch if pitch is not None else defaults["pitch"]
    
    # Calculate thread parameters
    h_thread = 0.433 * p
    r_outer = (diameter / 2.0) - clearance
    r_core = r_outer - h_thread
    
    if r_core <= 0:
        raise ValueError("Clearance or pitch is too large, resulting in non-positive core radius.")
        
    # 1. Threaded shaft cylinder
    shaft = Part.makeCylinder(r_core, length)
    
    # 2. Helical thread
    # We stop the thread slightly short of the ends for cleaner printing and starts
    thread_len = length - 1.0
    if thread_len > p:
        helix = make_helix(p, thread_len, r_core)
        helix.translate(App.Vector(0, 0, 0.5))  # Offset slightly
        
        flat_tip = 0.2 * p
        profile_wire = make_thread_profile(r_core, r_outer, p, flat_tip, is_internal=False)
        thread = make_thread_shape(helix, profile_wire)
        
        bolt_shaft = shaft.fuse(thread)
    else:
        bolt_shaft = shaft
        
    # 3. Add head
    head_shape = None
    head_h = defaults["head_h"]
    
    if head == "hex":
        ff = defaults["hex_ff"]
        head_shape = build_hexagon(ff, head_h)
        head_shape.translate(App.Vector(0, 0, -head_h))
    elif head == "cap":
        # Socket Head Cap Screw
        cap_dia = 1.5 * diameter
        cap_h = diameter
        head_shape = Part.makeCylinder(cap_dia / 2.0, cap_h)
        head_shape.translate(App.Vector(0, 0, -cap_h))
        # Internal hex socket
        socket_ff = 0.6 * diameter
        socket_depth = 0.6 * cap_h
        socket = build_hexagon(socket_ff, socket_depth + 1.0)
        socket.translate(App.Vector(0, 0, -cap_h - 0.5))
        head_shape = head_shape.cut(socket)
    elif head == "button":
        # Button head
        btn_dia = 1.8 * diameter
        btn_h = 0.5 * diameter
        sphere = Part.makeSphere(btn_dia / 2.0)
        sphere.translate(App.Vector(0, 0, -btn_dia / 2.0 + btn_h))
        cut_box = Part.makeBox(btn_dia * 2.0, btn_dia * 2.0, btn_dia)
        cut_box.translate(App.Vector(-btn_dia, -btn_dia, -btn_dia))
        head_shape = sphere.cut(cut_box)
        # Internal hex socket
        socket_ff = 0.5 * diameter
        socket_depth = 0.6 * btn_h
        socket = build_hexagon(socket_ff, socket_depth + 1.0)
        socket.translate(App.Vector(0, 0, -0.5))
        head_shape = head_shape.cut(socket)
    elif head == "none" or head is None:
        head_shape = None
    else:
        raise ValueError(f"Unknown head type: {head}. Must be 'hex', 'cap', 'button', or 'none'.")
        
    # Assemble head and shaft
    if head_shape:
        # Neck chamfer for stress reduction
        neck_chamfer_r = max(0.2, 0.1 * diameter)
        neck = Part.makeCone(r_core + neck_chamfer_r, r_core, neck_chamfer_r)
        bolt = bolt_shaft.fuse(neck).fuse(head_shape)
    else:
        bolt = bolt_shaft
        
    # 4. Chamfer the tip for easy insertion
    chamfer_len = max(0.3, 0.1 * diameter)
    outer_tool = Part.makeCylinder(r_outer + 1.0, chamfer_len + 0.5)
    cone_tool = Part.makeCone(r_outer - chamfer_len, r_outer + 1.0, chamfer_len + 0.5)
    tool = outer_tool.cut(cone_tool)
    tool.translate(App.Vector(0, 0, length - chamfer_len))
    bolt = bolt.cut(tool)
    
    return bolt
