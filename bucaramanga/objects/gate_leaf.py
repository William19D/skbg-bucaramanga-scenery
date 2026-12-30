"""Leaf of the green gates of the service roads, 3.3 m (Street View of August 2023), hinge post at the origin, leaf towards +y."""
from aptkit.mesh import PROTOTYPE, Mesh


def leaf(name, w):
    m = Mesh(name, PROTOTYPE + name)
    m.tube((0, -.14, -.5), (0, -.14, 2.25), .055, "post_green", 8)
    for z in (.35, 1.75):
        m.box(-.03, .03, -.14, .05, z, z + .08, "post_green")
    for y in (.03, w):
        m.tube((0, y, .08), (0, y, 2.0), .03, "post_green", 7)
    for z in (.10, 1.05, 1.98):
        m.tube((0, .03, z), (0, w, z), .025, "post_green", 7)
    m.tube((0, .05, .12), (0, w - .02, 1.96), .02, "post_green", 6)
    m.double([(0, .03, .1), (0, w, .1), (0, w, 1.98), (0, .03, 1.98)], "chainlink_green")
    m.done()


def build(ap):
    leaf("gate_leaf", 3.25)
