import FreeCAD as App
import Part

HEATSET_DEFAULTS = {
    3: {"dia": 4.0, "depth": 5.7, "lead_dia": 4.1, "lead_h": 1.0, "bolt_dia": 3.4},
    4: {"dia": 6.0, "depth": 8.1, "lead_dia": 6.1, "lead_h": 1.2, "bolt_dia": 4.4},
    5: {"dia": 7.0, "depth": 9.5, "lead_dia": 7.1, "lead_h": 1.5, "bolt_dia": 5.4},
    6: {"dia": 8.6, "depth": 12.7, "lead_dia": 8.7, "lead_h": 2.0, "bolt_dia": 6.4},
}

def make_heatset_insert_hole(insert_type="M3", tolerance=0.15, depth=None):
    """Generates a tool body (cutter) to subtract from parts to create a heat-set insert hole.
    
    The top of the entry hole is at Z = 0, and the tool extends downwards into -Z.
    It includes a lead-in counterbore, the main bore, and a bolt exit clearance channel.
    
    Args:
        insert_type (str or float): Nominal bolt size (e.g., "M3", "M5", or 3.0).
        tolerance (float): Tolerance to add to the diameter of the holes (for FDM shrinkage).
        depth (float, optional): Custom insertion depth. If None, default is used.
        
    Returns:
        Part.Shape: The cutter tool shape to subtract from other shapes.
    """
    if isinstance(insert_type, str):
        size_str = insert_type.lower().replace("m", "").strip()
        try:
            d = float(size_str)
        except ValueError:
            raise ValueError(f"Invalid insert_type format: {insert_type}. Use formats like 'M3' or numeric values.")
    else:
        d = float(insert_type)
        
    d_int = int(round(d))
    if d_int in HEATSET_DEFAULTS:
        spec = HEATSET_DEFAULTS[d_int].copy()
    else:
        # Fallback linear estimator
        spec = {
            "dia": d + 1.0,
            "depth": 1.5 * d + 1.2,
            "lead_dia": d + 1.1,
            "lead_h": max(0.8, 0.3 * d),
            "bolt_dia": d + 0.4
        }
        
    # Override depth if custom is specified
    hole_depth = depth if depth is not None else spec["depth"]
    
    lead_dia = spec["lead_dia"] + tolerance
    body_dia = spec["dia"] + tolerance
    bolt_dia = spec["bolt_dia"] + tolerance
    
    lead_h = spec["lead_h"]
    
    # 1. Lead-in counterbore cylinder (Z = -lead_h to Z = 0)
    lead_r = lead_dia / 2.0
    lead_cyl = Part.makeCylinder(lead_r, lead_h)
    lead_cyl.translate(App.Vector(0, 0, -lead_h))
    
    # 2. Main insert bore cylinder (Z = -(lead_h + hole_depth) to Z = -lead_h)
    body_r = body_dia / 2.0
    body_cyl = Part.makeCylinder(body_r, hole_depth)
    body_cyl.translate(App.Vector(0, 0, -(lead_h + hole_depth)))
    
    # 3. Bolt exit clearance hole (Z = -(lead_h + hole_depth + 15.0) to Z = -(lead_h + hole_depth))
    # 15 mm of clearance depth is standard for screw tips
    bolt_clearance_depth = 15.0
    bolt_r = bolt_dia / 2.0
    bolt_cyl = Part.makeCylinder(bolt_r, bolt_clearance_depth)
    bolt_cyl.translate(App.Vector(0, 0, -(lead_h + hole_depth + bolt_clearance_depth)))
    
    # Fuse them all
    cutter = lead_cyl.fuse(body_cyl).fuse(bolt_cyl)
    return cutter
