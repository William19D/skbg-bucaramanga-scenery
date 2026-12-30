"""Grey square post with a short arm and a lamp towards +y, 6.5 m, on the pavement beside the gate (Street View of August 2023)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("post_grey", PROTOTYPE + "post_grey")
    m.box(-.07, .07, -.07, .07, -.5, 6.5, "pole_grey", "pole_grey")
    m.box(-.035, .035, .05, .75, 6.32, 6.40, "pole_grey", "pole_grey")
    m.box(-.13, .13, .55, 1.10, 6.26, 6.34, "pole_grey", "pole_grey")
    m.face([(-.10, .60, 6.255), (-.10, 1.05, 6.255), (.10, 1.05, 6.255), (.10, .60, 6.255)], "lamp_white")
    m.done()
