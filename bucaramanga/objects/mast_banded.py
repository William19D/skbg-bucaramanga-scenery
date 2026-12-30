"""Thin mast in red and white bands on the hill beside the strip, video of 24 December 2026 (WlmFC5Kps80): 8.7 m, white instrument on top, white cabinet on its foot and a small box beside it."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("mast_banded", PROTOTYPE + "mast_banded")
    m.box(-.35, .35, -.35, .35, -.7, .08, "concrete_light", "concrete_light")
    for i in range(7):
        m.tube((0, 0, .06 + 1.2 * i), (0, 0, .06 + 1.2 * (i + 1)), .085 - .005 * i, "ant_white" if i % 2 else "ant_red", 10)
    m.tube((0, 0, 8.44), (0, 0, 8.72), .10, "ant_white", 10)
    m.box(.06, .42, -.16, .16, .25, 1.15, "tin_white")
    m.box(-1.75, -1.35, -.15, .15, .35, .72, "box_grey")
    m.tube((-1.55, 0, -.3), (-1.55, 0, .36), .035, "pole_grey", 6)
    m.done(35)
