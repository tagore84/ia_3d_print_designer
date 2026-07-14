import FreeCAD as App
import Part

def make_helix(pitch, height, radius, hand=1):
    """Creates a Part.Helix wire.
    
    Args:
        pitch (float): Pitch of the helix in mm.
        height (float): Height of the helix in mm.
        radius (float): Radius of the helix in mm.
        hand (int): 1 for right-handed, -1 for left-handed.
        
    Returns:
        Part.Wire: The helix wire path.
    """
    helix = Part.makeHelix(pitch, height, radius)
    if hand == -1:
        # Mirror along the Y-axis to make it left-handed
        helix.mirror(App.Vector(0, 0, 0), App.Vector(0, 1, 0))
    return helix
