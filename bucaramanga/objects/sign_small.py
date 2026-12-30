"""Small white board on a thin post, 2.15 m high, on the lawn on both sides of the tower (video of 22 December 2026, 289.2-292.2 s). Its symbol cannot be read: a plain grey mark."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("sign_small", PROTOTYPE + "sign_small")
    m.tube((0, -.03, -.4), (0, -.03, 2.12), .024, "metal_grey", 8)
    m.box(-.21, .21, -.008, .008, 1.60, 2.15, "box_white", "box_white")
    m.box(-.10, .10, .007, .011, 1.78, 2.00, "box_grey")
    m.done(35)
