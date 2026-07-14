import math
import FreeCAD as App
import Part

def build_hexagon(width_ff, thickness):
    """Generates a hexagonal prism centered on the XY plane.
    
    Args:
        width_ff (float): Width across flats (FF) in mm.
        thickness (float): Thickness of the hexagonal block in mm.
        
    Returns:
        Part.Shape: The hexagonal prism solid.
    """
    hex_pts = []
    r_hex = width_ff / math.sqrt(3.0)  # Radius of circumscribed circle
    for i in range(6):
        angle = math.radians(i * 60.0)
        hex_pts.append(App.Vector(r_hex * math.cos(angle), r_hex * math.sin(angle), 0.0))
    hex_pts.append(hex_pts[0])
    hex_wire = Part.Wire(Part.makePolygon(hex_pts))
    hex_face = Part.Face(hex_wire)
    hex_block = hex_face.extrude(App.Vector(0, 0, thickness))
    return hex_block
