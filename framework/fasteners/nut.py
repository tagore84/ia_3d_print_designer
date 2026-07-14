import FreeCAD as App
import Part
from framework.geometry.helix import make_helix
from framework.geometry.thread import make_thread_profile, make_thread_shape
from framework.geometry.shapes import build_hexagon
from framework.fasteners.bolt import get_defaults

def make_printed_nut(diameter, pitch=None, thickness=None, clearance=0.15):
    """Generates a parametric 3D-printable hexagonal nut.
    
    Args:
        diameter (float): Nominal thread diameter in mm.
        pitch (float, optional): Thread pitch in mm. If None, default is used.
        thickness (float, optional): Nut thickness in mm. If None, default is used.
        clearance (float): Radial clearance for the internal thread.
        
    Returns:
        Part.Shape: The nut solid shape.
    """
    if diameter <= 0:
        raise ValueError("Diameter must be positive.")
        
    defaults = get_defaults(diameter)
    p = pitch if pitch is not None else defaults["pitch"]
    t = thickness if thickness is not None else defaults["nut_t"]
    ff = defaults["nut_ff"]
    
    h_thread = 0.433 * p
    
    # 1. Base hex block
    nut_block = build_hexagon(ff, t)
    
    # 2. Internal thread cutter
    # For internal threads, we add radial clearance to both core and groove
    r_nut_core = (diameter / 2.0) - h_thread + clearance
    r_nut_groove = (diameter / 2.0) + clearance
    
    # Cutter needs to extend slightly above and below the nut to clean up edges
    cut_h = t + 1.0
    helix = make_helix(p, cut_h, r_nut_core)
    helix.translate(App.Vector(0, 0, -0.5))
    
    # We widen the cutter slightly (extra_axial = 0.05) to provide axial clearance
    extra_axial = 0.05
    flat_tip = 0.2 * p
    profile_wire = make_thread_profile(r_nut_core, r_nut_groove, p, flat_tip, is_internal=True, extra_axial=extra_axial)
    thread_cutter = make_thread_shape(helix, profile_wire)
    
    # Cylinder for the central passage hole
    hole_cylinder = Part.makeCylinder(r_nut_core, cut_h)
    hole_cylinder.translate(App.Vector(0, 0, -0.5))
    
    cutter = hole_cylinder.fuse(thread_cutter)
    
    # 3. Add top and bottom entry chamfers
    # This prevents the first layer elephant's foot from blocking the bolt, and guides entry
    chamfer_h = max(0.3, 0.05 * diameter)
    bottom_cone = Part.makeCone(r_nut_core + chamfer_h, r_nut_core, chamfer_h)
    bottom_cone.translate(App.Vector(0, 0, -0.01))
    
    top_cone = Part.makeCone(r_nut_core, r_nut_core + chamfer_h, chamfer_h)
    top_cone.translate(App.Vector(0, 0, t - chamfer_h + 0.01))
    
    cutter = cutter.fuse(bottom_cone).fuse(top_cone)
    
    # Cut the nut block with the assembled cutter tool
    nut = nut_block.cut(cutter)
    return nut
