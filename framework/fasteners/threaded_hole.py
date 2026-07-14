import FreeCAD as App
import Part
from framework.geometry.helix import make_helix
from framework.geometry.thread import make_thread_profile, make_thread_shape
from framework.fasteners.bolt import get_defaults

def make_threaded_hole(diameter, pitch=None, depth=20.0, clearance=0.15):
    """Generates a tool body (cutter) to subtract from parts to create a threaded hole.
    
    Args:
        diameter (float): Nominal thread diameter in mm.
        pitch (float, optional): Thread pitch in mm. If None, default is used.
        depth (float): Depth of the hole in mm.
        clearance (float): Radial clearance for the internal thread.
        
    Returns:
        Part.Shape: The cutter tool shape to subtract from other shapes.
    """
    if diameter <= 0 or depth <= 0:
        raise ValueError("Diameter and depth must be positive.")
        
    defaults = get_defaults(diameter)
    p = pitch if pitch is not None else defaults["pitch"]
    
    h_thread = 0.433 * p
    
    # Internal thread parameters
    r_nut_core = (diameter / 2.0) - h_thread + clearance
    r_nut_groove = (diameter / 2.0) + clearance
    
    # Helix and profile for the cutter (extend slightly above entry for a clean start)
    cut_depth = depth + 1.0
    helix = make_helix(p, cut_depth, r_nut_core)
    helix.translate(App.Vector(0, 0, -0.5))
    
    extra_axial = 0.05
    flat_tip = 0.2 * p
    profile_wire = make_thread_profile(r_nut_core, r_nut_groove, p, flat_tip, is_internal=True, extra_axial=extra_axial)
    thread_cutter = make_thread_shape(helix, profile_wire)
    
    # Main cylinder for core passage
    hole_cylinder = Part.makeCylinder(r_nut_core, cut_depth)
    hole_cylinder.translate(App.Vector(0, 0, -0.5))
    
    cutter = hole_cylinder.fuse(thread_cutter)
    
    # Entry chamfer
    chamfer_h = max(0.3, 0.05 * diameter)
    bottom_cone = Part.makeCone(r_nut_core + chamfer_h, r_nut_core, chamfer_h)
    bottom_cone.translate(App.Vector(0, 0, -0.01))
    
    cutter = cutter.fuse(bottom_cone)
    return cutter
