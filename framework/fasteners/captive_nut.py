import FreeCAD as App
import Part
from framework.geometry.shapes import build_hexagon
from framework.fasteners.bolt import get_defaults

def make_captive_nut_slot(nut_size="M5", clearance=0.20, orientation="axial", pocket_shape="hex", bolt_length=20.0):
    """Generates a tool body (cutter) to subtract from parts to create a captive nut pocket.
    
    The resulting tool is centered at (0, 0, 0) with the bolt passage hole extending along the Z-axis.
    If orientation is "radial", a side channel is extruded along the +X axis to allow sliding the nut.
    
    Args:
        nut_size (str or float): Nominal bolt/nut size (e.g. "M3", "M5", or 5.0).
        clearance (float): Dimensional tolerance to add to the pocket.
        orientation (str): "axial" (nut inserted from top/bottom) or "radial" (nut inserted from the side).
        pocket_shape (str): "hex" (hexagonal pocket) or "square" (square pocket).
        bolt_length (float): Length of the bolt clearance cylinder on either side of the pocket.
        
    Returns:
        Part.Shape: The cutter tool shape to subtract from other shapes.
    """
    # Parse nut size to float
    if isinstance(nut_size, str):
        size_str = nut_size.lower().replace("m", "").strip()
        try:
            d = float(size_str)
        except ValueError:
            raise ValueError(f"Invalid nut_size format: {nut_size}. Use formats like 'M5' or numeric values.")
    else:
        d = float(nut_size)
        
    defaults = get_defaults(d)
    ff = defaults["nut_ff"]
    t = defaults["nut_t"]
    
    # 1. Calculate pocket dimensions
    pocket_w = ff + clearance
    pocket_h = t + clearance
    
    # 2. Build the nut pocket shape (centered at Z=0)
    if pocket_shape == "hex":
        pocket = build_hexagon(pocket_w, pocket_h)
        pocket.translate(App.Vector(0, 0, -pocket_h / 2.0))
    elif pocket_shape == "square":
        pocket = Part.makeBox(pocket_w, pocket_w, pocket_h)
        pocket.translate(App.Vector(-pocket_w / 2.0, -pocket_w / 2.0, -pocket_h / 2.0))
    else:
        raise ValueError("pocket_shape must be 'hex' or 'square'.")
        
    # 3. Create radial channel if side-entry is needed
    if orientation == "radial":
        # The channel extends from X=0 to X=bolt_length, with width pocket_w and height pocket_h
        channel = Part.makeBox(bolt_length, pocket_w, pocket_h)
        channel.translate(App.Vector(0, -pocket_w / 2.0, -pocket_h / 2.0))
        pocket = pocket.fuse(channel)
    elif orientation != "axial":
        raise ValueError("orientation must be 'axial' or 'radial'.")
        
    # 4. Add bolt clearance cylinder (extends along Z axis in both directions)
    # Standard FDM clearance hole diameter
    bolt_clear_dia = d + max(0.4, 0.05 * d)
    r_clear = bolt_clear_dia / 2.0
    
    bolt_cylinder = Part.makeCylinder(r_clear, bolt_length * 2.0)
    bolt_cylinder.translate(App.Vector(0, 0, -bolt_length))
    
    # Combined cutter
    cutter = pocket.fuse(bolt_cylinder)
    return cutter
