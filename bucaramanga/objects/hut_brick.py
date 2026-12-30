"""Brick equipment hut of the antennas, 3.4 x 3.0 m, with a white cabinet beside it (Street View of March 2023; the hidden sides are supposed plain). +y looks to the road."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("hut_brick", PROTOTYPE + "hut_brick")
    m.box(-1.7, 1.7, -1.5, 1.5, -.6, 2.55, "brick", "concrete_old")
    m.box(-1.85, 1.85, -1.65, 1.65, 2.55, 2.70, "concrete", "concrete")
    m.box(.2, 1.1, 1.5, 1.53, .02, 2.05, "sheet_back")
    m.box(-2.7, -1.8, .2, 1.4, -.4, 1.85, "tin_white", "tin_white")
    m.done()
