"""Farm fence of wooden posts and three wires that borders the climbing road and the farm track of the western hill, video of 24 December 2026 (WlmFC5Kps80). Post at the origin, 3 m towards +y."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("fence_farm", PROTOTYPE + "fence_farm")
    m.tube((0, 0, -.5), (0, 0, 1.22), .055, "wood_pole", 6)
    for z in (.38, .74, 1.10):
        m.tube((.055, 0, z), (.055, 3.02, z), .009, "pole_grey", 4, caps=False)
    m.done(35)
