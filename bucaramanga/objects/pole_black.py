"""Black square pole without a flag beside the obelisk, 7.4 m (Street View of August 2023: three of them, 6 to 8 m)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("pole_black", PROTOTYPE + "pole_black")
    m.box(-.055, .055, -.055, .055, -.5, 7.3, "ink_black", "ink_black")
    m.hexa([(-.055, -.055, 7.3), (.055, -.055, 7.3), (.055, .055, 7.3), (-.055, .055, 7.3)], [(-.008, -.008, 7.44), (.008, -.008, 7.44), (.008, .008, 7.44), (-.008, .008, 7.44)], "ink_black")
    m.done()
