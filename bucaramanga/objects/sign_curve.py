"""Curve marker of the access road: black arrow head on a yellow board .60 x .75 m (Street View of August 2023). +y is the side of the drivers; the arrow points to their left."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("sign_curve", PROTOTYPE + "sign_curve")
    m.tube((0, -.03, -.5), (0, -.03, 1.95), .028, "band_white", 8)
    m.box(-.30, .30, -.004, .008, 1.20, 1.95, "metal_grey")
    q = lambda *p: m.face([(x, .012, z) for x, z in p], "sign_amber")
    q((.30, 1.20), (-.30, 1.20), (-.30, 1.95), (.30, 1.95))
    k = lambda *p: m.face([(x, .016, z) for x, z in p], "ink_black")                                  # seen from +y the local x runs to the left
    k((-.20, 1.88), (.02, 1.88), (.24, 1.575), (.02, 1.575))
    k((.02, 1.575), (.24, 1.575), (.02, 1.27), (-.20, 1.27))
    m.done()
