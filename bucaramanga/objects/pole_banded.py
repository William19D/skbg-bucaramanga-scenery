"""Tall tubular mast with bands of red and white, 27 m, on the hill over the access road (Street View of March and August 2023, triangulated: uv 267.0, -151.5)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m, n, H = Mesh("pole_banded", PROTOTYPE + "pole_banded"), 7, 27.0
    m.box(-.5, .5, -.5, .5, -1.0, .2, "concrete_old", "concrete_old")
    r = lambda z: .24 - .11 * z / H
    for i in range(n):
        a, b = .15 + (H - .15) * i / n, .15 + (H - .15) * (i + 1) / n
        m.tube((0, 0, a), (0, 0, b), r(a), "ant_red" if i % 2 == 0 else "ant_white", 14, r(b))
    for z in (H - .9, H - 3.4):
        m.tube((0, 0, z), (0, 0, z + .05), .42, "metal_grey", 14)
    m.tube((0, 0, H), (0, 0, H + 1.4), .02, "metal_grey", 6)
    m.tube((.12, 0, H), (.12, 0, H + .24), .07, "lamp_red", 8)
    m.done(35)
