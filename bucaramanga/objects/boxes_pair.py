"""Pair of small cabinets with thin posts, on the hill beside the strip, video of 24 December 2026 (WlmFC5Kps80)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("boxes_pair", PROTOTYPE + "boxes_pair")
    m.box(-.75, -.40, -.15, .15, -.3, .78, "tin_white")
    m.box(.30, .62, -.15, .15, -.3, .70, "box_grey")
    for x in (-.20, .05, .85):
        m.tube((x, 0, -.3), (x, 0, 1.45), .02, "pole_grey", 6)
    m.done(35)
