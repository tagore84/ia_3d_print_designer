import FreeCAD as App
import Part

def make_thread_profile(r_helix, r_tip, pitch, flat_tip, is_internal=False, extra_axial=0.0):
    """Generates a trapezoidal thread profile wire in the XZ plane.
    
    The profile is defined starting at X = r_helix (with a small overlap inside the body) 
    and extending to X = r_tip.
    
    Args:
        r_helix (float): The base radius where the helix starts (X base coordinate).
        r_tip (float): The target tip radius of the thread (X tip coordinate).
        pitch (float): Pitch of the thread.
        flat_tip (float): The width of the flat tip of the thread.
        is_internal (bool): True if this profile is for an internal thread cutter.
        extra_axial (float): Extra width to add (positive) or subtract (negative) to the profile.
        
    Returns:
        Part.Wire: The closed profile wire.
    """
    w_base = 0.7 * pitch + (extra_axial if is_internal else -extra_axial)
    w_crest = flat_tip + (extra_axial if is_internal else -extra_axial)
    
    # Safety constraints to ensure the polygon doesn't self-intersect or become invalid
    w_base = max(0.1, min(w_base, pitch * 0.95))
    w_crest = max(0.05, min(w_crest, w_base * 0.9))
    
    overlap = 0.1  # Overlap into the cylinder to ensure clean union or cut
    
    # We define the profile in XZ plane (Y = 0)
    p1 = App.Vector(r_helix - overlap, 0, -w_base / 2.0)
    p2 = App.Vector(r_helix - overlap, 0, w_base / 2.0)
    p3 = App.Vector(r_tip, 0, w_crest / 2.0)
    p4 = App.Vector(r_tip, 0, -w_crest / 2.0)
    
    polygon = Part.makePolygon([p1, p2, p3, p4, p1])
    return Part.Wire(polygon)

def make_thread_shape(helix, profile_wire):
    """Sweeps the profile wire along the helix path to create a solid thread coil.
    
    Args:
        helix (Part.Wire): The helical sweep path.
        profile_wire (Part.Wire): The profile to sweep.
        
    Returns:
        Part.Shape: The solid thread shape.
    """
    # makePipeShell: shapeList, makeSolid=True, isFrenet=True
    return helix.makePipeShell([profile_wire], True, True)
