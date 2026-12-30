"""Brick post with an electricity meter, 1.9 m, in front of the yard of the antennas (Street View of March 2023). +y looks to the road."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("post_meter", PROTOTYPE + "post_meter")
    m.box(-.30, .30, -.24, .24, -.5, 1.85, "brick", "brick")
    m.box(-.36, .36, -.30, .30, 1.85, 1.93, "brick", "concrete_old")
    m.box(-.17, .17, .24, .27, 1.18, 1.68, "light_grey")
    m.box(-.10, .10, .27, .275, 1.42, 1.60, "ink_black")
    m.done()
