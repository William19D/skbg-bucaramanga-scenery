"""Railing of the western edge of the strip, video of 24 December 2026 (WlmFC5Kps80): galvanised tube, three rails, 1.15 m high, a post every 1.3 m. Post at the origin, 2.6 m towards +y."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("railing_west", PROTOTYPE + "railing_west")
    for y in (0, 1.3):
        m.tube((0, y, -.45), (0, y, 1.17), .030, "rail_galv", 7)
    for z in (.42, .80, 1.15):
        m.tube((0, 0, z), (0, 2.62, z), .024, "rail_galv", 6)
    m.done(35)
